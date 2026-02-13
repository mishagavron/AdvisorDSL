# AdvisorDSL

Financial Advisory Domain Specific Language (DSL) for client-centric analysis.

## Overview

AdvisorDSL enables financial advisors to retrieve, analyze, and project client data using an Excel-like formula interface. The DSL is modeled for the advisory domain with entities such as CLIENT, PORTFOLIO, INCOME_STREAM, EXPENSE_STREAM, and GOAL.

## Structure

```
AdvisorDSL/
├── api/                # NLP Chat API (FastAPI + LLM)
├── web/                # Chat UI (vanilla JS)
├── src/
│   ├── core/           # Parser, engine, data loader
│   └── functions/     # Advisory-specific function implementations
├── taxonomy/          # Client IDs, items, catalog, function definitions
├── specification/     # DSL model and function specifications
├── data/              # Advisory catalog data
└── tests/             # Test suite
```

## Getting Started

### Install

```bash
pip install -r requirements.txt
```

### Usage

```python
from src.core import AdvisorDSLEngine, execute

engine = AdvisorDSLEngine()  # uses project root for data paths

# Net worth for a client
df = engine.execute("CLIENT:Smith.NetWorth()")

# Aggregations
total = engine.execute("CLIENT:Smith.NetWorth().Sum()")

# Multiple clients
df = engine.execute("[CLIENT:Smith, CLIENT:Jones].PortfolioValue()")

# Client sets
df = engine.execute("CLIENTSET:Sample.NetWorth()")

# Variable assignment and binary ops
engine.execute("income = CLIENT:Smith.IncomeAmount().Sum()")
engine.execute("expenses = CLIENT:Smith.ExpenseAmount().Sum()")
engine.execute("savings = income - expenses")

# Holdings (account-level)
df = engine.execute("CLIENT:Smith.ACCOUNT:401k-Fidelity.Holdings().PositionValue()")
```

### Chat API (NLP → DSL)

Run the web chatbot that interprets natural language and executes DSL:

```bash
pip install -r api/requirements.txt
export OPENAI_API_KEY=your_key   # for NL→DSL via LLM
uvicorn api.main:app --port 8000
```

Open http://localhost:8000 — ask questions like "What is Smith's net worth?" in plain English.

### CLI

```bash
python -m src "CLIENT:Smith.NetWorth().Sum()"
```

### Jupyter Notebook

```bash
# Run from project root
jupyter notebook examples/AdvisorDSL_Examples.ipynb
```

Load the magic: `%load_ext src.jupyter_magic`

Then use `%dsl` (line) or `%%dsl` (cell) to execute DSL directly:

```python
%dsl CLIENT:Smith.NetWorth().Sum()

%%dsl
[CLIENT:Smith, CLIENT:Jones].PortfolioValue()
income = CLIENT:Smith.IncomeAmount().Sum()
income - CLIENT:Smith.ExpenseAmount().Sum()
```

### Tests

```bash
pytest tests/ -v
```

## Related

- **FinDSL**: Investment research DSL (instrument-centric)
- AdvisorDSL can invoke FinDSL for instrument-level data when needed.
