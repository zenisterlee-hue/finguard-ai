"""FinGuard AI core agent: Hindsight memory client, Groq LLM calls, and entity link extraction."""

import asyncio
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import inspect
import json
import os
import re

from dotenv import load_dotenv
from groq import Groq
from hindsight_client import Hindsight

load_dotenv()

KNOWN_CLUE_TERMS = [
    ("QuickTopUp Digital", "Merchant"),
    ("FastRecharge Hub", "Merchant"),
    ("Apex Logistics", "Beneficiary Family"),
    ("GlobalChem", "Vendor"),
    ("Emirates", "Travel / Brand"),
    ("Dubai", "Location"),
    ("Mumbai", "Location"),
    ("Noida", "Location"),
    ("Jaipur", "Location"),
    ("micro-test", "MO Pattern"),
    ("test charge", "MO Pattern"),
    ("test transaction", "MO Pattern"),
    ("VPN", "Network"),
    ("bank account change", "BEC Pattern"),
    ("urgent email", "BEC Pattern"),
    ("okicici", "UPI Handle"),
    ("refund", "UPI Lure"),
    ("SIM reissue", "SIM Swap"),
    ("Nova Digital Goods", "Beneficiary"),
    ("BitBridge", "Crypto Off-Ramp"),
    ("dormant", "Account State"),
    ("AnyDesk", "Remote Access"),
    ("KYC", "Phishing Lure"),
    ("Vertex Telecom", "Beneficiary"),
    ("Amazon Web Services", "Merchant"),
    ("University of Leeds", "Beneficiary"),
]


class _HindsightProxy:
    def __init__(self, runner):
        self._runner = runner

    def retain(self, **kwargs):
        return self._runner("retain", "aretain", **kwargs)

    def recall(self, **kwargs):
        return self._runner("recall", "arecall", **kwargs)

    def reflect(self, **kwargs):
        return self._runner("reflect", "areflect", **kwargs)


class FinGuardAgent:
    def __init__(self):
        self.hindsight_url = os.getenv("HINDSIGHT_API_URL", "https://api.hindsight.ai")
        self.hindsight_api_key = os.getenv("HINDSIGHT_API_KEY", "")
        self.bank_id = os.getenv("HINDSIGHT_BANK_ID", "finguard-fraud-desk-v2")
        self.groq_model = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")

        self.memory = _HindsightProxy(self._run_hindsight)
        self.llm = Groq(api_key=os.getenv("GROQ_API_KEY", ""))

    @staticmethod
    def _filter_kwargs(fn, kwargs: dict) -> dict:
        try:
            sig = inspect.signature(fn)
        except (TypeError, ValueError):
            return kwargs
        if any(p.kind == inspect.Parameter.VAR_KEYWORD for p in sig.parameters.values()):
            return kwargs
        return {k: v for k, v in kwargs.items() if k in sig.parameters}

    def _run_hindsight(self, method_name: str, async_method_name: str, **kwargs):
        # Run each call inside a fresh asyncio task to avoid aiohttp timeout errors across Streamlit threads.
        has_async = callable(getattr(Hindsight, async_method_name, None))

        async def _exec_async():
            client = Hindsight(
                base_url=self.hindsight_url,
                api_key=self.hindsight_api_key or None,
                timeout=60.0,
            )
            try:
                fn = getattr(client, async_method_name)
                call_kwargs = self._filter_kwargs(fn, kwargs)
                return await asyncio.create_task(fn(**call_kwargs))
            finally:
                try:
                    aclose = getattr(client, "aclose", None)
                    if callable(aclose):
                        await aclose()
                    else:
                        close = getattr(client, "close", None)
                        if callable(close):
                            res = close()
                            if inspect.isawaitable(res):
                                await res
                except Exception:
                    pass

        def _exec_sync():
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            client = Hindsight(
                base_url=self.hindsight_url,
                api_key=self.hindsight_api_key or None,
                timeout=60.0,
            )
            try:
                fn = getattr(client, method_name)
                call_kwargs = self._filter_kwargs(fn, kwargs)
                res = fn(**call_kwargs)
                if inspect.isawaitable(res):
                    return loop.run_until_complete(res)
                return res
            finally:
                try:
                    close = getattr(client, "close", None)
                    if callable(close):
                        c_res = close()
                        if inspect.isawaitable(c_res):
                            loop.run_until_complete(c_res)
                except Exception:
                    pass
                loop.close()
                asyncio.set_event_loop(None)

        def _runner():
            if has_async:
                return asyncio.run(_exec_async())
            return _exec_sync()

        try:
            asyncio.get_running_loop()
            with ThreadPoolExecutor(max_workers=1) as pool:
                return pool.submit(_runner).result()
        except RuntimeError:
            return _runner()

    @staticmethod
    def deduplicate_memories(items: list[dict], max_items: int = 10) -> list[dict]:
        stopwords = {
            "a", "an", "the", "on", "in", "at", "to", "of", "by", "as",
            "and", "or", "is", "was", "from", "using", "with", "that", "this", "for",
        }
        # Require identical hard identifiers/amounts before merging near-duplicates across cases.
        hard_id_pattern = re.compile(
            r"\b(?:CASE|TXN)-[A-Za-z0-9]+-[A-Za-z0-9]+\b|\b(?:ACCT|DEV)-[A-Za-z0-9]+\b|₹[\d,]+",
            re.IGNORECASE,
        )
        ifsc_pattern = re.compile(r"\b[A-Z]{4}0[A-Z0-9]{6}\b")

        def signature(text: str) -> tuple[set[str], set[str]]:
            hard_ids = {m.lower() for m in hard_id_pattern.findall(text)}
            hard_ids.update(m.lower() for m in ifsc_pattern.findall(text))
            words = re.findall(r"[a-z0-9₹]+", text.lower())
            tokens = {w for w in words if w not in stopwords and len(w) > 1}
            return hard_ids, tokens

        deduped: list[dict] = []
        sigs: list[tuple[set[str], set[str]]] = []

        for item in items:
            raw_text = str(item.get("text", "")).strip()
            if not raw_text:
                continue
            m_type = str(item.get("type", "memory")).strip()
            hard_ids, tok = signature(raw_text)
            norm_exact = re.sub(r"\W+", " ", raw_text.lower()).strip()

            merged = False
            for idx, existing in enumerate(deduped):
                ex_text = existing["text"]
                ex_norm = re.sub(r"\W+", " ", ex_text.lower()).strip()
                ex_ids, ex_tok = sigs[idx]

                exact_match = norm_exact == ex_norm
                near_match = False
                if tok and ex_tok and hard_ids == ex_ids:
                    overlap = len(tok & ex_tok) / len(tok | ex_tok)
                    near_match = overlap >= 0.72

                if exact_match or near_match:
                    types = [t.strip() for t in existing["type"].split("+") if t.strip()]
                    if m_type and m_type not in types:
                        types.append(m_type)
                        existing["type"] = " + ".join(types)
                    if len(raw_text) > len(ex_text):
                        existing["text"] = raw_text
                        sigs[idx] = (hard_ids, tok)
                    merged = True
                    break

            if not merged:
                deduped.append({"type": m_type, "text": raw_text})
                sigs.append((hard_ids, tok))

        return deduped[:max_items]

    @staticmethod
    def format_transaction(txn: dict) -> str:
        return (
            f"Transaction ID: {txn['txn_id']}\n"
            f"Customer: {txn['customer']}\n"
            f"Amount: {txn['amount']} via {txn['channel']}\n"
            f"Time: {txn['timestamp']}\n"
            f"Merchant / Beneficiary: {txn['merchant_or_beneficiary']}\n"
            f"Device & Location: {txn['device_and_location']}\n"
            f"Recent Prior Activity: {txn['prior_activity']}"
        )

    @staticmethod
    def _extract_json(raw_text: str, fallback_verdict: str = "HOLD & VERIFY") -> dict:
        text = (raw_text or "").strip()
        cleaned = re.sub(
            r"^```(?:json)?\s*|\s*```$", "", text, flags=re.IGNORECASE | re.DOTALL
        ).strip()

        parsed = None
        try:
            parsed = json.loads(cleaned)
        except json.JSONDecodeError:
            match = re.search(r"\{.*\}", cleaned, flags=re.DOTALL)
            if match:
                try:
                    parsed = json.loads(match.group(0))
                except json.JSONDecodeError:
                    parsed = None

        if isinstance(parsed, dict):
            try:
                score = max(0, min(100, int(float(parsed.get("risk_score", 50)))))
            except (TypeError, ValueError):
                score = 50
            verdict = str(parsed.get("verdict", fallback_verdict)).upper().strip()
            if verdict not in {"BLOCK", "HOLD & VERIFY", "APPROVE"}:
                if "BLOCK" in verdict:
                    verdict = "BLOCK"
                elif "APPROV" in verdict:
                    verdict = "APPROVE"
                else:
                    verdict = "HOLD & VERIFY"

            connected = parsed.get("connected_cases", [])
            if not isinstance(connected, list):
                connected = [str(connected)] if connected else []

            indicators = parsed.get("shared_indicators", [])
            if not isinstance(indicators, list):
                indicators = [str(indicators)] if indicators else []

            return {
                "risk_score": score,
                "verdict": verdict,
                "headline": str(parsed.get("headline", "Investigation complete.")).strip(),
                "connected_cases": [str(x).strip() for x in connected if str(x).strip()],
                "shared_indicators": [str(x).strip() for x in indicators if str(x).strip()],
                "reasoning": str(parsed.get("reasoning", "")).strip(),
                "next_action": str(parsed.get("next_action", "Review alert manually.")).strip(),
                "memory_edge": str(parsed.get("memory_edge", "")).strip(),
            }

        return {
            "risk_score": 55,
            "verdict": fallback_verdict,
            "headline": "Structured summary unavailable (raw response shown).",
            "connected_cases": [],
            "shared_indicators": [],
            "reasoning": text or "No response returned by model.",
            "next_action": "Review raw reasoning and confirm manually.",
            "memory_edge": "",
        }

    def retain_case(
        self,
        content: str,
        context: str = "fraud_case",
        timestamp: str | None = None,
    ):
        ts = timestamp or datetime.now(timezone.utc).isoformat()
        return self._run_hindsight(
            "retain",
            "aretain",
            bank_id=self.bank_id,
            content=content,
            context=context,
            timestamp=ts,
            retain_async=False,
        )

    def recall_related_cases_with_stats(self, txn: dict) -> tuple[list[dict], int]:
        query = (
            f"Past fraud cases, false positives, or patterns involving "
            f"{txn['customer']}, {txn['merchant_or_beneficiary']}, "
            f"{txn['device_and_location']}, or {txn['prior_activity']}"
        )
        response = self._run_hindsight(
            "recall",
            "arecall",
            bank_id=self.bank_id,
            query=query,
            budget="mid",
        )
        results = getattr(response, "results", []) or []
        raw_items = [
            {
                "type": getattr(item, "type", "memory"),
                "text": getattr(item, "text", str(item)),
            }
            for item in results
        ]
        return self.deduplicate_memories(raw_items, max_items=10), len(raw_items)

    def recall_related_cases(self, txn: dict) -> list[dict]:
        items, _ = self.recall_related_cases_with_stats(txn)
        return items

    def reflect_on_patterns(self, question: str) -> str:
        response = self._run_hindsight(
            "reflect",
            "areflect",
            bank_id=self.bank_id,
            query=question,
            budget="mid",
        )
        return getattr(response, "text", str(response))

    @staticmethod
    def extract_graph_links(txn: dict, recalled: list[dict]) -> dict:
        txn_blob = (
            f"{txn['customer']} | {txn['merchant_or_beneficiary']} | "
            f"{txn['device_and_location']} | {txn['prior_activity']}"
        )
        txn_upper = txn_blob.upper()
        txn_lower = txn_blob.lower()

        candidates: list[tuple[str, str]] = []
        for pattern, label in [
            (r"\bDEV-[A-Z0-9]+\b", "Device"),
            (r"\b[A-Z]{4}0[A-Z0-9]{6}\b", "IFSC"),
            (r"\bACCT-\d+\b", "Account"),
        ]:
            for hit in re.findall(pattern, txn_upper):
                candidates.append((hit, label))

        for term, label in KNOWN_CLUE_TERMS:
            if term.lower() in txn_lower:
                candidates.append((term, label))

        name_part = txn["customer"].split("(")[0].strip()
        if len(name_part) >= 5:
            candidates.append((name_part, "Customer"))

        dedup_candidates = []
        seen_c = set()
        for val, kind in candidates:
            key = val.lower()
            if key not in seen_c:
                seen_c.add(key)
                dedup_candidates.append((val, kind))

        cases_map: dict[str, dict] = {}
        indicators_map: dict[str, dict] = {}
        edges_txn_to_ind: set[tuple[str, str]] = set()
        edges_ind_to_case: set[tuple[str, str]] = set()

        for mem in recalled:
            m_text = mem.get("text", "")
            m_lower = m_text.lower()

            found_ids = re.findall(r"\b(?:CASE|TXN)-\d{4}-\d+\b", m_text.upper())
            found_ids = [cid for cid in dict.fromkeys(found_ids) if cid != txn["txn_id"].upper()]
            if not found_ids:
                continue

            if "false positive" in m_lower or "legitimate" in m_lower:
                status = "legit"
            elif any(k in m_lower for k in ("confirmed fraud", "mule", "compromise", "takeover", "scam")):
                status = "fraud"
            else:
                status = "neutral"

            matched_clues = []
            for val, kind in dedup_candidates:
                if val.lower() in m_lower:
                    matched_clues.append((val, kind))
                elif val == "micro-test" and ("test" in m_lower and "₹" in m_text):
                    matched_clues.append(("Micro-Test <₹50", kind))

            for cid in found_ids:
                if cid not in cases_map:
                    cases_map[cid] = {
                        "id": cid,
                        "status": status,
                        "snippet": m_text[:130].replace("\n", " ").strip(),
                    }
                elif status == "fraud":
                    cases_map[cid]["status"] = "fraud"

                for val, kind in matched_clues:
                    if val not in indicators_map:
                        indicators_map[val] = {"label": val, "kind": kind}
                    edges_txn_to_ind.add((txn["txn_id"], val))
                    edges_ind_to_case.add((val, cid))

        selected_cases = list(cases_map.values())[:5]
        valid_case_ids = {c["id"] for c in selected_cases}
        selected_indicators = list(indicators_map.values())[:6]
        valid_ind_labels = {i["label"] for i in selected_indicators}

        return {
            "txn_id": txn["txn_id"],
            "indicators": selected_indicators,
            "cases": selected_cases,
            "edges_txn_to_ind": sorted(
                [e for e in edges_txn_to_ind if e[1] in valid_ind_labels]
            ),
            "edges_ind_to_case": sorted(
                [e for e in edges_ind_to_case if e[0] in valid_ind_labels and e[1] in valid_case_ids]
            ),
        }

    def investigate_stateless(self, txn: dict) -> dict:
        txn_text = self.format_transaction(txn)
        prompt = (
            "You are a financial fraud analyst with NO access to historical case records, "
            "past investigations, or customer travel profiles.\n"
            "Analyze this isolated transaction and respond ONLY with a valid JSON object (no markdown):\n"
            "{\n"
            '  "risk_score": <integer 0-100>,\n'
            '  "verdict": "<BLOCK | HOLD & VERIFY | APPROVE>",\n'
            '  "headline": "<concise 8-12 word finding>",\n'
            '  "connected_cases": [],\n'
            '  "shared_indicators": [],\n'
            '  "reasoning": "<2-3 concise sentences based strictly on the single event>",\n'
            '  "next_action": "<1 concrete generic analyst step>",\n'
            '  "memory_edge": "No historical context available."\n'
            "}\n\n"
            f"{txn_text}"
        )
        return self._extract_json(self._call_llm(prompt), fallback_verdict="HOLD & VERIFY")

    def investigate_single_case_sim(self, txn: dict, single_case_text: str) -> dict:
        txn_text = self.format_transaction(txn)
        prompt = (
            "You are FinGuard AI with access to only ONE historical case so far.\n"
            "Respond ONLY with a valid JSON object (no markdown):\n"
            "{\n"
            '  "risk_score": <integer 0-100>,\n'
            '  "verdict": "<BLOCK | HOLD & VERIFY | APPROVE>",\n'
            '  "headline": "<concise 8-12 word finding>",\n'
            '  "connected_cases": ["<matching Case ID if relevant>"],\n'
            '  "shared_indicators": ["<shared entity or clue>"],\n'
            '  "reasoning": "<2 concise sentences connecting only to that single case>",\n'
            '  "next_action": "<1 concrete step>",\n'
            '  "memory_edge": "<1 short sentence noting what single-case memory caught vs what is missing>"\n'
            "}\n\n"
            f"### SINGLE CASE IN MEMORY\n{single_case_text}\n\n"
            f"### NEW TRANSACTION\n{txn_text}"
        )
        return self._extract_json(self._call_llm(prompt), fallback_verdict="HOLD & VERIFY")

    def investigate_with_hindsight(self, txn: dict) -> dict:
        txn_text = self.format_transaction(txn)
        recalled, raw_recall_count = self.recall_related_cases_with_stats(txn)

        reflect_query = (
            f"Based on all past fraud cases and false positives, what known patterns, "
            f"shared entities, or customer history apply to this transaction?\n{txn_text}"
        )
        reflection = self.reflect_on_patterns(reflect_query)
        graph = self.extract_graph_links(txn, recalled)

        recalled_block = "\n".join(
            f"- [{m['type']}] {m['text']}" for m in recalled
        ) or "No matching historical records found."

        prompt = (
            "You are FinGuard AI, a senior financial fraud investigator using Hindsight memory.\n"
            "Use ONLY the recalled historical cases and reflection below to evaluate the new transaction.\n"
            "If a recalled case establishes this is a verified legitimate pattern (false positive), lower the "
            "risk score and recommend APPROVE.\n"
            "Respond ONLY with a valid JSON object (no markdown fences):\n"
            "{\n"
            '  "risk_score": <integer 0-100>,\n'
            '  "verdict": "<BLOCK | HOLD & VERIFY | APPROVE>",\n'
            '  "headline": "<concise 8-12 word finding>",\n'
            '  "connected_cases": ["<exact Case IDs found in memory>"],\n'
            '  "shared_indicators": ["<exact shared device, IFSC, merchant, or travel pattern>"],\n'
            '  "reasoning": "<2-4 concise sentences explaining the link or false-positive match>",\n'
            '  "next_action": "<1 concrete operational step for the fraud desk>",\n'
            '  "memory_edge": "<1 short sentence noting what historical recall changed>"\n'
            "}\n\n"
            "### NEW TRANSACTION\n"
            f"{txn_text}\n\n"
            "### RECALLED MEMORIES\n"
            f"{recalled_block}\n\n"
            "### PATTERN REFLECTION\n"
            f"{reflection}"
        )
        structured = self._extract_json(self._call_llm(prompt), fallback_verdict="HOLD & VERIFY")

        return {
            "structured": structured,
            "recalled_memories": recalled,
            "raw_recall_count": raw_recall_count,
            "reflection": reflection,
            "graph": graph,
        }

    def generate_sar_report(self, txn: dict, hindsight_res: dict) -> str:
        st_data = hindsight_res["structured"]
        now_utc = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
        cases_str = ", ".join(st_data["connected_cases"]) or "None cited"
        ind_str = ", ".join(st_data["shared_indicators"]) or "None identified"
        memories_md = "\n".join(
            f"- `[{m['type']}]` {m['text']}"
            for m in hindsight_res.get("recalled_memories", [])[:6]
        ) or "- No prior memories retrieved."

        return (
            f"# FinGuard AI — Investigation Brief\n\n"
            f"Generated: {now_utc}  \n"
            f"Memory Bank: `{self.bank_id}`  \n"
            f"Status: Draft (Requires analyst sign-off)\n\n"
            f"## 1. Transaction Details\n"
            f"- Transaction ID: `{txn['txn_id']}`\n"
            f"- Customer: {txn['customer']}\n"
            f"- Amount & Channel: {txn['amount']} via {txn['channel']}\n"
            f"- Timestamp: {txn['timestamp']}\n"
            f"- Merchant / Beneficiary: {txn['merchant_or_beneficiary']}\n"
            f"- Device & Location: {txn['device_and_location']}\n"
            f"- Prior Activity: {txn['prior_activity']}\n\n"
            f"## 2. Assessment\n"
            f"- Risk Score: {st_data['risk_score']} / 100\n"
            f"- Action: {st_data['verdict']}\n"
            f"- Summary: {st_data['headline']}\n"
            f"- Linked Cases: {cases_str}\n"
            f"- Shared Indicators: {ind_str}\n\n"
            f"## 3. Reasoning\n"
            f"{st_data['reasoning']}\n\n"
            f"Memory Impact: {st_data['memory_edge']}\n\n"
            f"## 4. Recommended Action\n"
            f"{st_data['next_action']}\n\n"
            f"## 5. Pattern Reflection\n"
            f"{hindsight_res.get('reflection', 'N/A')}\n\n"
            f"## 6. Recalled Evidence\n"
            f"{memories_md}\n"
        )

    def _call_llm(self, prompt: str) -> str:
        extra_params = {}
        # GPT-OSS reasoning models allocate output tokens to internal thought unless tuned low.
        if "gpt-oss" in self.groq_model.lower():
            extra_params["reasoning_effort"] = "low"

        completion = self.llm.chat.completions.create(
            model=self.groq_model,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a financial fraud analyst. "
                        "Return strictly the requested JSON object with no surrounding prose."
                    ),
                },
                {"role": "user", "content": prompt},
            ],
            temperature=0.2,
            max_completion_tokens=2048,
            **extra_params,
        )
        return (completion.choices[0].message.content or "").strip()