# Advisory ITEM Taxonomy

This document defines the ITEMs (attributes) available for CLIENT entities in the AdvisorDSL.

## Client Profile ITEMs

| ITEM Code | ITEM Name | Category | Measurement Type | Unit | Description |
|-----------|-----------|----------|------------------|------|-------------|
| NetWorth | Net Worth | Client Profile | LVL | CUR | Total client net worth |
| RiskTolerance | Risk Tolerance | Client Profile | LVL |   | Risk profile classification |
| BirthDate | Birth Date | Client Profile | LVL | DTE | Client date of birth |

## Cash Flow ITEMs

| ITEM Code | ITEM Name | Category | Measurement Type | Unit | Description |
|-----------|-----------|----------|------------------|------|-------------|
| StreamAmount | Stream Amount | Cash Flow | FLW | CUR | Income or expense stream amount |
| IncomeAmount | Income Amount | Cash Flow | FLW | CUR | Total income |
| ExpenseAmount | Expense Amount | Cash Flow | FLW | CUR | Total expenses |
| NetCashFlow | Net Cash Flow | Cash Flow | FLW | CUR | Income minus expenses |

## Goals ITEMs

| ITEM Code | ITEM Name | Category | Measurement Type | Unit | Description |
|-----------|-----------|----------|------------------|------|-------------|
| GoalTargetAmount | Goal Target Amount | Goals | LVL | CUR | Target amount for a goal |
| GoalTargetDate | Goal Target Date | Goals | LVL | YR | Target date for a goal |
| GoalProgress | Goal Progress | Goals | RAT |   | Percentage funded toward goal |

## Portfolio ITEMs

| ITEM Code | ITEM Name | Category | Measurement Type | Unit | Description |
|-----------|-----------|----------|------------------|------|-------------|
| PortfolioValue | Portfolio Value | Portfolio | LVL | CUR | Total portfolio value |
| AccountBalance | Account Balance | Portfolio | LVL | CUR | Account balance |
