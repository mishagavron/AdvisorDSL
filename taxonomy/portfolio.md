# Portfolio Taxonomy - Financial Advisory Domain

This document defines portfolios for clients. Each portfolio groups one or more accounts.

## Portfolio Attributes

- **ID**: Portfolio identifier (CLIENT:Symbol.PORTFOLIO:PortfolioId)
- **Client ID**: Parent client
- **Portfolio Name**: Display name
- **Description**: Portfolio purpose (consolidated, 401k, brokerage, etc.)

## Portfolios

| ID | Client ID | Portfolio Name | Description |
|----|-----------|----------------|-------------|
| CLIENT:Smith.PORTFOLIO:All | CLIENT:Smith | All | Consolidated across all accounts |
| CLIENT:Smith.PORTFOLIO:401k | CLIENT:Smith | 401k | 401(k) retirement accounts |
| CLIENT:Smith.PORTFOLIO:Brokerage | CLIENT:Smith | Brokerage | Taxable brokerage accounts |
| CLIENT:Jones.PORTFOLIO:All | CLIENT:Jones | All | Consolidated |
| CLIENT:Jones.PORTFOLIO:401k | CLIENT:Jones | 401k | 401(k) accounts |
| CLIENT:Jones.PORTFOLIO:Brokerage | CLIENT:Jones | Brokerage | Taxable brokerage |
| CLIENT:Johnson.PORTFOLIO:All | CLIENT:Johnson | All | Consolidated |
| CLIENT:Johnson.PORTFOLIO:401k | CLIENT:Johnson | 401k | 401(k) accounts |
| CLIENT:Johnson.PORTFOLIO:Brokerage | CLIENT:Johnson | Brokerage | Taxable brokerage |
| CLIENT:Williams.PORTFOLIO:All | CLIENT:Williams | All | Consolidated |
| CLIENT:Williams.PORTFOLIO:401k | CLIENT:Williams | 401k | 401(k) accounts |
| CLIENT:Williams.PORTFOLIO:Brokerage | CLIENT:Williams | Brokerage | Taxable brokerage |
| CLIENT:Brown.PORTFOLIO:All | CLIENT:Brown | All | Consolidated |
| CLIENT:Brown.PORTFOLIO:401k | CLIENT:Brown | 401k | 401(k) accounts |
| CLIENT:Brown.PORTFOLIO:Brokerage | CLIENT:Brown | Brokerage | Taxable brokerage |

## Portfolios and Their Accounts

Each portfolio contains one or more accounts. See account.md for full account details.

| Portfolio ID | Accounts |
|--------------|----------|
| CLIENT:Smith.PORTFOLIO:All | CLIENT:Smith.ACCOUNT:401k-Fidelity, CLIENT:Smith.ACCOUNT:Brokerage-Schwab |
| CLIENT:Smith.PORTFOLIO:401k | CLIENT:Smith.ACCOUNT:401k-Fidelity |
| CLIENT:Smith.PORTFOLIO:Brokerage | CLIENT:Smith.ACCOUNT:Brokerage-Schwab |
| CLIENT:Jones.PORTFOLIO:All | CLIENT:Jones.ACCOUNT:401k-Vanguard, CLIENT:Jones.ACCOUNT:Brokerage-Schwab |
| CLIENT:Jones.PORTFOLIO:401k | CLIENT:Jones.ACCOUNT:401k-Vanguard |
| CLIENT:Jones.PORTFOLIO:Brokerage | CLIENT:Jones.ACCOUNT:Brokerage-Schwab |
| CLIENT:Johnson.PORTFOLIO:All | CLIENT:Johnson.ACCOUNT:401k-Fidelity, CLIENT:Johnson.ACCOUNT:Brokerage-IBKR |
| CLIENT:Johnson.PORTFOLIO:401k | CLIENT:Johnson.ACCOUNT:401k-Fidelity |
| CLIENT:Johnson.PORTFOLIO:Brokerage | CLIENT:Johnson.ACCOUNT:Brokerage-IBKR |
| CLIENT:Williams.PORTFOLIO:All | CLIENT:Williams.ACCOUNT:401k-Vanguard, CLIENT:Williams.ACCOUNT:Brokerage-Schwab |
| CLIENT:Williams.PORTFOLIO:401k | CLIENT:Williams.ACCOUNT:401k-Vanguard |
| CLIENT:Williams.PORTFOLIO:Brokerage | CLIENT:Williams.ACCOUNT:Brokerage-Schwab |
| CLIENT:Brown.PORTFOLIO:All | CLIENT:Brown.ACCOUNT:401k-Fidelity, CLIENT:Brown.ACCOUNT:Brokerage-Fidelity |
| CLIENT:Brown.PORTFOLIO:401k | CLIENT:Brown.ACCOUNT:401k-Fidelity |
| CLIENT:Brown.PORTFOLIO:Brokerage | CLIENT:Brown.ACCOUNT:Brokerage-Fidelity |

## Notes

- Portfolio:All aggregates all accounts for the client
- Portfolio:401k and Portfolio:Brokerage are account-type groupings
- Account details and holdings in account.md and holdings.md
