"""
AdvisorDSL Data Loader

Loads catalog data, holdings data, and taxonomy (clientsets, catalog metadata).
"""

import re
from pathlib import Path
from typing import Dict, List, Optional, Any

try:
    import pandas as pd
except ImportError:
    pd = None


def _ensure_pandas():
    if pd is None:
        raise ImportError("pandas is required. Install with: pip install pandas")


def _parse_number(s: str) -> Optional[float]:
    """Parse number with commas (e.g. 372,015 -> 372015)"""
    if s is None or (isinstance(s, str) and not s.strip()):
        return None
    s = str(s).replace(",", "").strip()
    try:
        return float(s)
    except ValueError:
        return None


class AdvisorDSLLoader:
    """Loads data from catalog_data.md, holdings_data.md, and taxonomy files"""

    def __init__(self, base_path: Optional[Path] = None):
        self.base_path = Path(base_path) if base_path else Path(__file__).parent.parent.parent
        self._catalog_cache: Dict[str, "pd.DataFrame"] = {}
        self._holdings_cache: Dict[str, "pd.DataFrame"] = {}
        self._clientsets: Dict[str, List[str]] = {}
        self._client_attrs: Dict[str, Dict[str, Any]] = {}
        self._household_data: List[Dict[str, str]] = []
        self._account_ids: List[str] = []  # CLIENT:X.ACCOUNT:Y
        self._portfolio_ids: List[str] = []  # CLIENT:X.PORTFOLIO:Y
        self._portfolio_to_accounts: Dict[str, List[str]] = {}  # Portfolio ID -> account IDs
        self._policy_ids: List[str] = []  # CLIENT:X.POLICY:Y
        self._policy_attrs: Dict[str, Dict[str, Any]] = {}  # Policy ID -> {Policy Type, Description, ...}
        self._loaded = False

    def _ensure_loaded(self):
        if not self._loaded:
            self._load_clientsets()
            self._load_client_attrs()
            self._load_household_data()
            self._load_accounts()
            self._load_portfolios()
            self._load_policies()
            self._loaded = True

    def _load_accounts(self):
        """Load account IDs from taxonomy/account.md for ACCOUNT:* expansion."""
        p = self.base_path / "taxonomy" / "account.md"
        if not p.exists():
            return
        text = p.read_text(encoding="utf-8")
        in_table, header = False, []
        for line in text.splitlines():
            if "| ID |" in line and "Portfolio" in line:
                header = [c.strip() for c in line.strip("|").split("|")]
                in_table = True
                continue
            if in_table and line.strip().startswith("|") and "---" not in line:
                cells = [c.strip() for c in line.strip("|").split("|")]
                if len(cells) >= 2:
                    aid = cells[0].strip()
                    if aid and "ACCOUNT:" in aid:
                        self._account_ids.append(aid)
            elif in_table and not line.strip():
                break

    def get_account_ids_for_clients(self, client_ids: List[str]) -> List[str]:
        """Expand to account IDs for given client IDs. Used for ACCOUNT:*."""
        self._ensure_loaded()
        client_set = set(client_ids)
        out = []
        for aid in self._account_ids:
            client_part = aid.split(".ACCOUNT:")[0] if ".ACCOUNT:" in aid else aid
            if client_part in client_set:
                out.append(aid)
        return out

    def _load_portfolios(self):
        """Load portfolio IDs and portfolio->accounts mapping from taxonomy/portfolio.md."""
        p = self.base_path / "taxonomy" / "portfolio.md"
        if not p.exists():
            return
        text = p.read_text(encoding="utf-8")
        lines = text.splitlines()
        in_portfolios_table = False
        in_accounts_table = False
        for i, line in enumerate(lines):
            line_stripped = line.strip()
            # Detect Portfolios table: | ID | Client ID | ...
            if "| ID |" in line and "Client ID" in line and "Portfolio ID" not in line:
                in_portfolios_table = True
                in_accounts_table = False
                continue
            # Detect Portfolios and Their Accounts table: | Portfolio ID | Accounts |
            if "| Portfolio ID |" in line or (
                "Portfolio ID" in line and "Accounts" in line and line_stripped.startswith("|")
            ):
                in_portfolios_table = False
                in_accounts_table = True
                continue
            if in_portfolios_table and line_stripped.startswith("|") and "---" not in line_stripped:
                cells = [c.strip() for c in line.strip("|").split("|")]
                if cells and "PORTFOLIO:" in (cells[0] or ""):
                    self._portfolio_ids.append(cells[0].strip())
            elif in_accounts_table and line_stripped.startswith("|") and "---" not in line_stripped:
                cells = [c.strip() for c in line.strip("|").split("|")]
                if len(cells) >= 2 and "PORTFOLIO:" in (cells[0] or ""):
                    pid = cells[0].strip()
                    accounts_cell = cells[1].strip()
                    if accounts_cell and "ACCOUNT:" in accounts_cell:
                        accounts = [a.strip() for a in accounts_cell.split(",") if "ACCOUNT:" in a]
                        self._portfolio_to_accounts[pid] = accounts
            elif not line_stripped:
                in_portfolios_table = False
                in_accounts_table = False

    def _load_policies(self):
        """Load policy IDs and attributes from taxonomy/policy.md for POLICY expansion and PolicyName()."""
        p = self.base_path / "taxonomy" / "policy.md"
        if not p.exists():
            return
        text = p.read_text(encoding="utf-8")
        in_table = False
        header = []
        for line in text.splitlines():
            if "| ID |" in line and "Client ID" in line:
                header = [c.strip() for c in line.strip("|").split("|")]
                in_table = True
                continue
            if in_table and line.strip().startswith("|") and "---" not in line:
                cells = [c.strip() for c in line.strip("|").split("|")]
                if cells and "POLICY:" in (cells[0] or ""):
                    pid = cells[0].strip()
                    self._policy_ids.append(pid)
                    row = dict(zip(header[: len(cells)], cells))
                    self._policy_attrs[pid] = row
            elif in_table and not line.strip():
                break

    def get_policy_ids_for_clients(
        self, client_ids: List[str], policy_subtype: Optional[str] = None
    ) -> List[str]:
        """Get policy IDs for given clients. If policy_subtype given (e.g. LifeInsurance), filter to that type."""
        self._ensure_loaded()
        client_set = set(client_ids)
        out = []
        for pid in self._policy_ids:
            client_part = pid.split(".POLICY:")[0] if ".POLICY:" in pid else pid
            if client_part not in client_set:
                continue
            if policy_subtype:
                subtype = pid.split(".POLICY:")[-1] if ".POLICY:" in pid else ""
                if subtype != policy_subtype:
                    continue
            out.append(pid)
        return out

    def get_portfolio_ids_for_clients(self, client_ids: List[str]) -> List[str]:
        """Expand to portfolio IDs for given client IDs. Used for PORTFOLIO:*."""
        self._ensure_loaded()
        client_set = set(client_ids)
        out = []
        for pid in self._portfolio_ids:
            client_part = pid.split(".PORTFOLIO:")[0] if ".PORTFOLIO:" in pid else pid
            if client_part in client_set:
                out.append(pid)
        return out

    def get_account_ids_for_portfolios(self, portfolio_ids: List[str]) -> List[str]:
        """Resolve portfolio IDs to account IDs (union). Used for Holdings() with PORTFOLIO IDs."""
        self._ensure_loaded()
        seen = set()
        out = []
        for pid in portfolio_ids:
            for aid in self._portfolio_to_accounts.get(pid, []):
                if aid not in seen:
                    seen.add(aid)
                    out.append(aid)
        return out

    def _load_clientsets(self):
        """Load CLIENTSET definitions from taxonomy/clientset.md"""
        p = self.base_path / "taxonomy" / "clientset.md"
        if not p.exists():
            return
        text = p.read_text(encoding="utf-8")
        current_set = None
        for line in text.splitlines():
            line = line.strip()
            if not line:
                continue
            if line.startswith("## "):
                current_set = line[3:].strip()
                self._clientsets[current_set] = []
                continue
            if line.startswith("#") and not line.startswith("##"):
                continue
            if current_set and line.startswith("CLIENT:"):
                self._clientsets[current_set].append(line)
        # Deduplicate while preserving order
        for k in self._clientsets:
            seen = set()
            self._clientsets[k] = [x for x in self._clientsets[k] if x not in seen and not seen.add(x)]

    def expand_clientset(self, set_name: str) -> List[str]:
        """Expand CLIENTSET:name to list of CLIENT:ids"""
        self._ensure_loaded()
        return self._clientsets.get(set_name, []).copy()

    def _load_client_attrs(self):
        """Load client attributes from taxonomy/client.md (ID, Birth Date, Client Name, Risk Tolerance, etc.)"""
        p = self.base_path / "taxonomy" / "client.md"
        if not p.exists():
            return
        text = p.read_text(encoding="utf-8")
        # Find table (## Client IDs, then | ID | Client Name | ...)
        in_table = False
        header = []
        for line in text.splitlines():
            if "| ID |" in line or "|ID |" in line:
                header = [c.strip() for c in line.strip("|").split("|")]
                in_table = True
                continue
            if in_table and line.strip().startswith("|"):
                cells = [c.strip() for c in line.strip("|").split("|")]
                if len(cells) >= len(header):
                    row = dict(zip(header, cells))
                    cid = row.get("ID", "").strip()
                    if cid and cid.startswith("CLIENT:"):
                        self._client_attrs[cid] = row
            elif in_table and not line.strip():
                break

    def _load_household_data(self):
        """Load household members from taxonomy/household.md"""
        p = self.base_path / "taxonomy" / "household.md"
        if not p.exists():
            return
        text = p.read_text(encoding="utf-8")
        in_table = False
        header = []
        for line in text.splitlines():
            if "| ID |" in line or "|ID |" in line or "| ID | Client ID |" in line:
                header = [c.strip() for c in line.strip("|").split("|")]
                in_table = True
                continue
            if in_table and line.strip().startswith("|"):
                cells = [c.strip() for c in line.strip("|").split("|")]
                if len(cells) >= 4:
                    row = dict(zip(header[: len(cells)], cells))
                    self._household_data.append(row)
            elif in_table and not line.strip():
                break

    def load_policy_names(self, policy_ids: List[str]) -> "pd.DataFrame":
        """
        Load policy names from taxonomy. Returns DataFrame with columns: ID, Policy Name.
        Policy Name comes from Policy Type (e.g. Life, Disability, Long-Term Care).
        """
        _ensure_pandas()
        self._ensure_loaded()
        rows = []
        for pid in policy_ids:
            attrs = self._policy_attrs.get(pid)
            name = (attrs or {}).get("Policy Type", "") if attrs else ""
            rows.append({"ID": pid, "Policy Name": name})
        return pd.DataFrame(rows) if rows else pd.DataFrame(columns=["ID", "Policy Name"])

    def load_client_names(self, client_ids: List[str]) -> "pd.DataFrame":
        """
        Load client names from taxonomy. Returns DataFrame with columns: ID, Client Name.
        """
        _ensure_pandas()
        self._ensure_loaded()
        rows = []
        for cid in client_ids:
            attrs = self._client_attrs.get(cid)
            name = (attrs or {}).get("Client Name", "") if attrs else ""
            rows.append({"ID": cid, "Client Name": name})
        return pd.DataFrame(rows) if rows else pd.DataFrame(columns=["ID", "Client Name"])

    def load_client_advisors(self, client_ids: List[str]) -> "pd.DataFrame":
        """
        Load assigned advisor IDs from taxonomy. Returns DataFrame with columns: ID, Advisor.
        """
        _ensure_pandas()
        self._ensure_loaded()
        rows = []
        for cid in client_ids:
            attrs = self._client_attrs.get(cid)
            advisor = (attrs or {}).get("Advisor", "") if attrs else ""
            rows.append({"ID": cid, "Advisor": advisor})
        return pd.DataFrame(rows) if rows else pd.DataFrame(columns=["ID", "Advisor"])

    def load_household_members(self, client_ids: List[str]) -> "pd.DataFrame":
        """
        Load household composition from taxonomy. Returns DataFrame with columns:
        Client ID, Member ID, Member Name, Relationship, Birth Date.
        """
        _ensure_pandas()
        self._ensure_loaded()
        client_set = set(client_ids)
        rows = []
        for row in self._household_data:
            cid = row.get("Client ID", "").strip()
            if cid in client_set:
                rows.append({
                    "Client ID": cid,
                    "Member ID": row.get("Member ID", ""),
                    "Member Name": row.get("Member Name", ""),
                    "Relationship": row.get("Relationship", ""),
                    "Birth Date": row.get("Birth Date", ""),
                })
        return pd.DataFrame(rows) if rows else pd.DataFrame(
            columns=["Client ID", "Member ID", "Member Name", "Relationship", "Birth Date"]
        )

    def get_all_client_ids(self) -> List[str]:
        """Return all CLIENT IDs from taxonomy (for CLIENT:*)"""
        self._ensure_loaded()
        return sorted(self._client_attrs.keys())

    def get_client_age(self, client_id: str, as_of_date: Optional["pd.Timestamp"] = None) -> Optional[float]:
        """Compute age in years from Birth Date. Uses today if as_of_date is None."""
        attrs = self._client_attrs.get(client_id)
        if not attrs or "Birth Date" not in attrs:
            return None
        try:
            from datetime import datetime
            bd = attrs["Birth Date"].strip()
            birth = datetime.strptime(bd, "%Y-%m-%d")
            ref = (pd.Timestamp(as_of_date) if as_of_date else pd.Timestamp.now()).to_pydatetime()
            days = (ref - birth).days
            return days / 365.25
        except (ValueError, TypeError):
            return None

    def _eval_single_predicate(
        self, client_ids: List[str], predicate: str
    ) -> List[str]:
        """Evaluate a single predicate (no AND/OR). Returns matching client IDs."""
        predicate = predicate.strip()
        # Parse: Field op Value
        for pattern, parse_fn in [
            (r"Age\s*(>=|<=|>|<|=)\s*(\d+(?:\.\d+)?)", lambda m: ("age", m.group(1), float(m.group(2)))),
            (r"RetirementAge\s*(>=|<=|>|<|=)\s*(\d+(?:\.\d+)?)", lambda m: ("retirement_age", m.group(1), float(m.group(2)))),
            (r"LifeExpectancy\s*(>=|<=|>|<|=)\s*(\d+(?:\.\d+)?)", lambda m: ("life_expectancy", m.group(1), float(m.group(2)))),
            (r"Name\s*~\s*[\"']([^\"']+)[\"']", lambda m: ("name", "~", m.group(1))),
            (r"RiskTolerance\s*=\s*[\"']?(\w+)[\"']?", lambda m: ("risk", "=", m.group(1))),
            (r"Advisor\s*=\s*[\"']?([^\"'\s,]+)[\"']?", lambda m: ("advisor", "=", m.group(1))),
            (r"Advisor\s*~\s*[\"']([^\"']+)[\"']", lambda m: ("advisor", "~", m.group(1))),
            (r"Description\s*~\s*[\"']([^\"']+)[\"']", lambda m: ("description", "~", m.group(1))),
        ]:
            m = re.match(pattern, predicate, re.I)
            if m:
                field, op, val = parse_fn(m)
                out = []
                for cid in client_ids:
                    attrs = self._client_attrs.get(cid) or {}
                    if field == "age":
                        age = self.get_client_age(cid)
                        if age is None:
                            continue
                        if op == ">=" and age >= val:
                            out.append(cid)
                        elif op == "<=" and age <= val:
                            out.append(cid)
                        elif op == ">" and age > val:
                            out.append(cid)
                        elif op == "<" and age < val:
                            out.append(cid)
                        elif op == "=" and abs(age - val) < 0.1:
                            out.append(cid)
                    elif field == "retirement_age":
                        raw = attrs.get("Retirement Age", "")
                        try:
                            n = float(raw) if raw else None
                        except (ValueError, TypeError):
                            n = None
                        if n is None:
                            continue
                        if op == ">=" and n >= val:
                            out.append(cid)
                        elif op == "<=" and n <= val:
                            out.append(cid)
                        elif op == ">" and n > val:
                            out.append(cid)
                        elif op == "<" and n < val:
                            out.append(cid)
                        elif op == "=" and abs(n - val) < 0.1:
                            out.append(cid)
                    elif field == "life_expectancy":
                        raw = attrs.get("Life Expectancy", "")
                        try:
                            n = float(raw) if raw else None
                        except (ValueError, TypeError):
                            n = None
                        if n is None:
                            continue
                        if op == ">=" and n >= val:
                            out.append(cid)
                        elif op == "<=" and n <= val:
                            out.append(cid)
                        elif op == ">" and n > val:
                            out.append(cid)
                        elif op == "<" and n < val:
                            out.append(cid)
                        elif op == "=" and abs(n - val) < 0.1:
                            out.append(cid)
                    elif field == "name":
                        name = attrs.get("Client Name", "")
                        if val.lower() in name.lower():
                            out.append(cid)
                    elif field == "risk":
                        risk = attrs.get("Risk Tolerance", "")
                        if risk.lower() == val.lower():
                            out.append(cid)
                    elif field == "advisor":
                        adv = attrs.get("Advisor", "")
                        if op == "=" and adv.upper() == str(val).upper():
                            out.append(cid)
                        elif op == "~" and val.lower() in adv.lower():
                            out.append(cid)
                    elif field == "description":
                        desc = attrs.get("Description", "")
                        if val.lower() in desc.lower():
                            out.append(cid)
                return out
        return client_ids  # unknown predicate, return all

    def filter_clients_by_predicate(
        self, client_ids: List[str], predicate: str
    ) -> List[str]:
        """
        Filter client IDs by predicate. Supports AND/OR compound predicates.
        Single predicates: Age, RetirementAge, LifeExpectancy, Name, RiskTolerance, Advisor, Description.
        Examples: Age >= 65, RetirementAge <= 67, Advisor = "ADV:A01", Description ~ "retired"
        Compound: Age >= 65 AND RiskTolerance = "Conservative", Age > 60 OR RetirementAge <= 67
        """
        self._ensure_loaded()
        predicate = predicate.strip()
        # Split by OR (outer), then AND (inner). AND has higher precedence.
        or_parts = re.split(r"\s+OR\s+", predicate, flags=re.I)
        or_results = []
        for or_part in or_parts:
            and_parts = re.split(r"\s+AND\s+", or_part.strip(), flags=re.I)
            and_set = set(client_ids)
            for and_part in and_parts:
                and_part = and_part.strip()
                if not and_part:
                    continue
                matched = self._eval_single_predicate(list(and_set), and_part)
                and_set = and_set & set(matched)
            or_results.append(and_set)
        if not or_results:
            return client_ids
        out_set = or_results[0]
        for s in or_results[1:]:
            out_set = out_set | s
        return [c for c in client_ids if c in out_set]

    def load_catalog_item(self, item_name: str, ids: List[str], date_range: Optional[tuple] = None) -> "pd.DataFrame":
        """
        Load catalog data for an ITEM (e.g. NetWorth, PortfolioValue).
        Returns DataFrame with Date index and one column per ID (for IDs that exist in data).
        """
        _ensure_pandas()
        self._ensure_loaded()
        cache_key = f"{item_name}|{sorted(ids)}|{date_range}"
        if cache_key in self._catalog_cache:
            df = self._catalog_cache[cache_key]
            if date_range:
                return df.loc[date_range[0]:date_range[1]].copy()
            return df.copy()

        p = self.base_path / "data" / "catalog_data.md"
        if not p.exists():
            return pd.DataFrame()

        text = p.read_text(encoding="utf-8")
        # Find ## ItemName section
        section_re = re.compile(r"^##\s+(" + re.escape(item_name) + r")\s*\([^)]*\)\s*$", re.M | re.I)
        m = section_re.search(text)
        if not m:
            return pd.DataFrame()

        # Find table start (next | Date | ... |)
        start = m.end()
        table_start = text.find("\n| Date |", start)
        if table_start < 0:
            table_start = text.find("\n|", start)
        if table_start < 0:
            return pd.DataFrame()

        # Find table end (empty line or next ##)
        table_end = text.find("\n\n## ", table_start)
        if table_end < 0:
            table_end = len(text)
        block = text[table_start:table_end]

        lines = [ln.strip() for ln in block.splitlines() if ln.strip().startswith("|")]
        if len(lines) < 2:
            return pd.DataFrame()

        header = [c.strip() for c in lines[0].strip("|").split("|")]
        if header[0].lower() != "date":
            return pd.DataFrame()

        # Filter columns to requested IDs only (columns must exist)
        req_set = set(ids)
        cols = ["Date"] + [c for c in header[1:] if c in req_set]

        rows = []
        for ln in lines[1:]:
            cells = [c.strip() for c in ln.strip("|").split("|")]
            if len(cells) < len(header):
                continue
            date_val = cells[0]
            row = {"Date": date_val}
            for i, h in enumerate(header[1:], 1):
                if h in cols:
                    v = _parse_number(cells[i]) if i < len(cells) else None
                    row[h] = v
            rows.append(row)

        df = pd.DataFrame(rows)
        if df.empty:
            return df
        df["Date"] = pd.to_datetime(df["Date"], format="%Y-%m-%d", errors="coerce")
        df = df.dropna(subset=["Date"])
        df = df.set_index("Date").sort_index()

        self._catalog_cache[cache_key] = df

        if date_range:
            return df.loc[date_range[0]:date_range[1]].copy()
        return df.copy()

    def load_holdings_position_value(
        self,
        account_ids: List[str],
        date_range: Optional[tuple] = None,
        symbol_filter: Optional[str] = None,
    ) -> "pd.DataFrame":
        """
        Load Holdings().PositionValue() for ACCOUNT-level IDs.
        Sums OpenPositionAmount across holdings per account per date.
        If symbol_filter is set (e.g. "EQT:MSFT"), only include holdings matching that equity symbol.
        """
        _ensure_pandas()
        p = self.base_path / "data" / "holdings_data.md"
        if not p.exists():
            return pd.DataFrame()

        text = p.read_text(encoding="utf-8")
        req_accounts = set(account_ids)

        # Structure: ## CLIENT:X.ACCOUNT:Y -> ### CLIENT:X.ACCOUNT:Y.HOLDING:Z (table)
        # Each holding table has Date | OpenPositionAmount | ...
        account_tables: Dict[str, List[tuple]] = {}  # account -> [(date, amount), ...]

        section_match = re.compile(r"^##\s+(CLIENT:[^\s]+\.ACCOUNT:[^\s]+)\s*$", re.M)
        sub_match = re.compile(
            r"^###\s+(CLIENT:[^\s]+\.ACCOUNT:[^\s]+\.HOLDING:[^\s]+)\s*\(([^)]+)\)\s*$", re.M
        )

        pos = 0
        while True:
            m = section_match.search(text, pos)
            if not m:
                break
            account_id = m.group(1).strip()
            if account_id not in req_accounts:
                pos = m.end()
                continue

            section_start = m.end()
            section_end = text.find("\n## ", section_start)
            if section_end < 0:
                section_end = len(text)

            section = text[section_start:section_end]

            # Find all ### HOLDING subsections with tables (capture equity symbol in parens)
            sub_pos = 0
            while True:
                sm = sub_match.search(section, sub_pos)
                if not sm:
                    break
                holding_id = sm.group(1)
                equity_symbol = sm.group(2).strip()  # e.g. IDX:SPX, EQT:MSFT
                if symbol_filter and symbol_filter.upper() not in equity_symbol.upper():
                    sub_pos = sm.end()
                    continue
                sub_start = sm.end()
                sub_end = section.find("\n### ", sub_start)
                if sub_end < 0:
                    sub_end = len(section)
                sub_block = section[sub_start:sub_end]

                # Parse table
                tbl_lines = [ln for ln in sub_block.splitlines() if ln.strip().startswith("|")]
                if len(tbl_lines) >= 2:
                    hdr = [c.strip() for c in tbl_lines[0].strip("|").split("|")]
                    date_idx = next((i for i, c in enumerate(hdr) if c == "Date"), -1)
                    amt_idx = next((i for i, c in enumerate(hdr) if c == "OpenPositionAmount"), -1)
                    if date_idx >= 0 and amt_idx >= 0:
                        for ln in tbl_lines[1:]:
                            cells = [c.strip() for c in ln.strip("|").split("|")]
                            if len(cells) > max(date_idx, amt_idx):
                                dt = cells[date_idx]
                                amt = _parse_number(cells[amt_idx])
                                if dt and amt is not None:
                                    if account_id not in account_tables:
                                        account_tables[account_id] = []
                                    account_tables[account_id].append((dt, amt))
                sub_pos = sm.end()
            pos = m.end()

        # Aggregate by account + date
        result: Dict[str, Dict[str, float]] = {}
        for acc, points in account_tables.items():
            by_date: Dict[str, float] = {}
            for dt, amt in points:
                by_date[dt] = by_date.get(dt, 0) + amt
            result[acc] = by_date

        if not result:
            return pd.DataFrame()

        all_dates = sorted(set(d for dds in result.values() for d in dds.keys()))
        df = pd.DataFrame(
            index=pd.to_datetime(all_dates, format="%Y-%m-%d", errors="coerce"),
            columns=list(result.keys()),
            dtype=float,
        )
        df.index.name = "Date"
        for acc, by_date in result.items():
            for d, v in by_date.items():
                df.loc[pd.Timestamp(d), acc] = v
        df = df.sort_index().fillna(0)

        if date_range:
            return df.loc[date_range[0]:date_range[1]].copy()
        return df.copy()

    def load_holdings_symbols(self, account_ids: List[str]) -> "pd.DataFrame":
        """
        Load Holdings().Symbols() - portfolio position symbols per account.
        Returns DataFrame with columns Account, Symbol (one row per account-symbol pair).
        """
        _ensure_pandas()
        p = self.base_path / "data" / "holdings_data.md"
        if not p.exists():
            return pd.DataFrame(columns=["Account", "Symbol"])

        text = p.read_text(encoding="utf-8")
        req_accounts = set(account_ids)

        section_match = re.compile(r"^##\s+(CLIENT:[^\s]+\.ACCOUNT:[^\s]+)\s*$", re.M)
        sub_match = re.compile(
            r"^###\s+(CLIENT:[^\s]+\.ACCOUNT:[^\s]+\.HOLDING:[^\s]+)\s*\(([^)]+)\)\s*$", re.M
        )

        rows: List[Dict[str, str]] = []
        pos = 0
        while True:
            m = section_match.search(text, pos)
            if not m:
                break
            account_id = m.group(1).strip()
            if account_id not in req_accounts:
                pos = m.end()
                continue

            section_start = m.end()
            section_end = text.find("\n## ", section_start)
            if section_end < 0:
                section_end = len(text)
            section = text[section_start:section_end]

            sub_pos = 0
            while True:
                sm = sub_match.search(section, sub_pos)
                if not sm:
                    break
                equity_symbol = sm.group(2).strip()
                rows.append({"Account": account_id, "Symbol": equity_symbol})
                sub_pos = sm.end()
            pos = m.end()

        return pd.DataFrame(rows) if rows else pd.DataFrame(columns=["Account", "Symbol"])

    def resolve_date_range(self, start: Optional[str], end: Optional[str], freq: Optional[str]) -> Optional[tuple]:
        """
        Resolve relative date range (e.g. -1Y:0Y) to (start_date, end_date).
        Requires pandas.
        """
        _ensure_pandas()
        if not start or not end:
            return None
        try:
            end_dt = pd.Timestamp.now().normalize()
            if end == "0Y" or end == "0M" or end == "0D":
                end_dt = end_dt
            else:
                m = re.match(r"([+-]?\d+)([YMDW])", end)
                if m:
                    n, u = int(m.group(1)), m.group(2)
                    if u == "Y":
                        end_dt = end_dt + pd.DateOffset(years=n)
                    elif u == "M":
                        end_dt = end_dt + pd.DateOffset(months=n)
                    elif u == "D":
                        end_dt = end_dt + pd.Timedelta(days=n)
                    elif u == "W":
                        end_dt = end_dt + pd.Timedelta(weeks=n)
            m = re.match(r"([+-]?\d+)([YMDW])", start)
            if m:
                n, u = int(m.group(1)), m.group(2)
                if u == "Y":
                    start_dt = end_dt + pd.DateOffset(years=n)
                elif u == "M":
                    start_dt = end_dt + pd.DateOffset(months=n)
                elif u == "D":
                    start_dt = end_dt + pd.Timedelta(days=n)
                elif u == "W":
                    start_dt = end_dt + pd.Timedelta(weeks=n)
                else:
                    return None
                if start_dt > end_dt:
                    start_dt, end_dt = end_dt, start_dt
                return (start_dt, end_dt)
        except Exception:
            pass
        return None
