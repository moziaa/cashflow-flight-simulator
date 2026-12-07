# Cashflow Flight Simulator

A local what-if calendar for household cash flow. Move a fictional payday, bill or unexpected expense and see which days close below zero—even when the final balance is unchanged.

## Run

Python 3.9+, standard library only. No account, bank connection, credentials or network calls.

```sh
python3 cashflow.py example.json
python3 cashflow.py example.json --json
python3 -m unittest -v
```

The fictional example starts with 300.00, pays a 450.00 bill before a 900.00 payday, and includes a 200.00 repair. It closes at 550.00 but has two shortfall days. Copy the example and move payday from December 4 to December 2 to compare: the closing total stays 550.00 and the shortfall days disappear under the stated daily-net assumption.

## Scenario format and assumptions

`start` and `end` are inclusive YYYY-MM-DD dates (1–366 days). `opening` is the balance before the first day. Each event has `date`, `label` and a signed `amount`: positive for income, negative for an outflow. Amounts must be strings such as `"125.50"`, with at most two decimal places. Exact integer cents are used after Decimal parsing. All events must be inside the range; none are silently discarded. Unknown fields are rejected. Up to 2,000 events and 1 MB input.

Use one currency with two decimal places; there is no currency conversion. All same-day amounts net together. Intraday overdrafts, posting order, bank holidays, settlement delays, fees, interest and recurring payments are **not** modeled. Enter each event explicitly. Lowest balance means lowest daily closing balance, with the earliest date winning ties. These are scenario calculations, not bank predictions or investment recommendations.

This first release is a terminal table and JSON engine; it has no graphical dashboard or automatic scenario comparison. Edit a copy and run again to explore a change. The tool prints your labels and balances, so keep real data outside the repository and consider terminal logs, redirected output and backups. Public examples are synthetic. No files are modified by the program.

Tests cover exact cents, same-day netting, payday timing, leap days, year boundaries, negative openings, invalid inputs and no input mutation. Future work: side-by-side scenario comparison and a visual calendar. MIT licensed.
