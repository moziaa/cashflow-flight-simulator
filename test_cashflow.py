import copy
import unittest
from cashflow import simulate, money

BASE = {'start':'2026-12-01','end':'2026-12-03','opening':'0.00','events':[]}

def event(day, value): return {'date':day,'label':'Synthetic','amount':value}

class CashflowTests(unittest.TestCase):
    def test_exact_cents(self):
        data = {**BASE,'events':[event(BASE['start'],'0.10'),event(BASE['start'],'0.20')]}
        self.assertEqual(simulate(data)['closing'],'0.30')

    def test_same_day_net_is_order_independent(self):
        data = {**BASE,'events':[event(BASE['start'],'-20'),event(BASE['start'],'20')]}
        self.assertEqual(simulate(data)['shortfall_days'],0)
        data['events'].reverse()
        self.assertEqual(simulate(data)['lowest_closing'],'0.00')

    def test_payday_timing_changes_shortfall_not_final_total(self):
        data = {**BASE,'events':[event('2026-12-01','-50'),event('2026-12-03','100')]}
        old = simulate(data)
        data['events'][1]['date']='2026-12-01'
        new = simulate(data)
        self.assertEqual(old['closing'],new['closing'])
        self.assertEqual((old['shortfall_days'],new['shortfall_days']),(2,0))

    def test_leap_day_and_year_boundary(self):
        for start,end in [('2028-02-28','2028-03-01'),('2026-12-31','2027-01-02')]:
            self.assertEqual(len(simulate({**BASE,'start':start,'end':end})['days']),3)

    def test_negative_opening_and_no_mutation(self):
        data = {**BASE,'opening':'-1'}
        before = copy.deepcopy(data)
        self.assertEqual(simulate(data)['shortfall_days'],3)
        self.assertEqual(data,before)

    def test_reject_invalid_money(self):
        for value in [1,True,'NaN','Infinity','1.001','1e3','']:
            with self.subTest(value=value), self.assertRaises(ValueError): money(value)

    def test_reject_bad_dates_ranges_and_extra_fields(self):
        for patch in [{'start':'2026-02-30'}, {'end':'2026-11-01'}, {'end':'2028-01-01'}, {'extra':0}, {'events':[event('2027-01-01','1')]}]:
            with self.subTest(patch=patch), self.assertRaises(ValueError): simulate({**BASE,**patch})

if __name__=='__main__': unittest.main()
