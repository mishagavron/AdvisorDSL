# AdvisorDSL

Financial Advisory Domain Specific Language (DSL) for client-centric analysis.

## Overview

AdvisorDSL enables financial advisors to retrieve, analyze, and project client data using an Excel-like formula interface. The DSL is modeled for the advisory domain with entities such as CLIENT, PORTFOLIO, INCOME_STREAM, EXPENSE_STREAM, and GOAL.

## Structure

```
AdvisorDSL/
├── src/
│   ├── core/           # Parser, engine, data loader
│   └── functions/     # Advisory-specific function implementations
├── taxonomy/          # Client IDs, items, catalog, function definitions
├── specification/     # DSL model and function specifications
├── data/              # Advisory catalog data
└── tests/             # Test suite
```

## Getting Started

_TBD_

## Related

- **FinDSL**: Investment research DSL (instrument-centric)
- AdvisorDSL can invoke FinDSL for instrument-level data when needed.
