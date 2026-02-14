# AdvisorDSL Examples

## Running outside Cursor

1. **Install dependencies** (from project root):

   ```bash
   cd /path/to/AdvisorDSL
   pip install -r requirements.txt
   ```

2. **Start Jupyter** from the project root so data paths resolve correctly:

   ```bash
   jupyter notebook examples/AdvisorDSL_Examples.ipynb
   ```

   Or with JupyterLab:

   ```bash
   jupyter lab examples/AdvisorDSL_Examples.ipynb
   ```

3. **Load the magic** by running the first cell: `%load_ext src.jupyter_magic`

## Usage

1. Use `%dsl` for a single line: `%dsl CLIENT:Smith.NetWorth().Sum()`
2. Use `%%dsl` for a cell: type DSL directly, one statement per line

## Custom Data Path

If the notebook is not in the project root, use `-b` to set the base path:

```python
%%dsl -b /path/to/AdvisorDSL
CLIENT:Smith.NetWorth()
```
