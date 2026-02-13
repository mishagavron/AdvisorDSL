# AdvisorDSL Examples

Run the Jupyter notebook from the **project root** so data paths resolve correctly:

```bash
cd /path/to/AdvisorDSL
jupyter notebook examples/AdvisorDSL_Examples.ipynb
```

Or with JupyterLab:

```bash
jupyter lab examples/AdvisorDSL_Examples.ipynb
```

## Usage

1. Run the first cell to load the magic: `%load_ext src.jupyter_magic`
2. Use `%dsl` for a single line: `%dsl CLIENT:Smith.NetWorth().Sum()`
3. Use `%%dsl` for a cell: type DSL directly, one statement per line

## Custom Data Path

If the notebook is not in the project root, use `-b` to set the base path:

```python
%%dsl -b /path/to/AdvisorDSL
CLIENT:Smith.NetWorth()
```
