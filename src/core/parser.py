"""
AdvisorDSL Parser

Parses DSL expressions for the Financial Advisory domain per specification/dsl_model.md.

Supports:
- ID resolution (CLIENT:Symbol, CLIENT:Symbol.PORTFOLIO:401k, etc.)
- ITEM parsing with optional parameters (date range, frequency)
- Function chaining
- Multiple ID syntax [ID1, ID2, ...]
- CLIENTSET:name
- Variable assignment
- Binary operations (+, -, *, /)
"""

import re
from dataclasses import dataclass
from typing import Optional, List, Dict, Any, Union


@dataclass
class AdvisoryID:
    """Entity identifier (CLIENT:Symbol or hierarchical CLIENT:Smith.PORTFOLIO:401k)"""
    parts: List[tuple]  # [(entity_type, symbol), ...] e.g. [("CLIENT", "Smith"), ("PORTFOLIO", "401k")]

    def __str__(self) -> str:
        return ".".join(f"{t}:{s}" for t, s in self.parts)

    @property
    def root(self) -> str:
        """Root entity type (e.g. CLIENT)"""
        return self.parts[0][0] if self.parts else ""

    @property
    def symbol(self) -> str:
        """Root symbol (e.g. Smith)"""
        return self.parts[0][1] if self.parts else ""

    @property
    def is_wildcard(self) -> bool:
        """True if ID uses * for "all" (e.g. CLIENT:*)"""
        return bool(self.parts and self.parts[0][1] == "*")


@dataclass
class DateRange:
    """Date range (absolute or relative)"""
    start: Optional[str] = None
    end: Optional[str] = None
    is_relative: bool = False


@dataclass
class ItemParams:
    """ITEM parameters"""
    date_range: Optional[DateRange] = None
    frequency: Optional[str] = None  # D, W, M, Q, Y
    goal_ref: Optional[str] = None  # For GoalProgress(GOAL:Retirement)


@dataclass
class Item:
    """Financial attribute (ITEM)"""
    name: str
    params: Optional[ItemParams] = None

    def __str__(self) -> str:
        if self.params and (self.params.date_range or self.params.frequency or self.params.goal_ref):
            parts = []
            if self.params.date_range:
                parts.append(f"{self.params.date_range.start}:{self.params.date_range.end}")
            if self.params.frequency:
                parts.append(self.params.frequency)
            if self.params.goal_ref:
                parts.append(self.params.goal_ref)
            return f"{self.name}({', '.join(parts)})"
        return f"{self.name}()"


@dataclass
class FunctionCall:
    """Function invocation"""
    name: str
    args: List[Any]
    kwargs: Dict[str, Any]

    def __init__(self, name: str, args: Optional[List[Any]] = None, kwargs: Optional[Dict[str, Any]] = None):
        self.name = name
        self.args = args or []
        self.kwargs = kwargs or {}

    def __str__(self) -> str:
        parts = [str(a) for a in self.args] + [f"{k}={v}" for k, v in self.kwargs.items()]
        return f"{self.name}({', '.join(parts)})" if parts else f"{self.name}()"


@dataclass
class Expression:
    """ID.ITEM().FUNCTION() expression"""
    ids: Union[AdvisoryID, List[AdvisoryID]]
    item: Item
    functions: List[FunctionCall]

    def __init__(self, ids, item: Item, functions: Optional[List[FunctionCall]] = None):
        self.ids = ids if isinstance(ids, list) else [ids]
        self.item = item
        self.functions = functions or []

    def __str__(self) -> str:
        id_str = str(self.ids[0]) if len(self.ids) == 1 else f"[{', '.join(str(i) for i in self.ids)}]"
        s = f"{id_str}.{self.item}"
        for f in self.functions:
            s += f".{f}"
        return s


@dataclass
class VariableAssignment:
    """variable = expression"""
    variable_name: str
    expression: Union[Expression, "VariableExpression", "BinaryOperation"]


@dataclass
class VariableExpression:
    """Variable with function chain: var.Function()"""
    variable_name: str
    functions: List[FunctionCall]


@dataclass
class BinaryOperation:
    """Left op Right (e.g. a + b, a - b)"""
    left: Any
    operator: str
    right: Any
    functions: List[FunctionCall]

    def __init__(self, left, operator: str, right, functions=None):
        self.left = left
        self.operator = operator
        self.right = right
        self.functions = functions or []


@dataclass
class ScalarLiteral:
    """Numeric literal"""
    value: Union[int, float]


class AdvisorDSLParser:
    """Parser for AdvisorDSL expressions"""

    ID_PATTERN = re.compile(r'([A-Za-z0-9]+):([A-Za-z0-9\-_\*]+)')
    RELATIVE_DATE = re.compile(r'([+-]?\d+)([YMDW])')
    FREQUENCY = re.compile(r'^[DWMQY]$')
    VARIABLE = re.compile(r'^[a-zA-Z_][a-zA-Z0-9_]*$')
    NUMBER = re.compile(r'^-?\d+(?:\.\d+)?$')

    def parse_id(self, id_str: str) -> AdvisoryID:
        """Parse ID: CLIENT:Smith or CLIENT:Smith.PORTFOLIO:401k or CLIENTSET:AllClients"""
        id_str = id_str.strip()
        parts = []
        for segment in id_str.split('.'):
            m = self.ID_PATTERN.match(segment.strip())
            if m:
                parts.append((m.group(1), m.group(2)))
            else:
                raise ValueError(f"Invalid ID segment: {segment}")
        if not parts:
            raise ValueError(f"Invalid ID: {id_str}")
        return AdvisoryID(parts=parts)

    def parse_date_range(self, s: str) -> DateRange:
        """Parse date range: 2020-01-01:2024-12-31 or -1Y:0Y"""
        s = s.strip()
        if ':' not in s:
            raise ValueError(f"Invalid date range: {s}")
        start, end = s.split(':', 1)
        start, end = start.strip(), end.strip()
        is_rel = bool(self.RELATIVE_DATE.match(start) or self.RELATIVE_DATE.match(end))
        return DateRange(start=start, end=end, is_relative=is_rel)

    def parse_item_params(self, params_str: str) -> ItemParams:
        """Parse ITEM params: (-1Y:0Y, M) or (GOAL:Retirement)"""
        params_str = params_str.strip()
        if not params_str:
            return ItemParams()
        parts = [p.strip() for p in params_str.split(',')]
        p = ItemParams()
        for i, part in enumerate(parts):
            if ':' in part and not part.startswith('GOAL'):
                p.date_range = self.parse_date_range(part)
            elif self.FREQUENCY.match(part):
                p.frequency = part
            elif part.startswith('GOAL:'):
                p.goal_ref = part
        return p

    def parse_item(self, item_str: str) -> Item:
        """Parse ITEM: NetWorth or NetWorth(-1Y:0Y, M)"""
        item_str = item_str.strip()
        paren = item_str.find('(')
        if paren == -1:
            return Item(name=item_str)
        name = item_str[:paren]
        params_str = item_str[paren + 1 : item_str.rfind(')')]
        params = self.parse_item_params(params_str)
        return Item(name=name, params=params)

    def parse_function_call(self, func_str: str) -> FunctionCall:
        """Parse Function(args) or Function()"""
        func_str = func_str.strip()
        paren = func_str.find('(')
        if paren == -1:
            return FunctionCall(name=func_str)
        name = func_str[:paren]
        args_str = func_str[paren + 1 : func_str.rfind(')')]
        args, kwargs = [], {}
        if args_str.strip():
            for part in self._split_args(args_str):
                if '=' in part and part.split('=')[0].strip().isidentifier():
                    k, v = part.split('=', 1)
                    kwargs[k.strip()] = self._parse_value(v.strip())
                else:
                    args.append(self._parse_value(part))
        return FunctionCall(name=name, args=args, kwargs=kwargs)

    def _split_args(self, s: str) -> List[str]:
        """Split comma-separated args, respecting nested parens"""
        out = []
        cur, depth = [], 0
        for c in s:
            if c == '(':
                depth += 1
                cur.append(c)
            elif c == ')':
                depth -= 1
                cur.append(c)
            elif c == ',' and depth == 0:
                out.append(''.join(cur).strip())
                cur = []
            else:
                cur.append(c)
        if cur:
            out.append(''.join(cur).strip())
        return out

    def _parse_value(self, s: str) -> Any:
        """Parse value: number, string, or expression"""
        s = s.strip()
        if self.NUMBER.match(s):
            return float(s) if '.' in s else int(s)
        if (s.startswith('"') and s.endswith('"')) or (s.startswith("'") and s.endswith("'")):
            return s[1:-1]
        return s

    def _split_by_dots(self, expr: str) -> List[str]:
        """Split by dots, respecting parens and brackets"""
        out = []
        cur, paren, bracket = [], 0, 0
        i = 0
        while i < len(expr):
            c = expr[i]
            if c == '(':
                paren += 1
                cur.append(c)
            elif c == ')':
                paren -= 1
                cur.append(c)
            elif c == '[':
                bracket += 1
                cur.append(c)
            elif c == ']':
                bracket -= 1
                cur.append(c)
            elif c == '.' and paren == 0 and bracket == 0:
                out.append(''.join(cur))
                cur = []
            else:
                cur.append(c)
            i += 1
        if cur:
            out.append(''.join(cur))
        return out

    def parse_multiple_ids(self, s: str) -> List[AdvisoryID]:
        """Parse [CLIENT:Smith, CLIENT:Jones] or [CLIENT:Smith, Jones]"""
        s = s.strip()
        if s.startswith('[') and s.endswith(']'):
            s = s[1:-1]
        ids = []
        first_prefix = None
        for part in s.split(','):
            part = part.strip()
            if not part:
                continue
            if ':' in part:
                pid = self.parse_id(part)
                first_prefix = pid.parts[0][0] if pid.parts else None
                ids.append(pid)
            elif first_prefix:
                ids.append(self.parse_id(f"{first_prefix}:{part}"))
            else:
                raise ValueError(f"First ID must have prefix. Got: {part}")
        return ids

    def parse_expression(self, expr: str) -> Union[Expression, VariableExpression, BinaryOperation, ScalarLiteral]:
        """Parse ID.ITEM().FUNCTION() or variable.Function() or binary op"""
        expr = expr.strip()
        if not expr:
            raise ValueError("Empty expression")

        # Strip leading = (Excel-style)
        if expr.startswith('='):
            expr = expr[1:].strip()

        # Binary ops
        for op in ['+', '-', '*', '/']:
            idx = self._find_top_level_op(expr, op)
            if idx >= 0:
                left = self.parse_expression(expr[:idx].strip())
                right = self.parse_expression(expr[idx + 1:].strip())
                return BinaryOperation(left=left, operator=op, right=right)

        parts = self._split_by_dots(expr)
        if not parts:
            raise ValueError(f"Invalid expression: {expr}")

        # Scalar literal
        if len(parts) == 1 and self.NUMBER.match(parts[0]):
            v = float(parts[0]) if '.' in parts[0] else int(parts[0])
            return ScalarLiteral(value=v)

        # Variable.Function() - no colon in first part
        if ':' not in parts[0] and not parts[0].startswith('['):
            funcs = [self.parse_function_call(p) for p in parts[1:]]
            return VariableExpression(variable_name=parts[0], functions=funcs)

        # ID.ITEM().FUNCTION() - ID can be hierarchical (CLIENT:Smith.ACCOUNT:401k)
        # Filter() is an ID-level function (filters IDs before ITEM); ITEM loads data
        if parts[0].startswith('['):
            ids = self.parse_multiple_ids(parts[0])
            rest = parts[1:]
        else:
            # Consume leading ID segments (ENTITY:Symbol) until we hit something with ()
            id_segments = []
            rest = []
            for i, p in enumerate(parts):
                if self.ID_PATTERN.match(p) and '(' not in p:
                    id_segments.append(p)
                else:
                    rest = parts[i:]
                    break
            if not id_segments:
                raise ValueError(f"Invalid ID in expression: {expr}")
            ids = [self.parse_id('.'.join(id_segments))]

        if not rest:
            raise ValueError(f"Expected ID.ITEM(), got: {expr}")

        # Find ITEM: first part with () that loads data (skip Filter, Where - they are functions)
        ID_LEVEL_OR_DATA_FUNCS = {"Filter", "Where"}
        item_idx = None
        for i, p in enumerate(rest):
            if '(' in p:
                fc = self.parse_function_call(p)
                if fc.name not in ID_LEVEL_OR_DATA_FUNCS:
                    item_idx = i
                    item = self.parse_item(p)
                    break
        if item_idx is None:
            raise ValueError(f"Expected ITEM (e.g. NetWorth, PortfolioValue), got: {expr}")

        funcs = [self.parse_function_call(p) for p in rest[:item_idx]] + [
            self.parse_function_call(p) for p in rest[item_idx + 1:]
        ]
        return Expression(ids=ids, item=item, functions=funcs)

    def _find_top_level_op(self, expr: str, op: str) -> int:
        """Find rightmost top-level operator (lowest precedence)"""
        depth = 0
        last = -1
        for i, c in enumerate(expr):
            if c in '([':
                depth += 1
            elif c in ')]':
                depth -= 1
            elif depth == 0 and c == op:
                if op == '-':
                    # Skip unary minus (leading) or minus inside identifier (e.g. 401k-Fidelity)
                    if i == 0:
                        continue
                    if expr[i - 1] not in ' )]\t':
                        continue
                if op == '*':
                    # Skip * when part of ID (e.g. CLIENT:*)
                    if i > 0 and expr[i - 1] == ':':
                        continue
                last = i
        return last

    def parse_statement(self, stmt: str) -> Union[VariableAssignment, Expression, BinaryOperation, VariableExpression]:
        """Parse statement: variable = expr or expr"""
        stmt = stmt.strip()
        if stmt.startswith('#'):
            raise ValueError("Statement is a comment")
        # Strip comments
        if '#' in stmt:
            stmt = stmt[:stmt.index('#')].rstrip()
        if not stmt:
            raise ValueError("Empty statement")

        if stmt.startswith('='):
            stmt = stmt[1:].strip()

        # Variable assignment
        eq = stmt.find('=')
        if eq > 0:
            left = stmt[:eq].strip()
            right = stmt[eq + 1:].strip()
            if self.VARIABLE.match(left) and '.' not in left:
                return VariableAssignment(
                    variable_name=left,
                    expression=self.parse_expression(right)
                )
        return self.parse_expression(stmt)


def parse(stmt: str):
    """Convenience: parse a DSL statement."""
    return AdvisorDSLParser().parse_statement(stmt)
