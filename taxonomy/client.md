# Client Identifiers (IDs) Taxonomy - Financial Advisory Domain

This document defines the dictionary of client identifiers for the AdvisorDSL.

## Client Identifier Attributes

Each client identifier entry contains:
- **ID**: Client identifier (CLIENT:Symbol)
- **Client Name**: Full name of the client or household
- **Birth Date**: Date of birth (for retirement projections)
- **Retirement Age**: Target retirement age
- **Life Expectancy**: Expected life expectancy in years
- **Risk Tolerance**: Risk profile (Conservative, Moderate, Aggressive)
- **Advisor**: Assigned advisor ID
- **Description**: Additional information

## Client IDs

| ID | Client Name | Birth Date | Retirement Age | Life Expectancy | Risk Tolerance | Advisor | Description |
|----|-------------|------------|----------------|-----------------|----------------|---------|-------------|
| CLIENT:Smith | John Smith | 1970-05-15 | 65 | 90 | Moderate | ADV:Jones | Individual, tech executive |
| CLIENT:Jones | Mary Jones | 1975-08-22 | 67 | 92 | Conservative | ADV:Jones | Individual, healthcare professional |

## Notes

- Client IDs use CLIENT:Symbol format
- Symbol is typically last name or household identifier
