import unittest
from datetime import date
from unittest.mock import patch
from dashboard_data import load_sales, prepare_demo_dates
from assistant import answer, calculate, local_plan, QueryError

class AssistantTests(unittest.TestCase):
    def setUp(self):
        self.y = date(2026, 12, 8)
        self.data = prepare_demo_dates(load_sales(), self.y)
        self.regions = sorted(self.data.region.unique().tolist())
        self.categories = sorted(self.data.category.unique().tolist())
    def plan(self, q):
        return local_plan(q, self.y, self.regions, self.categories)
    def test_preserved_data(self):
        self.assertEqual(len(self.data), 821)
    def test_total_30_days(self):
        r = answer('revenue last 30 days', self.data, self.y)
        self.assertIn(f"€{self.data.revenue.sum():,.2f}", r['text'])
        self.assertIn('821', r['text'])
    def test_previous_calendar_week(self):
        p = self.plan('revenue by category previous week')
        self.assertEqual((p['start'],p['end']), ('2026-11-30','2026-12-06'))
        r = calculate(self.data,p)
        self.assertEqual(len(r['rows']),5)
        expected = self.data[self.data.date.between('2026-11-30','2026-12-06')].revenue.sum()
        self.assertAlmostEqual(sum(x['Revenue (€)'] for x in r['rows']), expected, places=2)
    def test_region_breakdown(self):
        r = answer('revenue by region last 7 days',self.data,self.y)
        self.assertEqual(len(r['rows']),4)
        for row in r['rows']:
            expected=self.data[(self.data.region==row['Region']) & (self.data.date >= '2026-12-02')].revenue.sum()
            self.assertAlmostEqual(row['Revenue (€)'],expected,places=2)
    def test_combined(self):
        p=self.plan('Electronics revenue in North yesterday')
        self.assertEqual(p['regions'],['North']); self.assertEqual(p['categories'],['Electronics'])
        r=calculate(self.data,p)
        selected=self.data[(self.data.region=='North') & (self.data.category=='Electronics') & (self.data.date=='2026-12-08')]
        self.assertIn(f'€{selected.revenue.sum():,.2f}',r['text'])
    def test_daily(self):
        r=answer('daily revenue last 14 days',self.data,self.y)
        self.assertEqual(len(r['rows']),14)
    def test_explicit_interval(self):
        p=self.plan('revenue from 2026-12-01 to 2026-12-05')
        self.assertEqual((p['start'],p['end']),('2026-12-01','2026-12-05'))
    def test_no_partial_data(self):
        with self.assertRaises(QueryError):
            calculate(self.data,self.plan('revenue from 2026-01-01 to 2026-12-08'))
    def test_unsupported(self):
        self.assertIn('straightforward',answer('compare sales',self.data,self.y)['text'])
    def test_mock_ai(self):
        p=self.plan('revenue by region last 7 days')
        with patch('assistant.ai_plan',return_value=p):
            r=answer('any question',self.data,self.y,api_key='fake-test')
        self.assertEqual(len(r['rows']),4)
        self.assertTrue(r['mode'].startswith('OpenAI'))
    def test_api_error(self):
        with patch('assistant.ai_plan',side_effect=RuntimeError('sensitive error')):
            r=answer('revenue',self.data,self.y,api_key='fake-test')
        self.assertEqual(r['mode'],'OpenAI request failed')
        self.assertNotIn('sensitive',r['text'])
    def test_invalid_filter(self):
        p=self.plan('revenue'); p['regions']=['Unknown']
        with self.assertRaises(QueryError): calculate(self.data,p)

if __name__ == '__main__': unittest.main()
