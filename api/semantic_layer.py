"""
Semantic Layer for AdvisorDSL NL → DSL

Builds a structured context from taxonomy files to inject into LLM prompts.
Helps the LLM map natural language to valid DSL by providing:
- Entity types and ID formats
- Client name → symbol mapping (for resolving "James Smith" → CLIENT:Smith)
- Available ITEMs by category with descriptions
- Client sets, accounts, filters, functions
"""

from pathlib import Path
from typing import Dict, List, Optional, Any


def _parse_items_taxonomy(base_path: Path) -> Dict[str, List[Dict[str, str]]]:
    """Parse taxonomy/items.md into items by category."""
    p = base_path / "taxonomy" / "items.md"
    if not p.exists():
        return {}
    text = p.read_text(encoding="utf-8")
    result: Dict[str, List[Dict[str, str]]] = {}
    current_category = None
    header = []
    for line in text.splitlines():
        if line.startswith("## "):
            current_category = line[3:].strip().replace(" ITEMs", "")
        if "| ITEM Code |" in line or "|ITEM Code |" in line:
            header = [c.strip() for c in line.strip("|").split("|")]
            continue
        if current_category and line.strip().startswith("|") and "---" not in line:
            cells = [c.strip() for c in line.strip("|").split("|")]
            if len(cells) >= 3:
                row = dict(zip(header[: len(cells)], cells))
                if row.get("ITEM Code"):
                    result.setdefault(current_category, []).append(row)
    return result


def _parse_client_taxonomy(base_path: Path) -> List[Dict[str, str]]:
    """Parse taxonomy/client.md for client ID → name mapping."""
    p = base_path / "taxonomy" / "client.md"
    if not p.exists():
        return []
    text = p.read_text(encoding="utf-8")
    clients = []
    in_table, header = False, []
    for line in text.splitlines():
        if "| ID |" in line or "|ID |" in line:
            header = [c.strip() for c in line.strip("|").split("|")]
            in_table = True
            continue
        if in_table and line.strip().startswith("|") and "---" not in line:
            cells = [c.strip() for c in line.strip("|").split("|")]
            if len(cells) >= 2:
                row = dict(zip(header[: len(cells)], cells))
                cid = row.get("ID", "").strip()
                if cid and cid.startswith("CLIENT:"):
                    clients.append({"id": cid, "name": row.get("Client Name", ""), "symbol": cid.replace("CLIENT:", "")})
        elif in_table and not line.strip():
            break
    return clients


def _parse_clientsets(base_path: Path) -> Dict[str, List[str]]:
    """Parse taxonomy/clientset.md."""
    p = base_path / "taxonomy" / "clientset.md"
    if not p.exists():
        return {}
    text = p.read_text(encoding="utf-8")
    result = {}
    current = None
    for line in text.splitlines():
        line = line.strip()
        if line.startswith("## "):
            current = line[3:].strip()
            result[current] = []
        elif current and line.startswith("CLIENT:"):
            result[current].append(line)
    return result


def _parse_accounts(base_path: Path) -> List[Dict[str, str]]:
    """Parse taxonomy/account.md for account IDs."""
    p = base_path / "taxonomy" / "account.md"
    if not p.exists():
        return []
    text = p.read_text(encoding="utf-8")
    accounts = []
    in_table, header = False, []
    for line in text.splitlines():
        if "| ID |" in line and "Portfolio" in line:
            header = [c.strip() for c in line.strip("|").split("|")]
            in_table = True
            continue
        if in_table and line.strip().startswith("|") and "---" not in line:
            cells = [c.strip() for c in line.strip("|").split("|")]
            if len(cells) >= 2:
                row = dict(zip(header[: len(cells)], cells))
                aid = row.get("ID", "").strip()
                if aid and "ACCOUNT:" in aid:
                    accounts.append({
                        "id": aid,
                        "client_symbol": aid.split(".ACCOUNT:")[0].replace("CLIENT:", "") if "." in aid else "",
                        "account_type": row.get("Account Type", ""),
                    })
        elif in_table and not line.strip():
            break
    return accounts


def build_semantic_layer(base_path: Optional[Path] = None) -> Dict[str, Any]:
    """
    Build the semantic layer from taxonomy files.
    Returns a structured dict suitable for JSON serialization or prompt injection.
    """
    base = Path(base_path) if base_path else Path(__file__).resolve().parent.parent
    clients = _parse_client_taxonomy(base)
    items = _parse_items_taxonomy(base)
    clientsets = _parse_clientsets(base)
    accounts = _parse_accounts(base)

    # Client name → symbol mapping (for LLM to resolve "James Smith" → CLIENT:Smith)
    client_lookup = [
        {"symbol": c["symbol"], "name": c["name"], "id": c["id"]}
        for c in clients
    ]

    # Flatten items for quick reference
    all_items = []
    for category, item_list in items.items():
        for it in item_list:
            all_items.append({
                "code": it.get("ITEM Code", ""),
                "name": it.get("ITEM Name", it.get("ITEM Code", "")),
                "category": category,
                "description": it.get("Description", ""),
                "entity": "CLIENT" if category in ("Client Profile", "Cash Flow", "Goals", "Portfolio", "Liability",
                    "Property", "Policy", "Benefit", "Household") else "ACCOUNT" if category == "Portfolio" and it.get("ITEM Code") in ("PositionValue", "Symbols", "Quantity") else "CLIENT",
            })

    # Client sets summary
    client_set_summary = [
        {"name": name, "count": len(ids), "description": f"Named set with {len(ids)} clients"}
        for name, ids in clientsets.items()
    ]

    # Account pattern summary (for Holdings)
    account_by_client: Dict[str, List[str]] = {}
    for acc in accounts:
        sym = acc.get("client_symbol", "")
        if sym:
            account_by_client.setdefault(sym, []).append(acc["id"])

    return {
        "version": "1.0",
        "syntax": {
            "pattern": "ID.ITEM().FUNCTION()",
            "ids": [
                "CLIENT:Symbol (e.g. CLIENT:Smith) - Symbol is last name",
                "[CLIENT:Smith, CLIENT:Jones] - multiple IDs",
                "CLIENT:* - all clients (use with Filter)",
                "CLIENTSET:name - named client set",
                "CLIENT:Symbol.ACCOUNT:AccountId - for Holdings (e.g. CLIENT:Smith.ACCOUNT:401k-Fidelity)",
            "CLIENT:*.ACCOUNT:* or CLIENT:Smith.ACCOUNT:* - expand to all accounts for each client",
            ],
            "functions": [
                "Sum(), Mean(), StdDev(), Last(), First() - aggregations",
                "Where(Value >= N) - filter rows by value threshold",
                "Filter(Age >= 65) - filter client IDs by predicate before loading",
                "Filter(Name ~ \"Smith\") - client name contains",
                "Filter(RiskTolerance = \"Conservative\")",
                "Filter(Holding = \"EQT:MSFT\") - for Holdings only",
            ],
            "special": [
                "Holdings (specific): CLIENT:Smith.ACCOUNT:401k-Fidelity.Holdings().PositionValue() or .Symbols()",
                "Holdings (all accounts): CLIENT:*.ACCOUNT:*.Holdings().PositionValue() - all clients, all accounts",
                "Holdings (all portfolios): CLIENT:Smith.PORTFOLIO:*.Holdings().PositionValue() - all portfolios for a client",
                "Variable: income = CLIENT:Smith.IncomeAmount().Sum()",
                "Binary: CLIENT:Smith.IncomeAmount().Sum() - CLIENT:Smith.ExpenseAmount().Sum()",
            ],
        },
        "clients": {
            "lookup": client_lookup[:50],  # Limit to avoid huge prompt; full list available
            "count": len(clients),
            "note": "Map user's client name (e.g. James Smith, Mary Jones) to CLIENT:Symbol (Smith, Jones).",
        },
        "items": {
            "by_category": items,
            "flat": [{"code": i["code"], "name": i["name"], "category": i["category"]} for i in all_items],
        },
        "client_sets": {
            "available": list(clientsets.keys()),
            "summary": client_set_summary[:15],
        },
        "accounts": {
            "pattern": "CLIENT:Symbol.ACCOUNT:AccountId",
            "examples": [a["id"] for a in accounts[:10]],
            "by_client_sample": dict(list(account_by_client.items())[:5]),
            "expansion": {
                "description": "ACCOUNT:* expands to all accounts for each client (from taxonomy/account.md)",
                "nl_to_dsl": [
                    ("all accounts across all clients", "CLIENT:*.ACCOUNT:*.Holdings().PositionValue()"),
                    ("position values for every account", "CLIENT:*.ACCOUNT:*.Holdings().PositionValue()"),
                    ("holdings in all accounts", "CLIENT:*.ACCOUNT:*.Holdings().Symbols()"),
                    ("Smith's accounts", "CLIENT:Smith.ACCOUNT:*.Holdings().PositionValue()"),
                    ("accounts for client X", "CLIENT:Symbol.ACCOUNT:*.Holdings().PositionValue()"),
                    ("all accounts for Jones", "CLIENT:Jones.ACCOUNT:*.Holdings().Symbols()"),
                ],
            },
        },
        "policies": {
            "expansion": {
                "description": "POLICY:* expands to all policies per client. CLIENT:*.POLICY:LifeInsurance to all clients with that policy.",
                "nl_to_dsl": [
                    ("What clients have life insurance", "CLIENT:*.POLICY:LifeInsurance.PolicyName()"),
                    ("What is the total insurance value for Smith?", "CLIENT:Smith.POLICY:*.CoverageAmountTotal()"),
                    ("all policies for Smith", "CLIENT:Smith.POLICY:*.CoverageAmount()"),
                    ("life insurance coverage for all clients", "CLIENT:*.POLICY:LifeInsurance.CoverageAmount()"),
                    ("all clients' life insurance", "CLIENT:*.POLICY:LifeInsurance.CoverageAmount()"),
                ],
            },
        },
        "portfolios": {
            "expansion": {
                "description": "PORTFOLIO:* expands to all portfolios for each client (All, 401k, Brokerage). Holdings resolves portfolios to their underlying accounts.",
                "nl_to_dsl": [
                    ("all portfolios for Smith", "CLIENT:Smith.PORTFOLIO:*.Holdings().PositionValue()"),
                    ("holdings across Smith's portfolios", "CLIENT:Smith.PORTFOLIO:*.Holdings().Symbols()"),
                    ("Smith's consolidated portfolio holdings", "CLIENT:Smith.PORTFOLIO:All.Holdings().PositionValue()"),
                ],
            },
        },
        "filter_predicates": [
            "Age: older than N → Age > N | at least N / 65+ → Age >= N | younger than N → Age < N | at most N → Age <= N",
            "Age >= N, Age > N, Age <= N, Age < N, Age = N",
            "RetirementAge >= N, RetirementAge <= 67, etc.",
            "LifeExpectancy >= N",
            "Name ~ \"substring\" (case-insensitive contains)",
            "RiskTolerance = \"Conservative\" | \"Moderate\" | \"Aggressive\"",
            "Advisor = \"ADV:A01\" or Advisor ~ \"A01\" (substring)",
            "Description ~ \"substring\" (e.g. retired, attorney)",
            "Compound: Age >= 65 AND RiskTolerance = \"Conservative\"",
            "Compound: Age > 60 OR RetirementAge <= 67 (OR for union)",
        ],
    }


def semantic_layer_to_prompt(sl: Dict[str, Any], max_clients: int = 30) -> str:
    """
    Format the semantic layer as a compact text block for LLM system prompt.
    """
    lines = [
        "=== ADVISORDSL SEMANTIC LAYER ===",
        "",
        "## Syntax",
        "Pattern: ID.ITEM().FUNCTION()",
        "",
        "## Client Name → Symbol (for resolving \"James Smith\" → CLIENT:Smith)",
    ]
    clients = sl.get("clients", {}).get("lookup", [])
    for c in clients[:max_clients]:
        lines.append(f"  {c['name']} → CLIENT:{c['symbol']}")
    if len(clients) > max_clients:
        lines.append(f"  ... and {len(clients) - max_clients} more (use last name as symbol)")
    lines.extend([
        "",
        "## ITEMs (use ITEM Code in DSL, e.g. NetWorth(), ClientName(), HouseholdMembers())",
    ])
    for cat, item_list in sl.get("items", {}).get("by_category", {}).items():
        codes = [i.get("ITEM Code", "") for i in item_list if i.get("ITEM Code")]
        if codes:
            lines.append(f"  {cat}: {', '.join(codes)}")
    avail = sl.get("client_sets", {}).get("available", [])
    lines.extend([
        "",
        "## Client Sets",
        f"  CLIENTSET:name  (available: {', '.join(avail[:12])}{'...' if len(avail) > 12 else ''})",
        "",
        "## ACCOUNT:* Expansion (all accounts)",
        "  CLIENT:*.ACCOUNT:* expands to all accounts across all clients; CLIENT:Smith.ACCOUNT:* to Smith's accounts.",
        "  Must use with Holdings: .Holdings().PositionValue() or .Holdings().Symbols()",
        "  NL → DSL: 'all accounts' → CLIENT:*.ACCOUNT:*.Holdings().PositionValue()",
        "  NL → DSL: 'accounts for Smith' → CLIENT:Smith.ACCOUNT:*.Holdings().PositionValue()",
        "  NL → DSL: 'holdings in every account' → CLIENT:*.ACCOUNT:*.Holdings().Symbols()",
        "",
        "## POLICY:* and CLIENT:*.POLICY:X",
        "  CLIENT:Smith.POLICY:* expands to all policies for Smith. CLIENT:*.POLICY:LifeInsurance to clients with that policy.",
        "  NL → DSL: 'What clients have life insurance' → CLIENT:*.POLICY:LifeInsurance.PolicyName()",
        "  NL → DSL: 'What is the total insurance value for Smith?' → CLIENT:Smith.POLICY:*.CoverageAmountTotal()",
        "",
        "## PORTFOLIO:* Expansion (all portfolios)",
        "  CLIENT:Smith.PORTFOLIO:* expands to all portfolios (All, 401k, Brokerage). Holdings resolves to underlying accounts.",
        "  NL → DSL: 'all portfolios for Smith' → CLIENT:Smith.PORTFOLIO:*.Holdings().PositionValue()",
        "",
        "## Accounts (specific)",
        "  CLIENT:Symbol.ACCOUNT:AccountId e.g. CLIENT:Smith.ACCOUNT:401k-Fidelity",
        "  Holdings: ACCOUNT.Holdings().PositionValue() or Holdings().Symbols()",
        "",
        "## Filter Predicates (CLIENT:*.Filter(...))",
        "  For 'list/names of clients': use .ClientName() after Filter",
        "  Age: 'older than 20' → Age > 20 | '65 or older' → Age >= 65 | 'younger than 50' → Age < 50",
    ])
    for pred in sl.get("filter_predicates", []):
        lines.append(f"  - {pred}")
    lines.extend([
        "",
        "## Functions",
        "  Sum, Mean, StdDev, Last, First, Where(Value >= N), Filter(predicate)",
        "",
        "## Special",
        "  Variable: x = CLIENT:Smith.NetWorth().Sum()",
        "  Binary: IncomeAmount().Sum() - ExpenseAmount().Sum()",
        "",
        "===",
    ])
    return "\n".join(lines)


def get_semantic_layer_prompt(base_path: Optional[Path] = None, max_clients: int = 30) -> str:
    """
    One-shot: build semantic layer and return formatted prompt block.
    """
    sl = build_semantic_layer(base_path)
    return semantic_layer_to_prompt(sl, max_clients=max_clients)
