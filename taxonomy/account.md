# Account Taxonomy - Financial Advisory Domain

This document defines accounts within portfolios. Each account contains holdings (positions).

## Account Attributes

- **ID**: Account identifier (CLIENT:Symbol.ACCOUNT:AccountId)
- **Portfolio ID**: Parent portfolio
- **Account Name**: Display name
- **Account Type**: 401k, IRA, Brokerage, etc.
- **Custodian**: Institution holding the account

## Accounts

| ID | Portfolio ID | Account Name | Account Type | Custodian |
|----|--------------|--------------|--------------|-----------|
| CLIENT:Smith.ACCOUNT:401k-Fidelity | CLIENT:Smith.PORTFOLIO:401k | Smith 401k | 401k | Fidelity |
| CLIENT:Smith.ACCOUNT:Brokerage-Schwab | CLIENT:Smith.PORTFOLIO:Brokerage | Smith Brokerage | Brokerage | Schwab |
| CLIENT:Jones.ACCOUNT:401k-Vanguard | CLIENT:Jones.PORTFOLIO:401k | Jones 401k | 401k | Vanguard |
| CLIENT:Jones.ACCOUNT:Brokerage-Schwab | CLIENT:Jones.PORTFOLIO:Brokerage | Jones Brokerage | Brokerage | Schwab |
| CLIENT:Johnson.ACCOUNT:401k-Fidelity | CLIENT:Johnson.PORTFOLIO:401k | Johnson 401k | 401k | Fidelity |
| CLIENT:Johnson.ACCOUNT:Brokerage-IBKR | CLIENT:Johnson.PORTFOLIO:Brokerage | Johnson Brokerage | Brokerage | Interactive Brokers |
| CLIENT:Williams.ACCOUNT:401k-Vanguard | CLIENT:Williams.PORTFOLIO:401k | Williams 401k | 401k | Vanguard |
| CLIENT:Williams.ACCOUNT:Brokerage-Schwab | CLIENT:Williams.PORTFOLIO:Brokerage | Williams Brokerage | Brokerage | Schwab |
| CLIENT:Brown.ACCOUNT:401k-Fidelity | CLIENT:Brown.PORTFOLIO:401k | Brown 401k | 401k | Fidelity |
| CLIENT:Brown.ACCOUNT:Brokerage-Fidelity | CLIENT:Brown.PORTFOLIO:Brokerage | Brown Brokerage | Brokerage | Fidelity |

## Accounts and Their Holdings

Each account contains holdings (positions). See holdings.md for position inventory.

| Account ID | Holdings (Equities) |
|------------|---------------------|
| CLIENT:Smith.ACCOUNT:401k-Fidelity | IDX:SPX, FND:VTI, EQT:MSFT |
| CLIENT:Smith.ACCOUNT:Brokerage-Schwab | EQT:AAPL, EQT:GOOGL, EQT:MSFT |
| CLIENT:Jones.ACCOUNT:401k-Vanguard | IDX:SPX, FND:SCHX, EQT:AAPL |
| CLIENT:Jones.ACCOUNT:Brokerage-Schwab | EQT:MSFT, EQT:AAPL |
| CLIENT:Johnson.ACCOUNT:401k-Fidelity | IDX:QQQ, EQT:MSFT, EQT:GOOGL |
| CLIENT:Johnson.ACCOUNT:Brokerage-IBKR | EQT:AAPL, EQT:MSFT, IDX:SPX |
| CLIENT:Williams.ACCOUNT:401k-Vanguard | FND:VTI, IDX:SPX |
| CLIENT:Williams.ACCOUNT:Brokerage-Schwab | EQT:GOOGL, EQT:MSFT |
| CLIENT:Brown.ACCOUNT:401k-Fidelity | IDX:SPX, FND:VTI, EQT:AAPL |
| CLIENT:Brown.ACCOUNT:Brokerage-Fidelity | EQT:MSFT, EQT:AAPL, EQT:GOOGL |

## Notes

- Each client has one 401k and one brokerage account
- Holdings (positions) for each account in holdings.md
- Monthly historical position data (amounts, P&L, close dates) in data/holdings_data.md
