# DSL Model Specification

This document defines the Domain Specific Language (DSL) model specification for the Financial Advisory domain.

## Overview

The DSL follows a general structure of **ID.ITEM().FUNCTION()** where:
- **ID**: Entity identifier (e.g., `CLIENT:Smith`, `CLIENT:Smith.PORTFOLIO:401k`)
- **ITEM**: Financial attribute with optional parameters (e.g., `NetWorth()`, `StreamAmount(-1Y:0Y, M)`)
- **FUNCTION**: Analytical function applied to the data (e.g., `Sum()`, `Mean()`, `GoalProgress()`)

**Target User**: Financial advisors who are proficient with Excel but do not know how to program. The DSL is designed to feel familiar—formula-like, readable, and operable from spreadsheets or simple interfaces.

### Design Principles

1. **Excel-like familiarity**: Syntax resembles Excel formulas; advisors can think in terms of cells, ranges, and built-in functions.
2. **Entity-centric**: Everything centers on the CLIENT and related entities (portfolios, income, expenses, goals).
3. **Data abstraction**: Advisors retrieve and analyze data without knowing where it is stored (CRM, portfolio system, accounting software).
4. **No programming required**: No loops, conditionals, or variable declarations—only expressions and formulas.

### Comments

The DSL supports comments using the `#` symbol:
- **Line comments**: Everything after `#` on a line is treated as a comment and ignored
- **Full-line comments**: Lines starting with `#` are completely ignored

**Examples:**
```
# Client net worth over last year
CLIENT:Smith.NetWorth(-1Y:0Y, M)

# Total income minus expenses
CLIENT:Smith.IncomeAmount().Sum() - CLIENT:Smith.ExpenseAmount().Sum()
```

---

## Domain Entity Model

The Financial Advisory domain is governed by the following entities and relationships.

### Entity Hierarchy

```
CLIENT (root)
├── PORTFOLIO (account groupings)
│   ├── ACCOUNT (individual accounts: 401k, IRA, brokerage, etc.)
│   └── HOLDING (positions within accounts)
├── INCOME (income streams)
│   └── INCOME_STREAM (Salary, Pension, Rental, etc.)
├── EXPENSE (expense streams)
│   └── EXPENSE_STREAM (Mortgage, Utilities, Lifestyle, etc.)
├── GOAL (financial goals)
│   └── GOAL_TARGET (Retirement, Education, Home Purchase, etc.)
├── RISK (risk profile)
├── ADVISOR (assigned advisor)
└── HOUSEHOLD (household composition - optional)
```

### Core Entities

| Entity | ID Format | Description | Data Source |
|--------|-----------|-------------|-------------|
| **CLIENT** | `CLIENT:Symbol` | Individual or household (primary entity) | CRM, client onboarding |
| **PORTFOLIO** | `CLIENT:Symbol.PORTFOLIO:AccountType` | Investment portfolio (consolidated or by account type) | Portfolio management system |
| **ACCOUNT** | `CLIENT:Symbol.ACCOUNT:AccountId` | Individual account (401k, IRA, brokerage) | Custodian, portfolio system |
| **INCOME** | `CLIENT:Symbol.INCOME:StreamId` | Income stream (salary, pension, rental) | Cash flow system, tax data |
| **EXPENSE** | `CLIENT:Symbol.EXPENSE:StreamId` | Expense stream (mortgage, utilities) | Budgeting app, accounting |
| **GOAL** | `CLIENT:Symbol.GOAL:GoalId` | Financial goal (retirement, education) | Goal planning system |
| **ADVISOR** | `ADV:Symbol` | Financial advisor | CRM, practice management |

### Entity Relationships

| Relationship | Description |
|--------------|-------------|
| **CLIENT → PORTFOLIO** | One-to-many; client has one or more portfolios |
| **CLIENT → INCOME** | One-to-many; client has multiple income streams |
| **CLIENT → EXPENSE** | One-to-many; client has multiple expense streams |
| **CLIENT → GOAL** | One-to-many; client has multiple financial goals |
| **CLIENT → RISK** | One-to-one; client has a risk tolerance profile |
| **CLIENT → ADVISOR** | Many-to-one; advisor is assigned to client |
| **PORTFOLIO → ACCOUNT** | One-to-many; portfolio aggregates accounts |
| **ACCOUNT → HOLDING** | One-to-many; account contains positions |

### Data Sources

The DSL abstracts data sources. Advisors write expressions; the engine resolves data from configured sources:

| Source Type | Typical Data | Configuration |
|-------------|--------------|---------------|
| **CRM** | Client profile, risk tolerance, advisor assignment | `client.md`, `catalog.md` |
| **Portfolio System** | Holdings, account balances, performance | `catalog_data.md`, custodian feeds |
| **Cash Flow System** | Income streams, expense streams | `catalog_data.md` |
| **Goal Tracker** | Goal targets, progress, funding status | `catalog_data.md` |
| **Tax/Accounting** | Income, deductions, tax projections | `catalog_data.md` |

---

## Data Model

The DSL uses **tabular structures** (similar to pandas DataFrame or Excel ranges) as the underlying data model.

### Table Structure

- **Columns**: Entity IDs (e.g., `CLIENT:Smith`, `CLIENT:Jones`) or sub-entity IDs
- **Single ITEM**: Each table contains data for one ITEM only
- **Rows**: Time series (indexed by date) or cross-sectional data
- **Data Types**: Numeric (currency, ratios, counts) and text (classifications, labels)

### Metadata

Each table carries metadata:
- **Frequency** (D, W, M, Q, Y): Temporal frequency
- **Unit of Measurement**: CUR (currency), PA (percentage), RAT (ratio), etc.
- **Measurement Type** (LVL or FLW): Level (point-in-time) or Flow (over period)
- **Currency**: Currency code when Unit is CUR (may vary per ID)
- **ITEM Code**: The ITEM identifier for this table
- **Interval**: Start and end dates for the time series

**Metadata Sources:**
- **ID Metadata**: From `taxonomy/client.md` (and related entity taxonomies)
- **ITEM Metadata**: From `taxonomy/catalog.md` and `taxonomy/items.md`
- **Data Only**: `catalog_data.md` or configured data sources contain values, not metadata

---

## ID (Entity Identifier)

### Basic Syntax

ID syntax: `ENTITY_TYPE:Symbol`

**Examples:**
- `CLIENT:Smith` — John Smith (individual client)
- `CLIENT:Jones` — Mary Jones (individual client)
- `CLIENT:SmithHousehold` — Smith household (household client)
- `ADV:Jones` — Advisor Mary Jones
- `ADV:Smith` — Advisor John Smith

### Hierarchical ID Syntax

Sub-entities use dot notation: `CLIENT:Symbol.SUB_ENTITY:SubSymbol`

**Examples:**
- `CLIENT:Smith.PORTFOLIO:401k` — Smith's 401(k) account
- `CLIENT:Smith.PORTFOLIO:Brokerage` — Smith's brokerage portfolio
- `CLIENT:Smith.INCOME:Salary` — Smith's salary income stream
- `CLIENT:Smith.INCOME:Pension` — Smith's pension income stream
- `CLIENT:Smith.EXPENSE:Mortgage` — Smith's mortgage expense
- `CLIENT:Smith.EXPENSE:Lifestyle` — Smith's lifestyle expenses
- `CLIENT:Smith.GOAL:Retirement` — Smith's retirement goal
- `CLIENT:Smith.GOAL:Education` — Smith's education savings goal
- `CLIENT:Smith.ACCOUNT:401k-Employer1` — Specific 401(k) account

### Multiple ID Syntax

The DSL supports multiple IDs using bracket notation: `[ID1, ID2, ...]`

**Examples:**
```
# Multiple clients
[CLIENT:Smith, CLIENT:Jones].NetWorth()
# Returns table with NetWorth for both clients

# Multiple income streams for one client
[CLIENT:Smith.INCOME:Salary, CLIENT:Smith.INCOME:Pension].StreamAmount()

# Multiple goals
[CLIENT:Smith.GOAL:Retirement, CLIENT:Smith.GOAL:Education].GoalTargetAmount()
```

**Behavior:**
- Returns a table with multiple ID columns
- All IDs must resolve to the same ITEM
- Implicit entity type inheritance: `[CLIENT:Smith, Jones]` resolves to `[CLIENT:Smith, CLIENT:Jones]` when Jones is unambiguous

### Client Set (Universe) Syntax

For advisor workflows, a **client set** (universe) can be defined and reused.

**Syntax:** `CLIENTSET:name.ITEM()`

**Examples:**
```
# All clients in advisor's book
CLIENTSET:MyBook.NetWorth()

# High-net-worth clients
CLIENTSET:HNW.PortfolioValue()

# Clients nearing retirement
CLIENTSET:NearRetirement.GoalProgress(GOAL:Retirement)
```

**Behavior:**
- Client sets are stored in `taxonomy/clientset.md` (or similar)
- Each set contains a list of CLIENT IDs
- Analogous to FinDSL's `UNIVERSE:name`

### Aliases

Short names can resolve to entity IDs or expressions.

**Example:** If alias `Smith` is defined as `CLIENT:Smith`, then `Smith.NetWorth()` resolves to `CLIENT:Smith.NetWorth()`.

**Rule:** Alias names must not contain colons to avoid ambiguity with IDs.

---

## ITEM (Financial Attribute)

### Basic Syntax

ITEM syntax: `ITEM_NAME(PARAMETERS)`

**Parameters:**
1. **Date Range** (optional): Absolute or relative
2. **Frequency** (optional): D, W, M, Q, Y
3. **Goal Reference** (optional): For goal-specific ITEMs (e.g., `GoalProgress(GOAL:Retirement)`)

### Client Profile ITEMs

| ITEM Code | Description | Measurement Type | Unit |
|-----------|-------------|------------------|------|
| NetWorth | Total net worth | LVL | CUR |
| RiskTolerance | Risk profile (Conservative, Moderate, Aggressive) | LVL | TXT |
| BirthDate | Date of birth | LVL | DTE |
| RetirementAge | Target retirement age | LVL | YR |
| LifeExpectancy | Expected life expectancy | LVL | YR |
| TaxBracket | Marginal tax bracket | LVL | PA |
| Advisor | Assigned advisor ID | LVL | TXT |

### Portfolio ITEMs

| ITEM Code | Description | Measurement Type | Unit |
|-----------|-------------|------------------|------|
| PortfolioValue | Total portfolio value | LVL | CUR |
| AccountBalance | Account balance | LVL | CUR |
| PositionValue | Value of a holding | LVL | CUR |
| Quantity | Shares or units of a holding | LVL | QTY |
| Contribution | Contribution amount (flow) | FLW | CUR |
| Withdrawal | Withdrawal amount (flow) | FLW | CUR |
| AssetAllocation | Allocation by asset class | LVL | PA |
| PerformanceReturn | Period return | FLW | PA |

### Cash Flow ITEMs

| ITEM Code | Description | Measurement Type | Unit |
|-----------|-------------|------------------|------|
| StreamAmount | Income or expense stream amount | FLW | CUR |
| IncomeAmount | Total income (aggregate) | FLW | CUR |
| ExpenseAmount | Total expenses (aggregate) | FLW | CUR |
| NetCashFlow | Income minus expenses | FLW | CUR |
| DiscretionaryIncome | Income minus essential expenses | FLW | CUR |
| SavingsRate | Savings as % of income | LVL | PA |

### Goals ITEMs

| ITEM Code | Description | Measurement Type | Unit |
|-----------|-------------|------------------|------|
| GoalTargetAmount | Target amount for goal | LVL | CUR |
| GoalTargetDate | Target date for goal | LVL | YR |
| GoalCurrentBalance | Current balance allocated to goal | LVL | CUR |
| GoalProgress | Percentage funded toward goal | LVL | PA |
| GoalFundingGap | Shortfall to target | LVL | CUR |
| GoalRequiredSavings | Required monthly savings to meet goal | LVL | CUR |

### Holdings ITEM

The `Holdings()` ITEM returns the list of instrument IDs (positions) held in an account or portfolio. When chained with an ITEM like `PositionValue()`, it loads that ITEM for each holding.

**Syntax:** `ACCOUNT_ID.Holdings(PARAMETERS).ITEM()` or `PORTFOLIO_ID.Holdings(PARAMETERS).ITEM()`

**Parameters:**
- **Date Range** (optional): Time period for holdings snapshot
- **Frequency** (optional): D, W, M, Q, Y — sampling frequency for historical snapshots
- **AS_OF Date** (optional): Point-in-time reference for bi-temporal queries

**Examples:**
```
# All positions in account – returns table with columns = instrument IDs (EQT:MSFT, EQT:AAPL, etc.)
CLIENT:Smith.ACCOUNT:401k.Holdings().PositionValue()

# All positions in consolidated portfolio
CLIENT:Smith.PORTFOLIO:All.Holdings().PositionValue()

# Holdings with date range
CLIENT:Smith.ACCOUNT:401k.Holdings(-1Y:0Y, M).PositionValue()

# Quantity of each holding
CLIENT:Smith.ACCOUNT:401k.Holdings().Quantity()
```

**Behavior:**
- `Holdings()` returns a collection of instrument IDs from the portfolio/account
- Chaining with `PositionValue()`, `Quantity()`, `CostBasis()`, or other position-level ITEMs loads that attribute for each position
- Instrument IDs (e.g., `EQT:MSFT`, `EQT:AAPL`) reference the FinDSL investment universe
- Returns a table with one column per holding (instrument ID)
- For a single-account view, use `ACCOUNT`. For a consolidated view across accounts, use `PORTFOLIO`

### Date Range

**Absolute:** `START_DATE:END_DATE` (e.g., `2020-01-01:2024-12-31`)

**Relative:**
- `NetWorth(-1Y:0Y)` — Last year to today
- `StreamAmount(-5Y:0Y, M)` — Last 5 years, monthly
- `IncomeAmount(0M:+12M)` — Next 12 months (projected)

**Default:** If no date range specified, returns all available history.

### Dataset Qualification

For ITEMs from specific data sources: `DATASET:ITEM_NAME`

**Examples:**
- `CLIENT:Smith.CRM:RiskTolerance` — Risk from CRM
- `CLIENT:Smith.CUSTODIAN:AccountBalance` — Balance from custodian feed

---

## FUNCTION (Analytical Functions)

### Basic Syntax

FUNCTION syntax: `FUNCTION_NAME(PARAMETERS)`

Functions are invoked as methods on tables. The table that invokes the function becomes the input.

**Examples:**
```
CLIENT:Smith.IncomeAmount().Sum()
CLIENT:Smith.NetWorth(-1Y:0Y).Mean()
CLIENT:Smith.PortfolioValue().Returns()
[CLIENT:Smith, CLIENT:Jones].NetWorth().StdDev()
```

### Function Categories

#### Aggregation (Excel-like)

| Function | Description | Excel Analogy |
|----------|-------------|---------------|
| Sum | Sum values | SUM() |
| Mean | Arithmetic mean | AVERAGE() |
| Median | Median value | MEDIAN() |
| Min | Minimum | MIN() |
| Max | Maximum | MAX() |
| StdDev | Standard deviation | STDEV() |
| Count | Count of non-null values | COUNT() |

#### Time Series

| Function | Description |
|----------|-------------|
| Returns | Periodic returns |
| CumulativeReturns | Cumulative returns |
| GrowthRate | Growth rate over period |
| Resample | Resample to different frequency (D, W, M, Q, Y) |
| Lag | Shift by N periods |
| MovingAverage | N-period moving average |

#### Advisory-Specific

| Function | Description |
|----------|-------------|
| NetCashFlow | Income minus Expenses |
| GoalProgress | Percent funded toward a goal |
| WithdrawalSustainable | Sustainability check (e.g., 4% rule) |
| MonteCarloScenarios | Project future outcomes |
| RebalanceRecommendation | Rebalancing trade recommendations |
| TaxProjection | Tax on withdrawals |
| RetirementReadiness | Probability of meeting retirement goal |
| FundingGap | Shortfall to goal |
| RequiredSavings | Required savings rate to meet goal |

#### Comparison & Filtering

| Function | Description |
|----------|-------------|
| Filter | Filter by criteria |
| GreaterThan | Keep rows where value > threshold |
| LessThan | Keep rows where value < threshold |
| TopN | Top N by value |
| Sort | Sort by column |

#### Structure Management

| Function | Description |
|----------|-------------|
| GetId | Get list of entity IDs from table |
| GetMetadata | Get metadata (frequency, unit, etc.) |
| SaveClientset | Save current client list as named set |
| Export | Export to Excel/CSV |

---

## Variable Assignment

The DSL supports variable assignment for intermediate results.

**Examples:**
```
# Assign table to variable
smith_networth = CLIENT:Smith.NetWorth(-1Y:0Y, M)
smith_income = CLIENT:Smith.IncomeAmount(-1Y:0Y, M)

# Use in expressions
smith_networth.Mean()
smith_income.Sum() - CLIENT:Smith.ExpenseAmount().Sum()

# Assign client list
my_clients = [CLIENT:Smith, CLIENT:Jones, CLIENT:Brown]
my_clients.NetWorth()
```

---

## Excel Integration

### Formula Mode

Expressions can be used in Excel-like cells:

```
A1: =CLIENT:Smith.NetWorth()
A2: =CLIENT:Smith.IncomeAmount().Sum()
A3: =CLIENT:Smith.GoalProgress(GOAL:Retirement)
```

### Range References

For multi-client or multi-period views:

```
# Column per client
= [CLIENT:Smith, CLIENT:Jones, CLIENT:Brown].NetWorth(-1Y:0Y, M)

# Results flow into columns B, C, D (one per client)
```

### Export

```
# Export to Excel
CLIENT:Smith.NetWorth(-1Y:0Y).Export(format='excel', path='smith_networth.xlsx')
```

---

## Examples

### Basic Retrieval

```
# Single client, single ITEM
CLIENT:Smith.NetWorth()
CLIENT:Smith.PortfolioValue(-1Y:0Y, M)

# Multiple clients
[CLIENT:Smith, CLIENT:Jones].NetWorth()

# Hierarchical - income stream
CLIENT:Smith.INCOME:Salary.StreamAmount(-1Y:0Y, M)

# Hierarchical - goal
CLIENT:Smith.GOAL:Retirement.GoalTargetAmount()

# Individual positions in account (columns = instrument IDs)
CLIENT:Smith.ACCOUNT:401k.Holdings().PositionValue()

# All holdings across consolidated portfolio
CLIENT:Smith.PORTFOLIO:All.Holdings().PositionValue()
```

### Analytics

```
# Net cash flow
CLIENT:Smith.IncomeAmount().Sum() - CLIENT:Smith.ExpenseAmount().Sum()

# Average net worth over last year
CLIENT:Smith.NetWorth(-1Y:0Y, M).Mean()

# Retirement goal progress
CLIENT:Smith.GoalProgress(GOAL:Retirement)

# Portfolio return
CLIENT:Smith.PortfolioValue(-1Y:0Y).Returns()

# Sustainability check (4% rule)
CLIENT:Smith.PortfolioValue().WithdrawalSustainable(rate=0.04, horizon=30)
```

### Multi-Client

```
# Compare net worth across clients
[CLIENT:Smith, CLIENT:Jones, CLIENT:Brown].NetWorth()

# Advisor's book - total AUM
CLIENTSET:MyBook.PortfolioValue().Sum()

# Clients needing attention (low goal progress)
CLIENTSET:MyBook.Filter(GoalProgress(GOAL:Retirement) < 0.5)
```

### Complex

```
# Retirement readiness
smith = CLIENT:Smith
portfolio = smith.PortfolioValue()
income = smith.IncomeAmount().Sum()
expenses = smith.ExpenseAmount().Sum()
savings = income - expenses
readiness = smith.RetirementReadiness(portfolio, savings, GOAL:Retirement)
```

---

## Taxonomy Files

| File | Purpose |
|------|---------|
| `client.md` | Client IDs and metadata (name, birth date, risk, advisor) |
| `catalog.md` | ID.ITEM combinations with metadata (frequency, unit, currency) |
| `items.md` | ITEM definitions (code, name, category, measurement type, unit) |
| `functions.md` | Function definitions (name, description, parameters) |
| `clientset.md` | Named client sets (universe of clients) |
| `catalog_data.md` | Time series and point-in-time data values |

---

## Design Decisions

### 1. Entity-Centric vs. Instrument-Centric

**Decision:** AdvisorDSL is entity-centric (CLIENT and sub-entities). FinDSL is instrument-centric (EQT:MSFT). When instrument data is needed (e.g., holdings), AdvisorDSL can invoke FinDSL or a separate instrument data layer.

**Implementation:** CLIENT:Smith.PORTFOLIO:401k.AccountBalance() retrieves from advisory data. For position-level data, use Holdings(): CLIENT:Smith.ACCOUNT:401k.Holdings().PositionValue() returns a table with one column per instrument (EQT:MSFT, EQT:AAPL, etc.), with instrument IDs from the FinDSL investment universe.

### 2. Data Source Abstraction

**Decision:** Advisors do not specify data sources. The engine resolves data from configured connectors (CRM, portfolio system, etc.).

**Implementation:** Catalog entries map ID.ITEM to data source and location. Connectors implement a common interface.

### 3. Excel-First UX

**Decision:** The primary interface is spreadsheet-like. Advisors write formulas in cells; results appear in place.

**Implementation:** Parser supports formula prefix `=` and cell references. Results can be rendered as Excel tables or exported.

### 4. Hierarchy Support

**Decision:** Hierarchical IDs (CLIENT:Smith.INCOME:Salary) allow drilling into sub-entities without flattening the model.

**Implementation:** Parser resolves dot notation. Data loader fetches at the appropriate level (client, stream, goal, etc.).

### 5. Function Chaining

**Decision:** Functions can be chained (e.g., `NetWorth().Mean()`) up to a reasonable depth (e.g., 5 levels). Deeper chains use variables.

**Implementation:** Same as FinDSL—variable assignment breaks long chains for readability.

---

## Appendix: Entity-Attribute Matrix

| Entity | Key ITEMs |
|--------|-----------|
| CLIENT | NetWorth, RiskTolerance, BirthDate, RetirementAge, LifeExpectancy, Advisor |
| PORTFOLIO | PortfolioValue, AssetAllocation, PerformanceReturn |
| ACCOUNT | AccountBalance, Contribution, Withdrawal, Holdings().PositionValue, Holdings().Quantity |
| INCOME | StreamAmount, IncomeAmount (aggregate) |
| EXPENSE | StreamAmount, ExpenseAmount (aggregate) |
| GOAL | GoalTargetAmount, GoalTargetDate, GoalProgress, GoalFundingGap, GoalRequiredSavings |
