# Holdings (Position) Taxonomy - Financial Advisory Domain

This document defines holdings (positions) within accounts. Each holding represents an equity position with open and closed position data.

## Entity Hierarchy

```
CLIENT → PORTFOLIO → ACCOUNT → HOLDING (Position)
```

## Position Attributes

| Attribute | Description | Type | Unit | Notes |
|-----------|-------------|------|------|-------|
| **Equity** | Instrument ID (e.g., EQT:MSFT, IDX:SPX) | Identifier | — | FinDSL instrument reference |
| **OpenPositionAmount** | Market value of open position | LVL | CUR | Month-end snapshot |
| **OpenPositionCurrency** | Currency of position (USD, etc.) | LVL | CCY | |
| **OpenPositionUnrealizedPnL** | Unrealized gain/loss vs cost basis | LVL | CUR | |
| **ClosedPositionsAmount** | Cumulative amount from closed positions | LVL | CUR | 0 if never closed |
| **ClosedPositionRealizedPnL** | Cumulative realized P&L from closed positions | LVL | CUR | |
| **CloseDate** | Date position was closed | LVL | DTE | YYYY-MM-DD, blank if open |

## Position Inventory by Account

Positions are defined in account.md. Full monthly historical data is in data/holdings_data.md.

### CLIENT:Smith.ACCOUNT:401k-Fidelity

| Position ID | Equity | Description |
|-------------|--------|-------------|
| CLIENT:Smith.ACCOUNT:401k-Fidelity.HOLDING:IDX-SPX | IDX:SPX | S&P 500 Index |
| CLIENT:Smith.ACCOUNT:401k-Fidelity.HOLDING:FND-VTI | FND:VTI | Vanguard Total Stock Market |
| CLIENT:Smith.ACCOUNT:401k-Fidelity.HOLDING:EQT-MSFT | EQT:MSFT | Microsoft equity |

### CLIENT:Smith.ACCOUNT:Brokerage-Schwab

| Position ID | Equity | Description |
|-------------|--------|-------------|
| CLIENT:Smith.ACCOUNT:Brokerage-Schwab.HOLDING:EQT-AAPL | EQT:AAPL | Apple equity |
| CLIENT:Smith.ACCOUNT:Brokerage-Schwab.HOLDING:EQT-GOOGL | EQT:GOOGL | Alphabet (Google) equity |
| CLIENT:Smith.ACCOUNT:Brokerage-Schwab.HOLDING:EQT-MSFT | EQT:MSFT | Microsoft equity (closed 2022-06) |

### CLIENT:Jones.ACCOUNT:401k-Vanguard

| Position ID | Equity | Description |
|-------------|--------|-------------|
| CLIENT:Jones.ACCOUNT:401k-Vanguard.HOLDING:IDX-SPX | IDX:SPX | S&P 500 Index |
| CLIENT:Jones.ACCOUNT:401k-Vanguard.HOLDING:FND-SCHX | FND:SCHX | Schwab US Large-Cap |
| CLIENT:Jones.ACCOUNT:401k-Vanguard.HOLDING:EQT-AAPL | EQT:AAPL | Apple equity |

### CLIENT:Jones.ACCOUNT:Brokerage-Schwab

| Position ID | Equity | Description |
|-------------|--------|-------------|
| CLIENT:Jones.ACCOUNT:Brokerage-Schwab.HOLDING:EQT-MSFT | EQT:MSFT | Microsoft equity |
| CLIENT:Jones.ACCOUNT:Brokerage-Schwab.HOLDING:EQT-AAPL | EQT:AAPL | Apple equity |

### CLIENT:Johnson.ACCOUNT:401k-Fidelity

| Position ID | Equity | Description |
|-------------|--------|-------------|
| CLIENT:Johnson.ACCOUNT:401k-Fidelity.HOLDING:IDX-QQQ | IDX:QQQ | Nasdaq-100 Index |
| CLIENT:Johnson.ACCOUNT:401k-Fidelity.HOLDING:EQT-MSFT | EQT:MSFT | Microsoft equity |
| CLIENT:Johnson.ACCOUNT:401k-Fidelity.HOLDING:EQT-GOOGL | EQT:GOOGL | Alphabet equity |

### CLIENT:Johnson.ACCOUNT:Brokerage-IBKR

| Position ID | Equity | Description |
|-------------|--------|-------------|
| CLIENT:Johnson.ACCOUNT:Brokerage-IBKR.HOLDING:EQT-AAPL | EQT:AAPL | Apple equity |
| CLIENT:Johnson.ACCOUNT:Brokerage-IBKR.HOLDING:EQT-MSFT | EQT:MSFT | Microsoft equity |
| CLIENT:Johnson.ACCOUNT:Brokerage-IBKR.HOLDING:IDX-SPX | IDX:SPX | S&P 500 Index |

### CLIENT:Williams.ACCOUNT:401k-Vanguard

| Position ID | Equity | Description |
|-------------|--------|-------------|
| CLIENT:Williams.ACCOUNT:401k-Vanguard.HOLDING:FND-VTI | FND:VTI | Vanguard Total Stock Market |
| CLIENT:Williams.ACCOUNT:401k-Vanguard.HOLDING:IDX-SPX | IDX:SPX | S&P 500 Index |

### CLIENT:Williams.ACCOUNT:Brokerage-Schwab

| Position ID | Equity | Description |
|-------------|--------|-------------|
| CLIENT:Williams.ACCOUNT:Brokerage-Schwab.HOLDING:EQT-GOOGL | EQT:GOOGL | Alphabet equity (closed 2022-06) |
| CLIENT:Williams.ACCOUNT:Brokerage-Schwab.HOLDING:EQT-MSFT | EQT:MSFT | Microsoft equity |

### CLIENT:Brown.ACCOUNT:401k-Fidelity

| Position ID | Equity | Description |
|-------------|--------|-------------|
| CLIENT:Brown.ACCOUNT:401k-Fidelity.HOLDING:IDX-SPX | IDX:SPX | S&P 500 Index |
| CLIENT:Brown.ACCOUNT:401k-Fidelity.HOLDING:FND-VTI | FND:VTI | Vanguard Total Stock Market |
| CLIENT:Brown.ACCOUNT:401k-Fidelity.HOLDING:EQT-AAPL | EQT:AAPL | Apple equity |

### CLIENT:Brown.ACCOUNT:Brokerage-Fidelity

| Position ID | Equity | Description |
|-------------|--------|-------------|
| CLIENT:Brown.ACCOUNT:Brokerage-Fidelity.HOLDING:EQT-MSFT | EQT:MSFT | Microsoft equity |
| CLIENT:Brown.ACCOUNT:Brokerage-Fidelity.HOLDING:EQT-AAPL | EQT:AAPL | Apple equity |
| CLIENT:Brown.ACCOUNT:Brokerage-Fidelity.HOLDING:EQT-GOOGL | EQT:GOOGL | Alphabet equity |

## Notes

- **Position ID format**: CLIENT:Symbol.ACCOUNT:AccountId.HOLDING:Equity-Symbol (colon in equity replaced with hyphen for ID)
- **Monthly historical data**: See data/holdings_data.md for 60 months (2020-01 to 2024-12)
- **Open vs closed**: Open positions have OpenPositionAmount, UnrealizedPnL; closed positions have ClosedPositionsAmount, RealizedPnL, CloseDate
- **Equity IDs** reference FinDSL instrument universe (EQT, IDX, FND asset classes)
