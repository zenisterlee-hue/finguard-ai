"""FinGuard AI — Streamlit interface for memory-backed fraud investigation."""

from datetime import datetime
from html import escape
import re

import streamlit as st
import streamlit.components.v1 as components

from agent import FinGuardAgent
from sample_cases import DEMO_INCOMING_TRANSACTIONS, HISTORICAL_CASES

st.set_page_config(
    page_title="FinGuard AI — Fraud Investigation",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
      @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap');

      html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
      }
      .stApp {
        background: #0a0d12;
        color: #e5e7eb;
      }
      header[data-testid="stHeader"] {
        background: transparent;
      }
      section[data-testid="stSidebar"] {
        background: #0f131a;
        border-right: 1px solid #1e2532;
      }
      .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
        max-width: 1220px;
      }
      code, .fg-mono {
        font-family: 'JetBrains Mono', monospace !important;
      }
      .fg-topbar {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 4px 0 18px 0;
        border-bottom: 1px solid #1c222e;
        margin-bottom: 18px;
      }
      .fg-brand {
        display: flex;
        align-items: center;
        gap: 12px;
      }
      .fg-logo {
        width: 36px;
        height: 36px;
        border-radius: 9px;
        background: #141b28;
        border: 1px solid #283347;
        display: flex;
        align-items: center;
        justify-content: center;
      }
      .fg-title {
        font-size: 1.38rem;
        font-weight: 700;
        color: #f8fafc;
        letter-spacing: -0.025em;
        line-height: 1.15;
      }
      .fg-subtitle {
        font-size: 0.84rem;
        color: #8b95a7;
        margin-top: 2px;
      }
      .fg-pill {
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.72rem;
        color: #9ca7ba;
        background: #121721;
        border: 1px solid #232b3b;
        padding: 5px 10px;
        border-radius: 6px;
      }
      .fg-kpi {
        background: #10141c;
        border: 1px solid #1f2633;
        border-radius: 10px;
        padding: 14px 16px;
        height: 100%;
      }
      .fg-kpi-label {
        color: #7c879b;
        font-size: 0.7rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.07em;
      }
      .fg-kpi-value {
        color: #f1f5f9;
        font-size: 1.35rem;
        font-weight: 700;
        margin-top: 4px;
        letter-spacing: -0.02em;
      }
      .fg-card {
        background: #0f131b;
        border: 1px solid #222a38;
        border-radius: 12px;
        padding: 20px 22px;
        color: #e2e8f0;
        min-height: 300px;
      }
      .fg-card-fraud { border-top: 2px solid #ef4444; border-color: #2f2026; border-top-color: #ef4444; }
      .fg-card-hold  { border-top: 2px solid #f59e0b; border-color: #2e291f; border-top-color: #f59e0b; }
      .fg-card-legit { border-top: 2px solid #10b981; border-color: #1c2e28; border-top-color: #10b981; }
      .fg-card-muted { border-top: 2px solid #475569; opacity: 0.92; }
      .fg-eyebrow {
        font-size: 0.7rem;
        font-weight: 600;
        color: #7c879b;
        text-transform: uppercase;
        letter-spacing: 0.08em;
      }
      .fg-badge {
        display: inline-block;
        padding: 3px 9px;
        border-radius: 5px;
        font-size: 0.69rem;
        font-weight: 700;
        letter-spacing: 0.05em;
        margin-top: 8px;
      }
      .badge-block   { background: rgba(239,68,68,0.12); color: #f87171; border: 1px solid rgba(239,68,68,0.35); }
      .badge-hold    { background: rgba(245,158,11,0.12); color: #fbbf24; border: 1px solid rgba(245,158,11,0.35); }
      .badge-approve { background: rgba(16,185,129,0.12); color: #34d399; border: 1px solid rgba(16,185,129,0.35); }
      .fg-headline {
        font-size: 1rem;
        font-weight: 600;
        color: #f8fafc;
        margin-top: 10px;
        line-height: 1.35;
      }
      .fg-body {
        margin-top: 14px;
        font-size: 0.87rem;
        line-height: 1.55;
        color: #b8c2d4;
      }
      .fg-meta-row {
        margin-top: 12px;
        font-size: 0.79rem;
        color: #7c879b;
      }
      .fg-chip {
        display: inline-block;
        font-family: 'JetBrains Mono', monospace;
        background: #161c28;
        border: 1px solid #263042;
        color: #cbd5e1;
        font-size: 0.71rem;
        padding: 2px 8px;
        border-radius: 4px;
        margin: 3px 4px 2px 0;
      }
      .fg-note {
        margin-top: 14px;
        padding: 10px 12px;
        background: #131823;
        border-left: 2px solid #475569;
        border-radius: 0 6px 6px 0;
        font-size: 0.81rem;
        color: #cbd5e1;
      }
      .fg-delta {
        display: flex;
        align-items: center;
        justify-content: space-between;
        background: #10151f;
        border: 1px solid #242e40;
        border-radius: 8px;
        padding: 10px 16px;
        margin: 10px 0 16px 0;
        font-size: 0.86rem;
        color: #d6deeb;
      }
      .fg-stage {
        background: #0f131b;
        border: 1px solid #222a38;
        border-radius: 10px;
        padding: 16px 18px;
        color: #e2e8f0;
        min-height: 215px;
      }
      .fg-section-label {
        font-size: 0.74rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.07em;
        color: #7c879b;
        margin-bottom: 6px;
      }
      div.stButton > button {
        border-radius: 7px;
        border: 1px solid #263042;
        background: #131823;
        color: #dce3ef;
        font-size: 0.84rem;
        font-weight: 500;
        transition: border-color 0.15s ease, background 0.15s ease;
      }
      div.stButton > button:hover {
        border-color: #3e4d66;
        background: #19202e;
        color: #f8fafc;
      }
      div.stButton > button[kind="primary"] {
        background: #2563eb;
        border: 1px solid #3b82f6;
        color: #ffffff;
        font-weight: 600;
      }
      div.stButton > button[kind="primary"]:hover {
        background: #1d4ed8;
        border-color: #60a5fa;
      }
      div[data-testid="stVerticalBlockBorderWrapper"] {
        border-color: #1f2633 !important;
        border-radius: 12px !important;
        background: #0d1118 !important;
      }
      button[data-baseweb="tab"] {
        font-size: 0.86rem;
        font-weight: 500;
        color: #8b95a7;
      }
      button[data-baseweb="tab"][aria-selected="true"] {
        color: #f8fafc;
      }
      div[data-baseweb="tab-highlight"] {
        background-color: #3b82f6;
      }
      .fg-audit-row {
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding: 9px 12px;
        border-bottom: 1px solid #1a202c;
        font-size: 0.83rem;
        color: #cbd5e1;
      }
      #MainMenu, footer { visibility: hidden; }
    </style>
    """,
    unsafe_allow_html=True,
)

# Check both Case ID and customer/company name to avoid skipping unrelated hits.
SEED_MARKERS = {
    "CASE-2026-029": "Suresh Iyer",
    "CASE-2026-036": "Pooja Kulkarni",
    "CASE-2026-041": "Rajesh Nair",
    "CASE-2026-049": "Arvind Menon",
    "CASE-2026-053": "Nikhil Verma",
    "CASE-2026-058": "Meera Krishnan",
    "CASE-2026-060": "Kavita Rao",
    "CASE-2026-063": "Deccan MedTech",
    "CASE-2026-067": "Narmada Pharma",
    "CASE-2026-071": "Vikram Deshmukh",
    "CASE-2026-074": "Priya Sundaram",
    "CASE-2026-079": "Farhan Siddiqui",
}

SCENARIO_LABELS = {
    "Scenario 1: Hidden Mule Ring Connection (Best for Demo)": "TXN-2026-9941 — Mule Ring Layering",
    "Scenario 2: Returning VIP False Positive (Shows Precision)": "TXN-2026-9955 — Returning VIP Purchase",
    "Scenario 3: Suspected Vendor Invoice Hijack (BEC)": "TXN-2026-9970 — Vendor Invoice Hijack",
    "Scenario 4: UPI Refund Collect Scam": "TXN-2026-9982 — UPI Refund Collect Ring",
    "Scenario 5: SIM Swap & Structured Transfers": "TXN-2026-9988 — SIM Swap Takeover",
    "Scenario 6: Dormant Account Crypto Off-Ramp": "TXN-2026-9993 — Crypto P2P Mule",
    "Scenario 7: Remote-Access KYC Scam": "TXN-2026-9997 — Remote-Access Takeover",
    "Scenario 8: Recurring Corporate Cloud Charge (False Positive)": "TXN-2026-9999 — Recurring AWS Billing",
}


def _html(raw: str) -> str:
    # Strip leading indentation so Markdown never interprets HTML lines as code blocks.
    return "\n".join(line.lstrip() for line in raw.splitlines() if line.strip())


@st.cache_resource
def get_agent():
    return FinGuardAgent()


agent = get_agent()


def parse_inr(amount_str: str) -> int:
    match = re.search(r"[\d,]+(?:\.\d+)?", str(amount_str))
    if not match:
        return 0
    try:
        return int(round(float(match.group(0).replace(",", ""))))
    except ValueError:
        return 0


def format_inr(value: int) -> str:
    return f"₹{value:,}"


def verdict_meta(verdict: str) -> tuple[str, str, str]:
    v = (verdict or "").upper()
    if "BLOCK" in v:
        return "badge-block", "fg-card-fraud", "#ef4444"
    if "APPROV" in v:
        return "badge-approve", "fg-card-legit", "#10b981"
    return "badge-hold", "fg-card-hold", "#f59e0b"


def risk_gauge_svg(score: int, color: str) -> str:
    circumference = 2 * 3.14159 * 32
    offset = circumference * (1 - max(0, min(100, score)) / 100.0)
    return (
        f'<svg width="82" height="82" viewBox="0 0 82 82" style="flex-shrink:0;">'
        f'<circle cx="41" cy="41" r="32" fill="none" stroke="#1b2230" stroke-width="6.5"/>'
        f'<circle cx="41" cy="41" r="32" fill="none" stroke="{color}" stroke-width="6.5" '
        f'stroke-dasharray="{circumference:.1f}" stroke-dashoffset="{offset:.1f}" '
        f'stroke-linecap="round" transform="rotate(-90 41 41)"/>'
        f'<text x="41" y="45" text-anchor="middle" fill="#f8fafc" font-size="20" font-weight="700">{score}</text>'
        f'<text x="41" y="58" text-anchor="middle" fill="#7c879b" font-size="8" font-weight="600">/100</text>'
        f'</svg>'
    )


def render_verdict_card(label: str, data: dict, is_baseline: bool = False) -> str:
    badge_cls, card_cls, color = verdict_meta(data["verdict"])
    if is_baseline:
        card_cls = "fg-card-muted"
        color = "#64748b"

    cases_html = "".join(
        f'<span class="fg-chip">{escape(c)}</span>' for c in data.get("connected_cases", [])
    ) or '<span style="color:#5c667a;">None</span>'

    ind_html = "".join(
        f'<span class="fg-chip">{escape(i)}</span>' for i in data.get("shared_indicators", [])
    ) or '<span style="color:#5c667a;">None</span>'

    note_block = ""
    if data.get("memory_edge"):
        note_block = (
            f'<div class="fg-note" style="border-left-color:{color};">'
            f'<strong style="color:#e2e8f0;">Memory impact:</strong> {escape(data["memory_edge"])}'
            f'</div>'
        )

    return _html(
        f"""
        <div class="fg-card {card_cls}">
          <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:14px;">
            <div>
              <div class="fg-eyebrow">{escape(label)}</div>
              <span class="fg-badge {badge_cls}">{escape(data["verdict"])}</span>
              <div class="fg-headline">{escape(data["headline"])}</div>
            </div>
            {risk_gauge_svg(data["risk_score"], color)}
          </div>
          <div class="fg-body">{escape(data["reasoning"])}</div>
          <div class="fg-meta-row"><strong style="color:#9ca7ba;">Linked cases:</strong> {cases_html}</div>
          <div class="fg-meta-row" style="margin-top:6px;"><strong style="color:#9ca7ba;">Shared signals:</strong> {ind_html}</div>
          <div class="fg-meta-row" style="margin-top:12px;color:#dce3ef;"><strong>Next step:</strong> {escape(data["next_action"])}</div>
          {note_block}
        </div>
        """
    )


def render_evidence_board(graph: dict, verdict: str) -> None:
    indicators = graph.get("indicators", [])
    cases = graph.get("cases", [])
    txn_id = graph.get("txn_id", "NEW TXN")
    _, _, txn_color = verdict_meta(verdict)

    if not indicators or not cases:
        empty_html = f"""
        <!doctype html><html><head><meta charset="utf-8">
        <style>body{{margin:0;background:transparent;font-family:Inter,-apple-system,sans-serif;}}</style>
        </head><body>
        <div style="background:#0d1118;border:1px dashed #283244;border-radius:12px;padding:22px;text-align:center;color:#7c879b;">
          <div style="font-size:0.9rem;font-weight:600;color:#cbd5e1;">No linked entities for {escape(txn_id)}</div>
          <div style="font-size:0.8rem;margin-top:5px;">Seed the sample cases in the sidebar or record an analyst outcome to build the memory graph.</div>
        </div>
        </body></html>
        """
        components.html(empty_html, height=104)
        return

    row_count = max(len(indicators), len(cases), 2)
    height = max(230, 68 * row_count + 62)
    width = 920
    txn_x, txn_y = 118, height / 2
    ind_x = 460
    case_x = 800

    def spread_y(count: int) -> list[float]:
        if count == 1:
            return [height / 2 + 8]
        top, bottom = 60, height - 48
        step = (bottom - top) / (count - 1)
        return [top + idx * step for idx in range(count)]

    ind_positions = {ind["label"]: y for ind, y in zip(indicators, spread_y(len(indicators)))}
    case_positions = {c["id"]: y for c, y in zip(cases, spread_y(len(cases)))}

    svg_lines = []
    for _, label in graph.get("edges_txn_to_ind", []):
        y2 = ind_positions.get(label)
        if y2 is not None:
            svg_lines.append(
                f'<path d="M {txn_x+78} {txn_y} C {txn_x+155} {txn_y}, {ind_x-155} {y2}, {ind_x-88} {y2}" '
                f'stroke="{txn_color}" stroke-width="1.6" stroke-dasharray="4,4" fill="none" opacity="0.72"/>'
            )

    case_status_map = {c["id"]: c["status"] for c in cases}
    for label, cid in graph.get("edges_ind_to_case", []):
        y1 = ind_positions.get(label)
        y2 = case_positions.get(cid)
        if y1 is not None and y2 is not None:
            st_kind = case_status_map.get(cid, "neutral")
            line_col = "#ef4444" if st_kind == "fraud" else ("#10b981" if st_kind == "legit" else "#f59e0b")
            svg_lines.append(
                f'<path d="M {ind_x+88} {y1} C {ind_x+160} {y1}, {case_x-160} {y2}, {case_x-82} {y2}" '
                f'stroke="{line_col}" stroke-width="1.6" fill="none" opacity="0.75"/>'
            )

    svg_nodes = [
        f'<g>'
        f'<rect x="{txn_x-78}" y="{txn_y-30}" width="156" height="60" rx="8" fill="#131823" stroke="{txn_color}" stroke-width="1.6"/>'
        f'<text x="{txn_x}" y="{txn_y-7}" text-anchor="middle" fill="#7c879b" font-size="8.5" font-weight="600" letter-spacing="0.6">CURRENT ALERT</text>'
        f'<text x="{txn_x}" y="{txn_y+12}" text-anchor="middle" fill="#f8fafc" font-size="12.5" font-weight="700" font-family="JetBrains Mono, monospace">{escape(txn_id)}</text>'
        f'</g>'
    ]

    for ind in indicators:
        y = ind_positions[ind["label"]]
        short_lbl = ind["label"][:22] + ("…" if len(ind["label"]) > 22 else "")
        svg_nodes.append(
            f'<g><title>{escape(ind["kind"])}: {escape(ind["label"])}</title>'
            f'<rect x="{ind_x-88}" y="{y-21}" width="176" height="42" rx="7" fill="#121722" stroke="#2d394e" stroke-width="1.2"/>'
            f'<text x="{ind_x}" y="{y-4}" text-anchor="middle" fill="#7c879b" font-size="8" font-weight="600" letter-spacing="0.6">{escape(ind["kind"].upper())}</text>'
            f'<text x="{ind_x}" y="{y+11}" text-anchor="middle" fill="#e2e8f0" font-size="11" font-weight="600" font-family="JetBrains Mono, monospace">{escape(short_lbl)}</text>'
            f'</g>'
        )

    for c in cases:
        y = case_positions[c["id"]]
        if c["status"] == "fraud":
            col, tag = "#ef4444", "CONFIRMED FRAUD"
        elif c["status"] == "legit":
            col, tag = "#10b981", "VERIFIED LEGIT"
        else:
            col, tag = "#f59e0b", "PRIOR CASE"
        svg_nodes.append(
            f'<g><title>{escape(c["snippet"])}</title>'
            f'<rect x="{case_x-82}" y="{y-24}" width="164" height="48" rx="8" fill="#121722" stroke="{col}" stroke-width="1.4"/>'
            f'<text x="{case_x}" y="{y-5}" text-anchor="middle" fill="{col}" font-size="8" font-weight="700" letter-spacing="0.6">{tag}</text>'
            f'<text x="{case_x}" y="{y+12}" text-anchor="middle" fill="#f8fafc" font-size="11.5" font-weight="700" font-family="JetBrains Mono, monospace">{escape(c["id"])}</text>'
            f'</g>'
        )

    board_html = f"""
    <!doctype html><html><head><meta charset="utf-8">
    <style>body{{margin:0;background:transparent;font-family:Inter,-apple-system,sans-serif;overflow:hidden;}}</style>
    </head><body>
    <div style="background:#0d1118;border:1px solid #1f2633;border-radius:12px;padding:14px 16px;">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;">
        <span style="color:#e5e7eb;font-size:0.84rem;font-weight:600;">Entity Link Graph</span>
        <span style="color:#6c7689;font-size:0.73rem;">Deterministic matches from recalled Hindsight facts</span>
      </div>
      <svg viewBox="0 0 {width} {height}" width="100%" height="{height-34}" style="display:block;">
        <text x="{txn_x}" y="22" text-anchor="middle" fill="#596275" font-size="9" font-weight="600" letter-spacing="0.8">INCOMING</text>
        <text x="{ind_x}" y="22" text-anchor="middle" fill="#596275" font-size="9" font-weight="600" letter-spacing="0.8">SHARED SIGNALS</text>
        <text x="{case_x}" y="22" text-anchor="middle" fill="#596275" font-size="9" font-weight="600" letter-spacing="0.8">HISTORICAL CASES</text>
        {''.join(svg_lines)}
        {''.join(svg_nodes)}
      </svg>
    </div>
    </body></html>
    """
    components.html(board_html, height=height + 24)


def render_replay_chart(day1: dict, day15: dict, today: dict) -> str:
    scores = [day1["risk_score"], day15["risk_score"], today["risk_score"]]
    verdicts = [day1["verdict"], day15["verdict"], today["verdict"]]
    labels = ["Day 1 (0 cases)", "Day 15 (1 case)", "Today (Full bank)"]
    xs = [120, 440, 760]

    def y_pos(score: int) -> float:
        return 140 - (max(0, min(100, score)) / 100.0) * 105

    ys = [y_pos(s) for s in scores]
    grid_lines = "".join(
        f'<line x1="65" y1="{y_pos(v):.1f}" x2="815" y2="{y_pos(v):.1f}" stroke="#1b2230" stroke-width="1"/>'
        f'<text x="52" y="{y_pos(v)+3.5:.1f}" text-anchor="end" fill="#647084" font-size="10">{v}</text>'
        for v in (0, 25, 50, 75, 100)
    )
    polyline = f'<polyline points="{xs[0]},{ys[0]:.1f} {xs[1]},{ys[1]:.1f} {xs[2]},{ys[2]:.1f}" fill="none" stroke="#3b82f6" stroke-width="2.2"/>'
    dots = []
    for x, y, s, v, lbl in zip(xs, ys, scores, verdicts, labels):
        _, _, col = verdict_meta(v)
        dots.append(
            f'<circle cx="{x}" cy="{y:.1f}" r="6.5" fill="#0d1118" stroke="{col}" stroke-width="2.5"/>'
            f'<text x="{x}" y="{y-14:.1f}" text-anchor="middle" fill="#f1f5f9" font-size="12" font-weight="700">{s}/100</text>'
            f'<text x="{x}" y="164" text-anchor="middle" fill="#8b95a7" font-size="10.5" font-weight="500">{escape(lbl)}</text>'
        )

    return _html(
        f"""
        <div style="background:#0d1118;border:1px solid #1f2633;border-radius:10px;padding:12px 16px;margin:10px 0 14px 0;">
          <div style="color:#8b95a7;font-size:0.72rem;font-weight:600;text-transform:uppercase;letter-spacing:0.06em;margin-bottom:4px;">Risk Score Trajectory</div>
          <svg viewBox="0 0 880 176" width="100%" height="176" style="display:block;">
            {grid_lines}
            {polyline}
            {''.join(dots)}
          </svg>
        </div>
        """
    )


scenario_keys = list(DEMO_INCOMING_TRANSACTIONS.keys())


def apply_scenario(name: str):
    s = DEMO_INCOMING_TRANSACTIONS[name]
    st.session_state["f_txn_id"] = s["txn_id"]
    st.session_state["f_customer"] = s["customer"]
    st.session_state["f_amount"] = s["amount"]
    st.session_state["f_channel"] = s["channel"]
    st.session_state["f_timestamp"] = s["timestamp"]
    st.session_state["f_merchant"] = s["merchant_or_beneficiary"]
    st.session_state["f_device"] = s["device_and_location"]
    st.session_state["f_prior"] = s["prior_activity"]
    st.session_state["mutation_note"] = ""


def on_scenario_change():
    apply_scenario(st.session_state["scenario_selector"])


def mutate_rename():
    cur = st.session_state.get("f_merchant", "")
    if "(" in cur:
        suffix = cur[cur.index("("):]
        st.session_state["f_merchant"] = f"Apex Global Trading Pvt Ltd {suffix}"
    else:
        st.session_state["f_merchant"] = "Apex Global Trading Pvt Ltd (IFSC: HDFC0004921)"
    st.session_state["mutation_note"] = "Simulation active: beneficiary renamed to bypass exact-name rules."


def mutate_smurf():
    st.session_state["f_amount"] = "₹48,500"
    st.session_state["mutation_note"] = "Simulation active: amount lowered below the ₹50,000 reporting threshold."


def mutate_time():
    st.session_state["f_timestamp"] = "2026-12-17 03:45 AM IST"
    st.session_state["mutation_note"] = "Simulation active: timestamp moved to 03:45 AM IST."


def mutate_reset():
    apply_scenario(st.session_state["scenario_selector"])


def set_recall_chip(value: str):
    st.session_state["recall_query"] = value
    st.session_state["trigger_recall"] = True


if "initialized" not in st.session_state:
    st.session_state["initialized"] = True
    st.session_state["scenario_selector"] = scenario_keys[0]
    apply_scenario(scenario_keys[0])
    st.session_state["seeded_count"] = 0
    st.session_state["learned_count"] = 0
    st.session_state["fraud_inr_flagged"] = 0
    st.session_state["vip_inr_protected"] = 0
    st.session_state["audit_log"] = []
    st.session_state["last_run"] = None
    st.session_state["replay_results"] = None
    st.session_state["recall_query"] = "HDFC0004921"
    st.session_state["trigger_recall"] = False

with st.sidebar:
    st.markdown("#### FinGuard AI")
    st.caption("Memory-backed fraud investigation desk")
    st.divider()
    st.markdown('<div class="fg-section-label">Connection</div>', unsafe_allow_html=True)
    st.code(agent.bank_id, language=None)
    st.caption(f"LLM: `{agent.groq_model}`")

    if st.button("Seed Sample Cases", width="stretch", type="primary"):
        total_seed = len(HISTORICAL_CASES)
        progress = st.progress(0, text=f"Checking {total_seed} sample cases...")
        try:
            added, skipped = 0, 0
            for idx, case in enumerate(HISTORICAL_CASES, start=1):
                cid = case["case_id"]
                marker = SEED_MARKERS.get(cid, cid)
                progress.progress(idx / total_seed, text=f"Checking {cid} ({idx}/{total_seed})...")
                already_exists = False
                try:
                    check = agent.memory.recall(
                        bank_id=agent.bank_id,
                        query=f"{cid} {marker}",
                        budget="low",
                    )
                    hits = getattr(check, "results", []) or []
                    hit_texts = [getattr(h, "text", "") or "" for h in hits]
                    already_exists = (
                        any(cid.upper() in t.upper() for t in hit_texts)
                        and any(marker.lower() in t.lower() for t in hit_texts)
                    )
                except Exception:
                    already_exists = False

                if already_exists:
                    skipped += 1
                else:
                    progress.progress(idx / total_seed, text=f"Seeding {cid} ({idx}/{total_seed})...")
                    agent.retain_case(
                        content=case["content"],
                        context=case["context"],
                        timestamp=case["timestamp"],
                    )
                    added += 1

            progress.empty()
            st.session_state["seeded_count"] = added + skipped
            if added:
                st.success(f"Added {added} case(s); {skipped} already present.")
            else:
                st.info(f"All {total_seed} sample cases are already indexed.")
        except Exception as e:
            progress.empty()
            st.error(f"Seed failed: {e}")

    if st.button("Clear Session Metrics", width="stretch"):
        st.session_state["fraud_inr_flagged"] = 0
        st.session_state["vip_inr_protected"] = 0
        st.session_state["audit_log"] = []
        st.session_state["last_run"] = None
        st.session_state["replay_results"] = None
        st.rerun()

    st.divider()
    with st.expander("Demo walkthrough"):
        st.markdown(
            "1. Leave **Use Hindsight memory** unchecked and run **TXN-2026-9941** for a standard stateless analysis.\n"
            "2. Check **Use Hindsight memory** (and optionally **Compare with normal baseline**) and re-run to link `DEV-99A4` and `HDFC0004921` to `CASE-2026-041` and `CASE-2026-058`.\n"
            "3. Test **TXN-2026-9982** (UPI refund ring) or **TXN-2026-9999** (verified AWS billing).\n"
            "4. Open **Replay** to compare 0-case, 1-case, and full-bank scoring."
        )

shield_svg = (
    '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#60a5fa" '
    'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
    '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>'
    '<path d="M9 12l2 2 4-4"/></svg>'
)

st.markdown(
    _html(
        f"""
        <div class="fg-topbar">
          <div class="fg-brand">
            <div class="fg-logo">{shield_svg}</div>
            <div>
              <div class="fg-title">FinGuard AI</div>
              <div class="fg-subtitle">Financial fraud investigation desk with optional Hindsight memory</div>
            </div>
          </div>
          <div class="fg-pill">BANK: {escape(agent.bank_id)}</div>
        </div>
        """
    ),
    unsafe_allow_html=True,
)

total_cases = st.session_state.get("seeded_count", 0) + st.session_state["learned_count"]
k1, k2, k3, k4 = st.columns(4)
for col, label, value, color in [
    (k1, "Indexed Cases", str(total_cases), "#f1f5f9"),
    (k2, "Fraud Flagged", format_inr(st.session_state["fraud_inr_flagged"]), "#f87171"),
    (k3, "Legit Approved", format_inr(st.session_state["vip_inr_protected"]), "#34d399"),
    (k4, "Investigations", str(len(st.session_state["audit_log"])), "#93c5fd"),
]:
    with col:
        st.markdown(
            _html(
                f'<div class="fg-kpi"><div class="fg-kpi-label">{label}</div>'
                f'<div class="fg-kpi-value" style="color:{color};">{value}</div></div>'
            ),
            unsafe_allow_html=True,
        )

st.markdown("<div style='height:12px;'></div>", unsafe_allow_html=True)

tab_investigate, tab_replay, tab_memory = st.tabs(["Investigate", "Replay", "Memory & Audit"])

with tab_investigate:
    with st.container(border=True):
        top_l, top_r = st.columns([1.6, 2.4])
        with top_l:
            st.selectbox(
                "Sample alert",
                scenario_keys,
                key="scenario_selector",
                format_func=lambda k: SCENARIO_LABELS.get(k, k),
                on_change=on_scenario_change,
            )
        with top_r:
            st.markdown('<div class="fg-section-label" style="margin-top:2px;">Evasion simulations</div>', unsafe_allow_html=True)
            b1, b2, b3, b4 = st.columns(4)
            b1.button("Rename", on_click=mutate_rename, width="stretch")
            b2.button("< ₹50K", on_click=mutate_smurf, width="stretch")
            b3.button("03:45 AM", on_click=mutate_time, width="stretch")
            b4.button("Reset", on_click=mutate_reset, width="stretch")

        if st.session_state.get("mutation_note"):
            st.caption(f"Note: {st.session_state['mutation_note']}")

        col_a, col_b = st.columns(2)
        with col_a:
            txn_id = st.text_input("Transaction ID", key="f_txn_id")
            customer = st.text_input("Customer", key="f_customer")
            amount = st.text_input("Amount", key="f_amount")
            channel = st.text_input("Channel", key="f_channel")
        with col_b:
            timestamp = st.text_input("Timestamp", key="f_timestamp")
            merchant = st.text_input("Merchant / Beneficiary", key="f_merchant")
            device = st.text_input("Device & Location", key="f_device")
            prior = st.text_input("Recent Prior Activity", key="f_prior")

        txn_payload = {
            "txn_id": txn_id,
            "customer": customer,
            "amount": amount,
            "channel": channel,
            "timestamp": timestamp,
            "merchant_or_beneficiary": merchant,
            "device_and_location": device,
            "prior_activity": prior,
        }

        act_l, act_m, act_r = st.columns([1.2, 1.35, 1.45], vertical_alignment="center")
        with act_l:
            run_clicked = st.button("Run Investigation", type="primary", width="stretch")
        with act_m:
            use_memory = st.checkbox("Use Hindsight memory", value=False, key="use_hindsight_memory")
        with act_r:
            compare_mode = False
            if use_memory:
                compare_mode = st.checkbox("Compare with normal baseline", value=False, key="compare_baseline")

    if run_clicked:
        if use_memory:
            with st.spinner("Running Hindsight recall, pattern reflection, and LLM analysis..."):
                try:
                    stateless_res = agent.investigate_stateless(txn_payload) if compare_mode else None
                    hindsight_res = agent.investigate_with_hindsight(txn_payload)
                    sar_md = agent.generate_sar_report(txn_payload, hindsight_res)

                    st.session_state["last_run"] = {
                        "txn": txn_payload.copy(),
                        "use_memory": True,
                        "stateless": stateless_res,
                        "hindsight": hindsight_res,
                        "sar_md": sar_md,
                    }

                    active_data = hindsight_res["structured"]
                    verdict = active_data["verdict"]
                    inr_val = parse_inr(txn_payload["amount"])
                    if verdict == "BLOCK":
                        st.session_state["fraud_inr_flagged"] += inr_val
                    elif verdict == "APPROVE":
                        st.session_state["vip_inr_protected"] += inr_val

                    st.session_state["audit_log"].insert(
                        0,
                        {
                            "time": datetime.now().strftime("%H:%M:%S"),
                            "type": "HINDSIGHT",
                            "txn_id": txn_payload["txn_id"],
                            "verdict": verdict,
                            "score": active_data["risk_score"],
                            "note": active_data["headline"],
                        },
                    )
                except Exception as e:
                    st.error(f"Investigation failed: {e}")
        else:
            with st.spinner("Running standard investigation (no memory)..."):
                try:
                    stateless_res = agent.investigate_stateless(txn_payload)

                    st.session_state["last_run"] = {
                        "txn": txn_payload.copy(),
                        "use_memory": False,
                        "stateless": stateless_res,
                        "hindsight": None,
                        "sar_md": None,
                    }

                    verdict = stateless_res["verdict"]
                    inr_val = parse_inr(txn_payload["amount"])
                    if verdict == "BLOCK":
                        st.session_state["fraud_inr_flagged"] += inr_val
                    elif verdict == "APPROVE":
                        st.session_state["vip_inr_protected"] += inr_val

                    st.session_state["audit_log"].insert(
                        0,
                        {
                            "time": datetime.now().strftime("%H:%M:%S"),
                            "type": "STANDARD",
                            "txn_id": txn_payload["txn_id"],
                            "verdict": verdict,
                            "score": stateless_res["risk_score"],
                            "note": stateless_res["headline"],
                        },
                    )
                except Exception as e:
                    st.error(f"Investigation failed: {e}")

    last = st.session_state.get("last_run")
    if last:
        h_res = last.get("hindsight")
        s_data = last.get("stateless")
        used_mem = last.get("use_memory", h_res is not None)

        st.markdown(
            f"<div style='margin:20px 0 6px 0;font-size:0.95rem;font-weight:600;color:#f1f5f9;'>"
            f"Results for <span class='fg-mono'>{escape(last['txn']['txn_id'])}</span> — "
            f"{escape(last['txn']['customer'])} ({escape(last['txn']['amount'])})</div>",
            unsafe_allow_html=True,
        )

        if used_mem and h_res:
            h_data = h_res["structured"]
            if s_data:
                delta = h_data["risk_score"] - s_data["risk_score"]
                sign = "+" if delta >= 0 else ""
                if h_data["verdict"] == "APPROVE" and delta < 0:
                    delta_text = f"False positive suppressed · score {s_data['risk_score']} → {h_data['risk_score']}"
                    delta_col = "#34d399"
                elif h_data["verdict"] == "BLOCK" and delta > 0:
                    delta_text = f"Linked fraud pattern detected · score {s_data['risk_score']} → {h_data['risk_score']}"
                    delta_col = "#f87171"
                else:
                    delta_text = f"Score shift {s_data['risk_score']} ({s_data['verdict']}) → {h_data['risk_score']} ({h_data['verdict']})"
                    delta_col = "#93c5fd"

                st.markdown(
                    _html(
                        f'<div class="fg-delta">'
                        f'<span>{escape(delta_text)}</span>'
                        f'<span class="fg-mono" style="color:{delta_col};font-weight:700;">{sign}{delta} pts</span>'
                        f'</div>'
                    ),
                    unsafe_allow_html=True,
                )

                left, right = st.columns(2)
                with left:
                    st.markdown(render_verdict_card("Standard (No Memory)", s_data, is_baseline=True), unsafe_allow_html=True)
                with right:
                    st.markdown(render_verdict_card("FinGuard (Hindsight Memory)", h_data, is_baseline=False), unsafe_allow_html=True)
            else:
                st.markdown(render_verdict_card("FinGuard (Hindsight Memory)", h_data, is_baseline=False), unsafe_allow_html=True)

            st.markdown("<div style='height:14px;'></div>", unsafe_allow_html=True)
            render_evidence_board(h_res["graph"], h_data["verdict"])

            unique_count = len(h_res["recalled_memories"])
            raw_count = h_res.get("raw_recall_count", unique_count)
            ev_label = (
                f"Recall Evidence ({unique_count} unique / {raw_count} raw)"
                if raw_count > unique_count
                else f"Recall Evidence ({unique_count})"
            )

            e1, e2, e3 = st.columns(3)
            with e1:
                with st.expander(ev_label):
                    if not h_res["recalled_memories"]:
                        st.caption("No matching records found.")
                    for mem in h_res["recalled_memories"]:
                        st.markdown(f"- **[{mem['type']}]** {mem['text']}")
            with e2:
                with st.expander("Pattern Reflection"):
                    st.write(h_res["reflection"])
            with e3:
                with st.expander("Investigation Brief (SAR)"):
                    st.download_button(
                        label="Download Markdown Brief",
                        data=last["sar_md"],
                        file_name=f"SAR_{last['txn']['txn_id']}.md",
                        mime="text/markdown",
                        width="stretch",
                    )
                    st.code(last["sar_md"][:900] + "\n...", language="markdown")
        elif s_data:
            st.caption("Standard mode — Hindsight memory was not queried. Check 'Use Hindsight memory' to recall past cases.")
            st.markdown(render_verdict_card("Standard Investigation (No Memory)", s_data, is_baseline=True), unsafe_allow_html=True)

    st.markdown("<div style='height:18px;'></div>", unsafe_allow_html=True)
    with st.container(border=True):
        st.markdown('<div class="fg-section-label">Record analyst decision</div>', unsafe_allow_html=True)
        verdict_choice = st.radio(
            "Outcome",
            ["CONFIRMED FRAUD", "FALSE POSITIVE (Legitimate)", "ESCALATED TO COMPLIANCE"],
            horizontal=True,
            label_visibility="collapsed",
        )
        n_col, b_col = st.columns([3.2, 1.0])
        with n_col:
            analyst_note = st.text_input(
                "Analyst notes",
                placeholder="Context to retain for future investigations (e.g., mule ring confirmed; device frozen)",
                label_visibility="collapsed",
            )
        with b_col:
            save_clicked = st.button("Save to Memory", width="stretch")

        if save_clicked:
            record = (
                f"Investigation Outcome for {txn_id} ({verdict_choice}): "
                f"Customer {customer}, Amount {amount} ({channel}) to {merchant} "
                f"from {device} at {timestamp}. Prior activity: {prior}. "
                f"Analyst Note: {analyst_note or 'No additional notes.'}"
            )
            with st.spinner("Retaining outcome in Hindsight..."):
                try:
                    agent.retain_case(
                        content=record,
                        context=f"outcome_{verdict_choice.lower().replace(' ', '_')}",
                    )
                    st.session_state["learned_count"] += 1
                    st.session_state["audit_log"].insert(
                        0,
                        {
                            "time": datetime.now().strftime("%H:%M:%S"),
                            "type": "RETAINED",
                            "txn_id": txn_id,
                            "verdict": verdict_choice,
                            "score": "-",
                            "note": analyst_note or "Analyst outcome saved.",
                        },
                    )
                    st.success("Outcome retained in Hindsight.")
                except Exception as e:
                    st.error(f"Could not save outcome: {e}")

with tab_replay:
    st.caption(
        "Evaluates the active alert across three memory stages: Day 1 (stateless baseline), "
        "Day 15 (simulated single-case context from CASE-2026-041), and Today (live Hindsight bank)."
    )
    if st.button("Run 3-Stage Replay", type="primary"):
        with st.spinner("Running Day 1, Day 15, and full-bank evaluations..."):
            try:
                day1 = agent.investigate_stateless(txn_payload)
                day15 = agent.investigate_single_case_sim(txn_payload, HISTORICAL_CASES[0]["content"])
                today = agent.investigate_with_hindsight(txn_payload)["structured"]
                st.session_state["replay_results"] = {
                    "txn_id": txn_payload["txn_id"],
                    "day1": day1,
                    "day15": day15,
                    "today": today,
                }
            except Exception as e:
                st.error(f"Replay failed: {e}")

    replay = st.session_state.get("replay_results")
    if replay:
        st.markdown(f"<div style='font-size:0.86rem;color:#9ca7ba;margin-top:8px;'>Target: <span class='fg-mono'>{escape(replay['txn_id'])}</span></div>", unsafe_allow_html=True)
        st.markdown(render_replay_chart(replay["day1"], replay["day15"], replay["today"]), unsafe_allow_html=True)

        c1, c2, c3 = st.columns(3)
        for col, label, data in [
            (c1, "Day 1 · 0 Cases", replay["day1"]),
            (c2, "Day 15 · 1 Case (Simulated)", replay["day15"]),
            (c3, "Today · Full Bank (Live)", replay["today"]),
        ]:
            b_cls, _, color = verdict_meta(data["verdict"])
            with col:
                st.markdown(
                    _html(
                        f"""
                        <div class="fg-stage" style="border-top:2px solid {color};">
                          <div class="fg-eyebrow">{escape(label)}</div>
                          <div style="display:flex;justify-content:space-between;align-items:center;margin:8px 0 10px 0;">
                            <span class="fg-badge {b_cls}" style="margin-top:0;">{escape(data['verdict'])}</span>
                            <span class="fg-mono" style="font-size:1.25rem;font-weight:700;color:#f8fafc;">{data['risk_score']}/100</span>
                          </div>
                          <div style="font-size:0.88rem;font-weight:600;color:#f1f5f9;margin-bottom:6px;">{escape(data['headline'])}</div>
                          <div style="font-size:0.81rem;line-height:1.5;color:#9ca7ba;">{escape(data['reasoning'])}</div>
                        </div>
                        """
                    ),
                    unsafe_allow_html=True,
                )

with tab_memory:
    col1, col2 = st.columns(2)
    with col1:
        with st.container(border=True):
            st.markdown('<div class="fg-section-label">Direct recall search</div>', unsafe_allow_html=True)
            r1 = st.columns(3)
            for idx, lbl in enumerate(["HDFC0004921", "DEV-99A4", "GlobalChem"]):
                r1[idx].button(lbl, on_click=set_recall_chip, args=(lbl,), width="stretch")
            r2 = st.columns(3)
            for idx, lbl in enumerate(["ICIC0007714", "DEV-81F2", "Vikram"]):
                r2[idx].button(lbl, on_click=set_recall_chip, args=(lbl,), width="stretch")

            recall_q = st.text_input("Query", key="recall_query", label_visibility="collapsed")
            search_clicked = st.button("Search", width="stretch")
            if search_clicked or st.session_state.pop("trigger_recall", False):
                with st.spinner("Searching Hindsight..."):
                    try:
                        resp = agent.memory.recall(bank_id=agent.bank_id, query=recall_q, budget="mid")
                        items = getattr(resp, "results", []) or []
                        clean_items = agent.deduplicate_memories(
                            [
                                {
                                    "type": getattr(item, "type", "memory"),
                                    "text": getattr(item, "text", str(item)),
                                }
                                for item in items
                            ],
                            max_items=10,
                        )
                        if not clean_items:
                            st.info("No matching memories yet. Seed sample cases from the sidebar.")
                        else:
                            if len(items) > len(clean_items):
                                st.caption(f"{len(clean_items)} unique results (from {len(items)} raw hits)")
                            for item in clean_items:
                                st.markdown(f"- **[{item['type']}]** {item['text']}")
                    except Exception as e:
                        st.error(f"Recall failed: {e}")

    with col2:
        with st.container(border=True):
            st.markdown('<div class="fg-section-label">Pattern reflection</div>', unsafe_allow_html=True)
            reflect_q = st.text_input(
                "Reflection prompt",
                value="Summarize recurring fraud rings, shared entities, and verified exceptions in this bank.",
                label_visibility="collapsed",
            )
            if st.button("Generate Briefing", width="stretch"):
                with st.spinner("Reflecting across stored cases..."):
                    try:
                        briefing = agent.reflect_on_patterns(reflect_q)
                        st.markdown(briefing)
                    except Exception as e:
                        st.error(f"Reflect failed: {e}")

    st.markdown("<div style='height:14px;'></div>", unsafe_allow_html=True)
    with st.container(border=True):
        st.markdown('<div class="fg-section-label">Session audit log</div>', unsafe_allow_html=True)
        if not st.session_state["audit_log"]:
            st.caption("No activity yet. Run an investigation or save an analyst outcome to log events.")
        else:
            rows_html = []
            for row in st.session_state["audit_log"][:12]:
                rows_html.append(
                    f'<div class="fg-audit-row">'
                    f'<div><span class="fg-mono" style="color:#6c7689;margin-right:10px;">{escape(row["time"])}</span>'
                    f'<strong style="color:#e2e8f0;margin-right:8px;">{escape(row["type"])}</strong>'
                    f'<span class="fg-mono" style="color:#93c5fd;margin-right:8px;">{escape(row["txn_id"])}</span>'
                    f'<span style="color:#9ca7ba;">{escape(row["note"])}</span></div>'
                    f'<div class="fg-mono" style="white-space:nowrap;color:#cbd5e1;">{escape(row["verdict"])} · {escape(str(row["score"]))}</div>'
                    f'</div>'
                )
            st.markdown(_html("".join(rows_html)), unsafe_allow_html=True)