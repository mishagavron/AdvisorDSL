"""
AdvisorDSL Jupyter Magic

Register with: %load_ext src.jupyter_magic

Then use:
  %dsl CLIENT:Smith.NetWorth().Sum()
  %%dsl
  CLIENT:Smith.NetWorth()
  [CLIENT:Smith, CLIENT:Jones].PortfolioValue().Mean()
"""

from pathlib import Path

from IPython.core.magic import Magics, cell_magic, line_magic, magics_class

try:
    import pandas as pd
    HAS_PANDAS = True
except ImportError:
    HAS_PANDAS = False


@magics_class
class AdvisorDSLMagics(Magics):
    """Jupyter magics for executing AdvisorDSL expressions."""

    def __init__(self, shell, base_path=None):
        super().__init__(shell)
        self._engine = None
        if base_path is None:
            try:
                base_path = Path(__file__).resolve().parent.parent
            except NameError:
                base_path = Path.cwd()
        self._base_path = Path(base_path)

    @property
    def engine(self):
        if self._engine is None:
            from .core import AdvisorDSLEngine
            self._engine = AdvisorDSLEngine(self._base_path)
        return self._engine

    def _display(self, result):
        """Return result for notebook display (DataFrames render automatically)."""
        return result

    @line_magic("dsl")
    def dsl_line(self, line):
        """Execute a single AdvisorDSL expression (line magic)."""
        stmt = line.strip()
        if not stmt:
            return
        result = self.engine.execute(stmt)
        return self._display(result)

    @cell_magic("dsl")
    def dsl_cell(self, line, cell):
        """Execute cell content as AdvisorDSL (cell magic)."""
        if line.strip():
            # Parse -b /path or --base /path for custom data path
            parts = line.strip().split()
            for i, p in enumerate(parts):
                if p in ("-b", "--base") and i + 1 < len(parts):
                    from .core import AdvisorDSLEngine
                    self._engine = AdvisorDSLEngine(Path(parts[i + 1]))
                    break
        lines = [
            ln.strip() for ln in cell.strip().splitlines()
            if ln.strip() and not ln.strip().startswith("#")
        ]
        last_result = None
        for stmt in lines:
            if stmt:
                last_result = self.engine.execute(stmt)
        return self._display(last_result) if last_result is not None else None


def load_ipython_extension(ipython):
    """Load the AdvisorDSL magic extension."""
    # Use project root (parent of src) as base path when possible
    try:
        import src.jupyter_magic as _mod
        base = Path(_mod.__file__).parent.parent
    except Exception:
        base = Path.cwd()
    ipython.register_magics(AdvisorDSLMagics)
