# Advisory Data Catalog

This document defines the catalog of available data for CLIENT.ITEM combinations in the Financial Advisory domain.

## Catalog Structure

Each catalog entry contains:
- **ID**: Client or entity identifier (from client.md)
- **ITEM**: Client/financial attribute (from items.md)
- **Measurement Type**: Level (LVL) or Flow (FLW)
- **Frequency**: D, W, M, Q, Y
- **Unit**: Unit of measurement (CUR, PA, RAT, etc.)
- **Currency**: Currency code when Unit is CUR

## Catalog Entries

| ID | ITEM | Measurement Type | Frequency | Unit | Currency |
|----|------|------------------|-----------|------|----------|
| CLIENT:Smith | NetWorth | LVL | M | CUR | USD |
| CLIENT:Jones | NetWorth | LVL | M | CUR | USD |

## Notes

- Add entries as data sources are configured
- Hierarchical IDs (e.g. CLIENT:Smith.INCOME:Salary) supported for streams and sub-entities
