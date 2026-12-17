"""Historical fraud cases and incoming test transactions for FinGuard AI."""

HISTORICAL_CASES = [
    {
        "case_id": "CASE-2026-041",
        "timestamp": "2026-11-12T02:18:00Z",
        "context": "confirmed_fraud_investigation",
        "content": (
            "Case CASE-2026-041 (CONFIRMED FRAUD - Account Takeover & Mule Layering): "
            "Customer Rajesh Nair (ACCT-8821) had a ₹12 micro-test charge at 'QuickTopUp Digital' "
            "at 01:45 AM, followed 25 minutes later by an IMPS transfer of ₹94,500 to beneficiary "
            "'Apex Logistics Solutions' (IFSC: HDFC0004921). Login originated from a newly registered "
            "Android device (Fingerprint: DEV-99A4) via an anonymizing VPN in Mumbai. "
            "Outcome: Confirmed fraud; funds were immediately split across 3 mule wallets. "
            "Rule learned: Micro-test under ₹50 followed within 45 mins by a high-value transfer "
            "between 01:00–04:00 AM to 'Apex Logistics Solutions' or IFSC HDFC0004921 is high-risk."
        ),
    },
    {
        "case_id": "CASE-2026-058",
        "timestamp": "2026-11-24T03:05:00Z",
        "context": "confirmed_fraud_investigation",
        "content": (
            "Case CASE-2026-058 (CONFIRMED FRAUD - Coordinated Mule Ring): "
            "Customer Meera Krishnan (ACCT-4410) experienced a ₹19 test transaction at "
            "'FastRecharge Hub' at 02:30 AM, then a ₹88,000 NEFT transfer to 'Apex Logistics "
            "Holdings' using IFSC HDFC0004921 from device fingerprint DEV-99A4. "
            "Outcome: Confirmed part of the same mule network as CASE-2026-041. "
            "Pattern observed: Attackers slightly rename the beneficiary ('Apex Logistics ...') "
            "while reusing IFSC HDFC0004921 and device DEV-99A4 during late-night hours."
        ),
    },
    {
        "case_id": "CASE-2026-063",
        "timestamp": "2026-12-01T14:22:00Z",
        "context": "confirmed_fraud_investigation",
        "content": (
            "Case CASE-2026-063 (CONFIRMED FRAUD - Invoice Phishing / BEC): "
            "Corporate account 'Deccan MedTech Pvt Ltd' (ACCT-9012) initiated a ₹4,20,000 RTGS "
            "transfer to 'GlobalChem Suppliers' after an urgent email requesting a sudden bank "
            "account change from a lookalike domain (g1obalchem-billing.com). "
            "Outcome: Confirmed Business Email Compromise. Always verify sudden vendor bank "
            "detail changes via phone callback before approving RTGS above ₹2,00,000."
        ),
    },
    {
        "case_id": "CASE-2026-071",
        "timestamp": "2026-12-06T23:10:00Z",
        "context": "false_positive_investigation",
        "content": (
            "Case CASE-2026-071 (FALSE POSITIVE - Verified Legitimate): "
            "Customer Vikram Deshmukh (ACCT-3305, NRI Premier Tier) made a ₹1,65,000 international "
            "card purchase at 'Emirates Duty Free Dubai' at 11:10 PM IST while traveling. "
            "Outcome: Confirmed legitimate via customer callback. Customer travels to Dubai "
            "monthly on the 1st week for business and uses his registered iPhone (DEV-77C1). "
            "Avoid auto-blocking Emirates/Dubai transactions under ₹2,00,000 from DEV-77C1."
        ),
    },
    {
        "case_id": "CASE-2026-029",
        "timestamp": "2026-10-28T11:42:00Z",
        "context": "confirmed_fraud_investigation",
        "content": (
            "Case CASE-2026-029 (CONFIRMED FRAUD - UPI Collect Refund Scam): "
            "Customer Suresh Iyer (ACCT-5104, Bengaluru) approved a ₹15,000 UPI collect request "
            "labeled 'Marketplace Buyer Advance Refund' from handle buyer.refund99@okicici, routing "
            "funds to 'Kiran Enterprises' (IFSC: ICIC0007714) via rooted emulator DEV-55B9. "
            "Two follow-up transfers totaling ₹45,000 drained the account within 10 minutes. "
            "Outcome: Confirmed fraud; marketplace refund collect requests from @okicici VPAs "
            "forwarding to IFSC ICIC0007714 or DEV-55B9 are high-risk."
        ),
    },
    {
        "case_id": "CASE-2026-036",
        "timestamp": "2026-11-05T16:15:00Z",
        "context": "confirmed_fraud_investigation",
        "content": (
            "Case CASE-2026-036 (CONFIRMED FRAUD - Coordinated UPI Refund Ring): "
            "Customer Pooja Kulkarni (ACCT-6038, Pune) approved a ₹24,500 UPI collect request "
            "disguised as 'Courier Refund Verification' from instant.refund42@okicici, settling "
            "into 'Shree Kiran Traders' (IFSC: ICIC0007714) using device DEV-55B9. "
            "Outcome: Confirmed fraud linked to CASE-2026-029. Attackers rotate refund-themed "
            "@okicici VPAs while reusing beneficiary IFSC ICIC0007714 and device DEV-55B9."
        ),
    },
    {
        "case_id": "CASE-2026-049",
        "timestamp": "2026-11-18T19:08:00Z",
        "context": "confirmed_fraud_investigation",
        "content": (
            "Case CASE-2026-049 (CONFIRMED FRAUD - SIM Swap & Structured Transfers): "
            "Customer Arvind Menon (ACCT-2947, Kochi) triggered a telecom duplicate SIM reissue "
            "alert 90 minutes before a password reset on unknown device DEV-81F2 in Noida. "
            "Two consecutive IMPS transfers of ₹49,000 and ₹48,500 (split under ₹50,000) were "
            "sent to 'Nova Digital Goods' (IFSC: SBIN0011204). "
            "Outcome: Confirmed SIM swap takeover. Hold outbound transfers following SIM reissue "
            "events, especially structured transfers to SBIN0011204 or DEV-81F2."
        ),
    },
    {
        "case_id": "CASE-2026-053",
        "timestamp": "2026-11-21T08:50:00Z",
        "context": "confirmed_fraud_investigation",
        "content": (
            "Case CASE-2026-053 (CONFIRMED FRAUD - Dormant Account Crypto P2P Mule): "
            "Customer Nikhil Verma (ACCT-7315, Delhi NCR) held a dormant savings account that "
            "abruptly received ₹3,10,000 from 4 unrelated third-party UPI senders within 35 minutes, "
            "followed by a ₹2,95,000 IMPS payout to 'BitBridge P2P Desk' (IFSC: UTIB0003382) "
            "from proxy device DEV-42K7 in Jaipur. "
            "Outcome: Confirmed mule pass-through laundering phishing funds into crypto P2P. "
            "Flag sudden inbound bursts into dormant accounts routing to BitBridge or UTIB0003382."
        ),
    },
    {
        "case_id": "CASE-2026-060",
        "timestamp": "2026-11-28T15:42:00Z",
        "context": "confirmed_fraud_investigation",
        "content": (
            "Case CASE-2026-060 (CONFIRMED FRAUD - Remote-Access KYC Takeover): "
            "Customer Kavita Rao (ACCT-3880, Chennai) clicked an SMS link claiming 'Pre-Approved "
            "KYC Update' and installed screen-sharing app AnyDesk on device DEV-66D3. A ₹1,20,000 "
            "NEFT transfer followed to 'Vertex Telecom Services' (IFSC: KKBK0008415) at 09:12 PM. "
            "Outcome: Confirmed fraud (remote-access takeover / RAT scam). AnyDesk sessions paired "
            "with SMS KYC links and transfers to KKBK0008415 should be blocked immediately."
        ),
    },
    {
        "case_id": "CASE-2026-067",
        "timestamp": "2026-12-03T10:05:00Z",
        "context": "confirmed_fraud_investigation",
        "content": (
            "Case CASE-2026-067 (CONFIRMED FRAUD - Vendor Impersonation / BEC): "
            "Corporate account 'Narmada Pharma Pvt Ltd' (ACCT-8450, Ahmedabad) received an urgent "
            "email reminder from lookalike domain globalchem-invoicing.com requesting a bank account "
            "change for a ₹2,95,000 RTGS transfer to 'GlobalChem Exports' (IFSC: UTIB0009120). "
            "Outcome: Confirmed Business Email Compromise linked to the same campaign as "
            "CASE-2026-063 impersonating GlobalChem vendor billing."
        ),
    },
    {
        "case_id": "CASE-2026-074",
        "timestamp": "2026-12-09T22:40:00Z",
        "context": "false_positive_investigation",
        "content": (
            "Case CASE-2026-074 (FALSE POSITIVE - Verified Legitimate): "
            "Customer Priya Sundaram (ACCT-1920, Startup Founder Tier, Bengaluru) had a ₹2,40,000 "
            "international corporate card charge at 'Amazon Web Services Inc' at 04:10 AM IST from "
            "registered laptop DEV-18M4. "
            "Outcome: Confirmed legitimate by CFO verification. Monthly cloud infrastructure billing "
            "posts between 02:00–05:00 AM IST from the 8th to the 18th up to ₹3,00,000 on DEV-18M4. "
            "Avoid holding matching recurring Amazon Web Services charges."
        ),
    },
    {
        "case_id": "CASE-2026-079",
        "timestamp": "2026-12-12T13:20:00Z",
        "context": "false_positive_investigation",
        "content": (
            "Case CASE-2026-079 (FALSE POSITIVE - Verified Legitimate): "
            "Customer Farhan Siddiqui (ACCT-5529, Priority Banking, Hyderabad) sent a ₹1,85,000 "
            "NEFT transfer to 'University of Leeds Tuition Portal' from registered laptop DEV-34L9 "
            "after completing a 48-hour beneficiary cooling-off period. "
            "Outcome: Confirmed legitimate via verified admission records for postgraduate tuition. "
            "Periodic semester payments to University of Leeds up to ₹2,50,000 from DEV-34L9 are expected."
        ),
    },
]

DEMO_INCOMING_TRANSACTIONS = {
    "Scenario 1: Hidden Mule Ring Connection (Best for Demo)": {
        "txn_id": "TXN-2026-9941",
        "customer": "Ananya Sharma (ACCT-6192)",
        "amount": "₹91,200",
        "channel": "IMPS Transfer",
        "timestamp": "2026-12-17 02:41 AM IST",
        "merchant_or_beneficiary": "Apex Logistics Freight (IFSC: HDFC0004921)",
        "device_and_location": "Android Device DEV-99A4 | VPN IP (Mumbai)",
        "prior_activity": "₹15 transaction at 'QuickTopUp Digital' 18 minutes earlier",
    },
    "Scenario 2: Returning VIP False Positive (Shows Precision)": {
        "txn_id": "TXN-2026-9955",
        "customer": "Vikram Deshmukh (ACCT-3305)",
        "amount": "₹1,42,000",
        "channel": "International Credit Card",
        "timestamp": "2026-12-17 11:25 PM IST",
        "merchant_or_beneficiary": "Dubai Mall Luxury Watches (UAE)",
        "device_and_location": "iPhone DEV-77C1 | Dubai, UAE",
        "prior_activity": "Booked Emirates flight ticket 2 days ago",
    },
    "Scenario 3: Suspected Vendor Invoice Hijack (BEC)": {
        "txn_id": "TXN-2026-9970",
        "customer": "Hyderabad BioLabs Ltd (ACCT-7740)",
        "amount": "₹3,85,000",
        "channel": "RTGS Transfer",
        "timestamp": "2026-12-17 03:15 PM IST",
        "merchant_or_beneficiary": "GlobalChem Distributors (New Bank Account)",
        "device_and_location": "Corporate Desktop | Secunderabad",
        "prior_activity": "Finance team received an urgent email changing vendor bank details 1 hour ago",
    },
    "Scenario 4: UPI Refund Collect Scam": {
        "txn_id": "TXN-2026-9982",
        "customer": "Divya Nair (ACCT-7812)",
        "amount": "₹32,000",
        "channel": "UPI Collect Request",
        "timestamp": "2026-12-17 04:05 PM IST",
        "merchant_or_beneficiary": "Kiran Online Refund (IFSC: ICIC0007714)",
        "device_and_location": "Android Emulator DEV-55B9 | Bengaluru",
        "prior_activity": "Approved marketplace refund request from quick.refund88@okicici",
    },
    "Scenario 5: SIM Swap & Structured Transfers": {
        "txn_id": "TXN-2026-9988",
        "customer": "Rohan Kulkarni (ACCT-4619)",
        "amount": "₹49,500",
        "channel": "IMPS Transfer",
        "timestamp": "2026-12-17 08:22 PM IST",
        "merchant_or_beneficiary": "Nova Digital Goods (IFSC: SBIN0011204)",
        "device_and_location": "Unknown Device DEV-81F2 | Noida",
        "prior_activity": "Telecom duplicate SIM reissue 70 mins ago; second ₹48,000 transfer queued",
    },
    "Scenario 6: Dormant Account Crypto Off-Ramp": {
        "txn_id": "TXN-2026-9993",
        "customer": "Sneha Joshi (ACCT-5903)",
        "amount": "₹2,78,000",
        "channel": "IMPS Transfer",
        "timestamp": "2026-12-17 01:18 PM IST",
        "merchant_or_beneficiary": "BitBridge Exchange (IFSC: UTIB0003382)",
        "device_and_location": "Proxy Browser DEV-42K7 | Jaipur",
        "prior_activity": "Dormant account received 5 unrelated UPI credits in 25 minutes",
    },
    "Scenario 7: Remote-Access KYC Scam": {
        "txn_id": "TXN-2026-9997",
        "customer": "Mohan Pillai (ACCT-6428)",
        "amount": "₹1,15,000",
        "channel": "NEFT Transfer",
        "timestamp": "2026-12-17 09:04 PM IST",
        "merchant_or_beneficiary": "Vertex Telecom Solutions (IFSC: KKBK0008415)",
        "device_and_location": "Android Device DEV-66D3 | Chennai",
        "prior_activity": "Active AnyDesk screen-share session after clicking SMS KYC update link",
    },
    "Scenario 8: Recurring Corporate Cloud Charge (False Positive)": {
        "txn_id": "TXN-2026-9999",
        "customer": "Priya Sundaram (ACCT-1920)",
        "amount": "₹2,62,000",
        "channel": "International Corporate Card",
        "timestamp": "2026-12-17 03:40 AM IST",
        "merchant_or_beneficiary": "Amazon Web Services Inc",
        "device_and_location": "MacBook DEV-18M4 | Bengaluru",
        "prior_activity": "Scheduled monthly cloud infrastructure invoice settlement",
    },
}