# Advisory ITEM Taxonomy

This document defines the ITEMs (attributes) available for CLIENT entities in the AdvisorDSL.

## Client Profile ITEMs

| ITEM Code | ITEM Name | Category | Measurement Type | Unit | Description |
|-----------|-----------|----------|------------------|------|-------------|
| NetWorth | Net Worth | Client Profile | LVL | CUR | Total client net worth |
| ClientName | Client Name | Client Profile | LVL | TXT | Full name of client or household |
| RiskTolerance | Risk Tolerance | Client Profile | LVL |   | Risk profile classification |
| BirthDate | Birth Date | Client Profile | LVL | DTE | Client date of birth |
| Advisor | Advisor | Client Profile | LVL | TXT | Assigned advisor ID (ADV:Symbol) |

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
| PositionValue | Position Value | Portfolio | LVL | CUR | Value of a holding |
| Quantity | Quantity | Portfolio | LVL | QTY | Shares or units of holding |
| Contribution | Contribution | Portfolio | FLW | CUR | Contribution amount (flow) |
| Withdrawal | Withdrawal | Portfolio | FLW | CUR | Withdrawal amount (flow) |
| AssetAllocation | Asset Allocation | Portfolio | LVL | PA | Allocation by asset class |
| PerformanceReturn | Performance Return | Portfolio | FLW | PA | Period return |
| Symbols | Symbols | Portfolio | LVL | TXT | Financial Instruments |

## Liability ITEMs

| ITEM Code | ITEM Name | Category | Measurement Type | Unit | Description |
|-----------|-----------|----------|------------------|------|-------------|
| Balance | Balance | Liability | LVL | CUR | Outstanding principal balance |
| MonthlyPayment | Monthly Payment | Liability | LVL | CUR | Required monthly payment |
| InterestRate | Interest Rate | Liability | LVL | PA | Interest rate (APR) |
| LiabilityAmount | Liability Amount | Liability | LVL | CUR | Aggregate liability (client-level) |

## Property ITEMs

| ITEM Code | ITEM Name | Category | Measurement Type | Unit | Description |
|-----------|-----------|----------|------------------|------|-------------|
| PropertyValue | Property Value | Property | LVL | CUR | Market value of property |
| Equity | Equity | Property | LVL | CUR | Property value minus mortgage |
| PropertyValueAmount | Property Value Amount | Property | LVL | CUR | Aggregate property value (client-level) |

## Policy (Insurance) ITEMs

| ITEM Code | ITEM Name | Category | Measurement Type | Unit | Description |
|-----------|-----------|----------|------------------|------|-------------|
| PolicyName | Policy Name | Policy | LVL | TXT | Display name of the policy (e.g. Life, Disability, Long-Term Care) |
| CoverageAmount | Coverage Amount | Policy | LVL | CUR | Death benefit or coverage |
| Premium | Premium | Policy | FLW | CUR | Premium payment |
| CashValue | Cash Value | Policy | LVL | CUR | Cash value (whole/universal life) |
| CoverageAmountTotal | Coverage Amount Total | Policy | LVL | CUR | Total coverage (client-level aggregate or per-policy) |

## Benefit ITEMs

| ITEM Code | ITEM Name | Category | Measurement Type | Unit | Description |
|-----------|-----------|----------|------------------|------|-------------|
| ProjectedBenefit | Projected Benefit | Benefit | LVL | CUR | Projected benefit amount |
| MonthlyBenefit | Monthly Benefit | Benefit | LVL | CUR | Monthly benefit amount |
| StartDate | Start Date | Benefit | LVL | DTE | Benefit start date |

## Household ITEMs

| ITEM Code | ITEM Name | Category | Measurement Type | Unit | Description |
|-----------|-----------|----------|------------------|------|-------------|
| HouseholdMembers | Household Members | Household | LVL | TXT | Client household composition (member, relationship) |
| BirthDate | Birth Date | Household | LVL | DTE | Household member birth date |
| Relationship | Relationship | Household | LVL | TXT | Relationship to primary client |
| IncomeAmount | Income Amount | Household | FLW | CUR | Household member income |
| EducationGoal | Education Goal | Household | LVL | CUR | Education goal (for dependents) |
| SupportAmount | Support Amount | Household | FLW | CUR | Support/care amount |

## Employer ITEMs

| ITEM Code | ITEM Name | Category | Measurement Type | Unit | Description |
|-----------|-----------|----------|------------------|------|-------------|
| MatchRate | Match Rate | Employer | LVL | PA | 401k match rate |
| MatchCap | Match Cap | Employer | LVL | PA | Match cap (% of salary) |
| VestingSchedule | Vesting Schedule | Employer | LVL | TXT | Vesting schedule |
