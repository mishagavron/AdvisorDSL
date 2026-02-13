"""CLI entry point for AdvisorDSL."""

import sys
from pathlib import Path

from .core import AdvisorDSLEngine, execute


def main():
    base = Path(__file__).parent.parent
    engine = AdvisorDSLEngine(base)
    if len(sys.argv) < 2:
        print("Usage: python -m src \"CLIENT:Smith.NetWorth().Sum()\"")
        return 1
    stmt = " ".join(sys.argv[1:])
    try:
        result = engine.execute(stmt)
        if hasattr(result, "to_string"):
            print(result.to_string())
        else:
            print(result)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
