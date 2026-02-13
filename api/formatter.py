"""
Format AdvisorDSL execution results for API response.
"""

from typing import Any, Dict

try:
    import pandas as pd
except ImportError:
    pd = None


def format_result(result: Any) -> Dict[str, Any]:
    """
    Convert engine result to API-friendly dict.
    Returns: { "result_type": "scalar"|"dataframe"|"series", "result": ..., "html": "..." (optional) }
    """
    if pd is not None and isinstance(result, pd.DataFrame):
        if result.empty:
            return {
                "result_type": "dataframe",
                "result": {"columns": [], "data": []},
                "html": "<p>No data.</p>",
            }
        records = result.reset_index().to_dict(orient="records")
        # Convert non-JSON-serializable types
        for r in records:
            for k, v in r.items():
                if hasattr(v, "item"):  # numpy scalar
                    r[k] = v.item()
                elif pd.isna(v):
                    r[k] = None
        return {
            "result_type": "dataframe",
            "result": {"columns": list(result.columns), "data": records},
            "html": result.to_html(classes="dsl-table"),
        }
    if pd is not None and isinstance(result, pd.Series):
        d = result.to_dict()
        for k, v in d.items():
            if hasattr(v, "item"):
                d[k] = v.item()
            elif pd.isna(v):
                d[k] = None
        return {
            "result_type": "series",
            "result": d,
            "html": result.to_frame().to_html(classes="dsl-table"),
        }
    if isinstance(result, (int, float)):
        return {"result_type": "scalar", "result": float(result)}
    if hasattr(result, "item"):
        try:
            return {"result_type": "scalar", "result": float(result.item())}
        except (ValueError, AttributeError):
            pass
    return {"result_type": "other", "result": str(result)}
