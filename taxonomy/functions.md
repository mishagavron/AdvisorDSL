# Advisory Functions Taxonomy

This document defines the dictionary of functions available in the AdvisorDSL.

## Function Structure

Each function entry contains:
- **Function Name**: Name of the function
- **Description**: Description of what the function does
- **ID Support**: Single ID, Multiple IDs, or Both
- **Dimension**: Date, ID, or Element-wise

---

## Statistical Functions (from FinDSL)

| Function Name | Description | ID Support | Dimension |
|---------------|-------------|------------|-----------|
| Mean | Calculate arithmetic mean | Both | Date |
| Sum | Sum values | Both | Date |
| StdDev | Standard deviation | Both | Date |
| Min | Minimum value | Both | Date |
| Max | Maximum value | Both | Date |

---

## Advisory-Specific Functions

| Function Name | Description | ID Support | Dimension |
|---------------|-------------|------------|-----------|
| NetCashFlow | Income - Expenses | Both | Date |
| GoalProgress | % funded toward goal | Single | Date |
| WithdrawalSustainable | Sustainability check (e.g. 4% rule) | Single | Date |
| MonteCarloScenarios | Project future outcomes | Single | Date |
| RebalanceRecommendation | Rebalancing trade recommendations | Single | Date |
| TaxProjection | Tax on withdrawals | Single | Date |

---

## Time Series Functions (from FinDSL)

| Function Name | Description | ID Support | Dimension |
|---------------|-------------|------------|-----------|
| Returns | Periodic returns | Both | Date |
| CumulativeReturns | Cumulative returns | Both | Date |
| Resample | Resample to different frequency | Both | Date |
| Lag | Shift by periods | Both | Date |
| GrowthRate | Growth rate over period | Both | Date |
