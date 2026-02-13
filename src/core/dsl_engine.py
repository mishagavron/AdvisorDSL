"""
AdvisorDSL Engine

Executes parsed DSL expressions against loaded data.
"""

from typing import Dict, Any, Optional, List, Union

try:
    import pandas as pd
except ImportError:
    pd = None

from .parser import (
    AdvisorDSLParser,
    Expression,
    VariableAssignment,
    VariableExpression,
    BinaryOperation,
    ScalarLiteral,
    AdvisoryID,
)
from .data_loader import AdvisorDSLLoader


def _ensure_pandas():
    if pd is None:
        raise ImportError("pandas is required. Install with: pip install pandas")


class AdvisorDSLEngine:
    """Executes AdvisorDSL expressions."""

    def __init__(self, base_path=None):
        self.loader = AdvisorDSLLoader(base_path)
        self.parser = AdvisorDSLParser()
        self._vars: Dict[str, Any] = {}

    def execute(self, stmt: str) -> Any:
        """
        Parse and execute a DSL statement.
        Returns DataFrame, Series, or scalar.
        """
        _ensure_pandas()
        parsed = self.parser.parse_statement(stmt)
        return self._eval(parsed)

    def _eval(self, node) -> Any:
        if isinstance(node, VariableAssignment):
            val = self._eval(node.expression)
            self._vars[node.variable_name] = val
            return val
        if isinstance(node, BinaryOperation):
            return self._eval_binary(node)
        if isinstance(node, VariableExpression):
            return self._eval_var_expr(node)
        if isinstance(node, Expression):
            return self._eval_expression(node)
        if isinstance(node, ScalarLiteral):
            return node.value
        raise TypeError(f"Unknown node type: {type(node)}")

    def _eval_binary(self, node: BinaryOperation) -> Any:
        left = self._eval(node.left)
        right = self._eval(node.right)
        for f in node.functions:
            # Apply to result of op
            pass  # Functions on binary result - e.g. (a-b).Sum()
        result = self._binary_op(left, node.operator, right)
        for f in node.functions:
            result = self._apply_function(result, f)
        return result

    def _binary_op(self, left, op: str, right) -> Any:
        if pd is not None:
            if isinstance(left, pd.DataFrame):
                if isinstance(right, (int, float)):
                    if op == "+":
                        return left + right
                    if op == "-":
                        return left - right
                    if op == "*":
                        return left * right
                    if op == "/":
                        return left / right
                if isinstance(right, pd.DataFrame):
                    if op == "+":
                        return left.add(right, fill_value=0)
                    if op == "-":
                        return left.sub(right, fill_value=0)
                    if op == "*":
                        return left.mul(right, fill_value=1)
                    if op == "/":
                        return left.div(right.replace(0, float("nan")))
            if isinstance(left, (int, float)) and isinstance(right, (int, float)):
                if op == "+":
                    return left + right
                if op == "-":
                    return left - right
                if op == "*":
                    return left * right
                if op == "/":
                    return left / right if right != 0 else float("nan")
        return 0

    def _eval_var_expr(self, node: VariableExpression) -> Any:
        if node.variable_name not in self._vars:
            raise NameError(f"Variable '{node.variable_name}' not defined")
        val = self._vars[node.variable_name]
        for f in node.functions:
            val = self._apply_function(val, f)
        return val

    def _eval_expression(self, node: Expression) -> Any:
        ids = self._resolve_ids(node.ids)
        if not ids:
            return pd.DataFrame() if pd else {}

        # Apply Filter() to IDs before loading (Filter operates on ID list, not data)
        ids, funcs = self._apply_id_filters(ids, node.functions)

        if not ids:
            return pd.DataFrame() if pd else {}

        id_strs = [self._id_to_str(i) for i in ids]
        # For Holdings with PORTFOLIO-level IDs, resolve to ACCOUNT IDs (holdings data is per account)
        if node.item.name == "Holdings" and ids:
            portfolio_ids = [s for s in id_strs if ".PORTFOLIO:" in s and ".ACCOUNT:" not in s]
            account_ids = [s for s in id_strs if ".ACCOUNT:" in s]
            if portfolio_ids:
                resolved = self.loader.get_account_ids_for_portfolios(portfolio_ids)
                seen = set(account_ids)
                for a in resolved:
                    if a not in seen:
                        seen.add(a)
                        account_ids.append(a)
                id_strs = account_ids
        # For catalog items: use full ID when policy/entity-level (e.g. POLICY:LifeInsurance),
        # otherwise collapse to root CLIENT (catalog has client-level columns for most items)
        if node.item.name != "Holdings" and ids:
            seen = set()
            out = []
            for i in ids:
                s = self._id_to_str(i)
                if any(x in s for x in (".POLICY:", ".LIABILITY:", ".PROPERTY:")):
                    pass  # Keep full entity ID for policy/liability/property-level items
                elif i.parts and i.parts[0][0] == "CLIENT":
                    s = f"CLIENT:{i.parts[0][1]}"  # Collapse to client for ACCOUNT/PORTFOLIO (handled elsewhere) or client-level
                if s not in seen:
                    seen.add(s)
                    out.append(s)
            id_strs = out
        date_range = None
        if node.item.params and node.item.params.date_range:
            dr = node.item.params.date_range
            date_range = self.loader.resolve_date_range(dr.start, dr.end, node.item.params.frequency)

        # ClientName() -> load from taxonomy client.md
        if node.item.name == "ClientName":
            df = self.loader.load_client_names(id_strs)
        # Advisor() -> load from taxonomy client.md
        elif node.item.name == "Advisor":
            df = self.loader.load_client_advisors(id_strs)
        # PolicyName() -> load from taxonomy policy.md (policy-level)
        elif node.item.name == "PolicyName":
            df = self.loader.load_policy_names(id_strs)
        # HouseholdMembers() -> load from taxonomy household.md (client-level)
        elif node.item.name == "HouseholdMembers":
            df = self.loader.load_household_members(id_strs)
        # Holdings().PositionValue() or Holdings().Symbols() -> load from holdings_data
        elif node.item.name == "Holdings":
            holding_symbol = self._extract_holding_filter(funcs)
            has_symbols = any(getattr(f, "name", "") == "Symbols" for f in funcs)
            funcs = [
                f for f in funcs
                if f.name not in ("PositionValue", "Symbols") and not self._is_holding_filter(f)
            ]
            if has_symbols:
                df = self.loader.load_holdings_symbols(id_strs)
                if holding_symbol:
                    df = df[df["Symbol"].str.upper().str.contains(holding_symbol.upper(), na=False)]
            else:
                df = self.loader.load_holdings_position_value(
                    id_strs, date_range, symbol_filter=holding_symbol
                )
        else:
            df = self.loader.load_catalog_item(node.item.name, id_strs, date_range)

        for f in funcs:
            df = self._apply_function(df, f)
        return df

    def _resolve_ids(self, ids: List[AdvisoryID]) -> List[AdvisoryID]:
        """Expand CLIENTSET, CLIENT:*, ACCOUNT:*, and PORTFOLIO:* to fully-resolved IDs."""
        out = []
        for aid in ids:
            # Phase 1: expand root (CLIENTSET or CLIENT:*)
            if aid.root == "CLIENTSET":
                base_ids = [
                    self.parser.parse_id(e) for e in self.loader.expand_clientset(aid.symbol)
                ]
            elif aid.is_wildcard and aid.root == "CLIENT":
                base_ids = [
                    self.parser.parse_id(e) for e in self.loader.get_all_client_ids()
                ]
            else:
                base_ids = [aid]

            # When expanding CLIENT:* (or CLIENTSET) and original ID has extra parts (e.g. POLICY:LifeInsurance),
            # preserve hierarchy. Only run when we actually expanded from a wildcard — not when base_ids=[aid].
            has_account_or_portfolio_or_policy_wildcard = (
                len(aid.parts) >= 2
                and (
                    (aid.parts[1][0] == "ACCOUNT" and aid.parts[1][1] == "*")
                    or (aid.parts[1][0] == "PORTFOLIO" and aid.parts[1][1] == "*")
                    or (aid.parts[1][0] == "POLICY" and aid.parts[1][1] == "*")
                )
            )
            did_expand = aid.root == "CLIENTSET" or (aid.is_wildcard and aid.root == "CLIENT")
            if (
                did_expand
                and not has_account_or_portfolio_or_policy_wildcard
                and len(aid.parts) > 1
                and base_ids
                and base_ids[0].parts[0][0] == "CLIENT"
            ):
                extra_parts = aid.parts[1:]
                if extra_parts[0][0] == "POLICY" and extra_parts[0][1] != "*":
                    # CLIENT:*.POLICY:X -> only clients that have POLICY:X
                    policy_subtype = extra_parts[0][1]
                    policy_ids = self.loader.get_policy_ids_for_clients(
                        [f"{b.parts[0][0]}:{b.parts[0][1]}" for b in base_ids],
                        policy_subtype=policy_subtype,
                    )
                    base_ids = [self.parser.parse_id(pid) for pid in policy_ids]
                else:
                    # Generic: append extra parts to each base
                    expanded = []
                    for b in base_ids:
                        new_parts = list(b.parts) + list(extra_parts)
                        expanded.append(AdvisoryID(parts=new_parts))
                    base_ids = expanded

            # Phase 2: if ACCOUNT:*, PORTFOLIO:*, or POLICY:* present, expand each base
            has_account_wildcard = (
                len(aid.parts) >= 2
                and aid.parts[1][0] == "ACCOUNT"
                and aid.parts[1][1] == "*"
            )
            has_portfolio_wildcard = (
                len(aid.parts) >= 2
                and aid.parts[1][0] == "PORTFOLIO"
                and aid.parts[1][1] == "*"
            )
            has_policy_wildcard = (
                len(aid.parts) >= 2
                and aid.parts[1][0] == "POLICY"
                and aid.parts[1][1] == "*"
            )

            if has_account_wildcard:
                # Pass client-level IDs only (root entity)
                client_strs = [f"{b.parts[0][0]}:{b.parts[0][1]}" for b in base_ids]
                account_strs = self.loader.get_account_ids_for_clients(client_strs)
                for a in account_strs:
                    out.append(self.parser.parse_id(a))
            elif has_portfolio_wildcard:
                client_strs = [f"{b.parts[0][0]}:{b.parts[0][1]}" for b in base_ids]
                portfolio_strs = self.loader.get_portfolio_ids_for_clients(client_strs)
                for p in portfolio_strs:
                    out.append(self.parser.parse_id(p))
            elif has_policy_wildcard:
                client_strs = [f"{b.parts[0][0]}:{b.parts[0][1]}" for b in base_ids]
                policy_strs = self.loader.get_policy_ids_for_clients(client_strs)
                for p in policy_strs:
                    out.append(self.parser.parse_id(p))
            else:
                out.extend(base_ids)
        return out

    def _apply_id_filters(
        self, ids: List[AdvisoryID], functions: List
    ) -> tuple:
        """Extract and apply Filter() to IDs. Returns (filtered_ids, remaining_functions)."""
        import re
        filtered = ids
        remaining = []
        for f in functions:
            if hasattr(f, "name") and f.name == "Filter":
                pred = (f.args[0] if f.args else "").strip()
                kwargs = getattr(f, "kwargs", {}) or {}
                # Build pred from kwargs if args empty (e.g. Filter(Advisor = "ADV:A01"))
                if not pred and kwargs and "Holding" not in kwargs:
                    pred = " ".join(f"{k} = {repr(v)}" for k, v in kwargs.items())
                # Filter(Holding = X) is for holdings, not clients - leave for holdings loader
                if (pred and re.match(r"Holding\s*=\s*", pred, re.I)) or "Holding" in kwargs:
                    remaining.append(f)
                    continue
                if pred:
                    id_strs = [self._id_to_str(i) for i in filtered]
                    # For account/portfolio-level IDs, filter by client part
                    if any(".ACCOUNT:" in s for s in id_strs):
                        client_strs = list({
                            s.split(".ACCOUNT:")[0] for s in id_strs if ".ACCOUNT:" in s
                        })
                        filtered_client_strs = self.loader.filter_clients_by_predicate(
                            client_strs, pred
                        )
                        filtered = [
                            self.parser.parse_id(s)
                            for s in id_strs
                            if s.split(".ACCOUNT:")[0] in filtered_client_strs
                        ]
                    elif any(".PORTFOLIO:" in s for s in id_strs):
                        client_strs = list({
                            s.split(".PORTFOLIO:")[0] for s in id_strs if ".PORTFOLIO:" in s
                        })
                        filtered_client_strs = self.loader.filter_clients_by_predicate(
                            client_strs, pred
                        )
                        filtered = [
                            self.parser.parse_id(s)
                            for s in id_strs
                            if s.split(".PORTFOLIO:")[0] in filtered_client_strs
                        ]
                    elif any(".POLICY:" in s for s in id_strs):
                        client_strs = list({
                            s.split(".POLICY:")[0] for s in id_strs if ".POLICY:" in s
                        })
                        filtered_client_strs = self.loader.filter_clients_by_predicate(
                            client_strs, pred
                        )
                        filtered = [
                            self.parser.parse_id(s)
                            for s in id_strs
                            if s.split(".POLICY:")[0] in filtered_client_strs
                        ]
                    else:
                        filtered_strs = self.loader.filter_clients_by_predicate(
                            id_strs, pred
                        )
                        filtered = [self.parser.parse_id(s) for s in filtered_strs]
            else:
                remaining.append(f)
        return filtered, remaining

    def _is_holding_filter(self, f) -> bool:
        """True if Filter(Holding = X)."""
        return (
            hasattr(f, "name") and f.name == "Filter"
            and ("Holding" in getattr(f, "kwargs", {}) or self._holding_filter_from_args(f))
        )

    def _holding_filter_from_args(self, f) -> bool:
        """Check if Filter has Holding predicate in args."""
        import re
        pred = (f.args[0] if f.args else "").strip() if hasattr(f, "args") else ""
        return bool(pred and re.match(r"Holding\s*=\s*", pred, re.I))

    def _extract_holding_filter(self, functions: List) -> Optional[str]:
        """Extract Filter(Holding = symbol) for Holdings. Returns symbol or None."""
        import re
        for f in functions:
            if not (hasattr(f, "name") and f.name == "Filter"):
                continue
            # Filter(Holding = "EQT:MSFT") as kwargs
            kw = getattr(f, "kwargs", {}) or {}
            if "Holding" in kw:
                return str(kw["Holding"]).strip()
            # Filter("Holding = EQT:MSFT") as single arg
            if f.args:
                pred = (f.args[0] or "").strip()
                m = re.match(r"Holding\s*=\s*[\"']?([^\"'\s]+)[\"']?", pred, re.I)
                if m:
                    return m.group(1).strip()
        return None

    def _id_to_str(self, aid: AdvisoryID) -> str:
        return ".".join(f"{t}:{s}" for t, s in aid.parts)

    def _apply_function(self, data: Any, func) -> Any:
        import re
        name = func.name if hasattr(func, "name") else str(func)
        if pd is not None and isinstance(data, pd.DataFrame):
            if name == "Sum":
                return data.sum().sum() if data.size > 0 else 0
            if name == "Mean":
                return data.mean().mean() if data.size > 0 else 0
            if name == "StdDev":
                return data.stack().std() if data.size > 1 else 0
            if name == "Last":
                return data.iloc[-1] if len(data) > 0 else pd.Series()
            if name == "First":
                return data.iloc[0] if len(data) > 0 else pd.Series()
            if name == "PositionValue":
                return data  # No-op when used as "function" after Holdings
            if name == "Where":
                pred = (func.args[0] if func.args else "").strip() if hasattr(func, "args") else ""
                m = re.match(r"Value\s*(>=|<=|>|<|=)\s*([-\d.]+)", pred, re.I)
                if m:
                    op, thresh = m.group(1), float(m.group(2))
                    if op == ">=":
                        mask = (data >= thresh).any(axis=1)
                    elif op == ">":
                        mask = (data > thresh).any(axis=1)
                    elif op == "<=":
                        mask = (data <= thresh).any(axis=1)
                    elif op == "<":
                        mask = (data < thresh).any(axis=1)
                    else:
                        mask = ((data - thresh).abs() < 1e-9).any(axis=1)
                    return data.loc[mask]
        if isinstance(data, (int, float)):
            return data
        return data


def execute(stmt: str, base_path=None) -> Any:
    """Convenience: parse and execute a DSL statement."""
    return AdvisorDSLEngine(base_path).execute(stmt)
