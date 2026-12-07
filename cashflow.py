"""Local cash-flow scenarios with exact cents and explicit daily assumptions."""
import argparse
from datetime import date, timedelta
from decimal import Decimal
import json
from pathlib import Path
import re
import sys


def money(value):
    if not isinstance(value, str) or not re.fullmatch(r'-?\d{1,12}(\.\d{1,2})?', value):
        raise ValueError('Amounts must be decimal strings with at most two fractional digits')
    return int(Decimal(value) * 100)


def amount(cents):
    return format(Decimal(cents) / 100, '.2f')


def day(value):
    if not isinstance(value, str) or not re.fullmatch(r'\d{4}-\d{2}-\d{2}', value):
        raise ValueError('Dates must be YYYY-MM-DD')
    return date.fromisoformat(value)


def simulate(data):
    if not isinstance(data, dict) or set(data) != {'start','end','opening','events'}:
        raise ValueError('Expected start, end, opening and events only')
    start, end = day(data['start']), day(data['end'])
    count = (end-start).days + 1
    if not 1 <= count <= 366:
        raise ValueError('Scenario must cover 1 to 366 inclusive days')
    balance = money(data['opening'])
    events = data['events']
    if not isinstance(events, list) or len(events) > 2000:
        raise ValueError('Events must be a list of at most 2000 entries')
    grouped = {}
    for event in events:
        if not isinstance(event, dict) or set(event) != {'date','label','amount'}:
            raise ValueError('Each event needs date, label and amount only')
        when = day(event['date'])
        if not start <= when <= end:
            raise ValueError('Every event date must be inside the scenario')
        label = event['label']
        if not isinstance(label, str) or not label.strip() or len(label)>100 or not label.isprintable():
            raise ValueError('Labels must be 1 to 100 printable characters')
        grouped.setdefault(when, []).append((label, money(event['amount'])))
    rows = []
    for offset in range(count):
        when = start + timedelta(days=offset)
        entries = grouped.get(when, [])
        net = sum(value for _, value in entries)
        balance += net
        rows.append({'date':when.isoformat(), 'net':amount(net), 'closing':amount(balance),
                     'shortfall':balance < 0, 'events':[{'label':label,'amount':amount(value)} for label,value in entries]})
    low = min(rows,key=lambda row: Decimal(row['closing']))
    return {'opening':amount(money(data['opening'])), 'closing':amount(balance),
            'lowest_closing':low['closing'], 'lowest_date':low['date'],
            'shortfall_days':sum(row['shortfall'] for row in rows), 'days':rows,
            'assumptions':'One currency with two decimal places. Opening balance is before the first day. All same-day events net together; intraday order, fees, interest, weekends and settlement delays are not modeled. No recurring events are inferred.'}


def report(result):
    lines = ['CASHFLOW FLIGHT SIMULATOR', result['assumptions'], '',
             'DATE        NET             CLOSING         STATUS']
    for row in result['days']:
        lines.append(f"{row['date']}  {row['net']:>14}  {row['closing']:>14}  " + ('SHORTFALL' if row['shortfall'] else ''))
        lines.extend('  '+event['label']+': '+event['amount'] for event in row['events'])
    lines += ['', f"Lowest daily close: {result['lowest_closing']} on {result['lowest_date']}",
              f"Days closing below zero: {result['shortfall_days']}",
              'Scenario arithmetic only; actual bank balances can differ.']
    return '\n'.join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('scenario', type=Path)
    parser.add_argument('--json',action='store_true')
    args = parser.parse_args()
    try:
        with args.scenario.open('rb') as source: raw = source.read(1_000_001)
        if len(raw)>1_000_000: raise ValueError('Scenario must be at most 1 MB')
        result = simulate(json.loads(raw.decode('utf-8')))
    except (OSError, ValueError, UnicodeError):
        print('Invalid scenario: check the schema, dates, decimal-string amounts and file access.',file=sys.stderr)
        return 2
    print(json.dumps(result,indent=2) if args.json else report(result))
    return 0


if __name__ == '__main__': sys.exit(main())
