"""Synthetic regression cases, not original course worksheets."""
import importlib.util
import unittest
from fractions import Fraction as F
from pathlib import Path

PATH = Path(__file__).resolve().parents[1] / 'skills/marketing-unit-economics/scripts/marketing_math.py'
SPEC = importlib.util.spec_from_file_location('marketing_math', PATH)
math = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(math)


class MarketingMathTests(unittest.TestCase):
    def base(self, **changes):
        data = dict(mode='unit', budget='10000', cpc='20', cr=['0.2', '0.1'],
                    aov='3000', margin='0.4')
        return math.calculate(data | changes)

    def test_base_reconciles(self):
        result = self.base()
        self.assertEqual(result['clicks'], 500)
        self.assertEqual(result['served_sales'], 10)
        self.assertEqual(result['revenue'], 30000)
        self.assertEqual(result['contribution_before_ads'], 12000)
        self.assertEqual(result['contribution_after_ads'], 2000)

    def test_capacity_caps_sales_not_spend(self):
        result = self.base(capacity='8')
        self.assertEqual(result['unserved_sales'], 2)
        self.assertEqual(result['revenue'], 24000)
        self.assertEqual(result['contribution_after_ads'], -400)
        self.assertEqual(result['cpa_served'], 1250)

    def test_zero_capacity_cpa_undefined(self):
        result = self.base(capacity='0')
        self.assertIsNone(result['cpa_served'])
        self.assertEqual(result['contribution_after_ads'], -10000)

    def test_zero_budget_roas_undefined(self):
        result = self.base(budget='0')
        self.assertIsNone(result['roas'])
        self.assertEqual(result['served_sales'], 0)

    def test_zero_conversion(self):
        self.assertIsNone(self.base(cr=['0'])['cpa_served'])

    def test_compound_conversion_not_addition(self):
        a = self.base(cr=['0.2', '0.2', '0.2'])
        b = self.base(cr=['0.3', '0.3', '0.3'])
        self.assertEqual(b['served_sales'] / a['served_sales'], F(27, 8))

    def test_rounding_changes_input(self):
        exact = self.base(cpc='7/6')
        rounded = self.base(cpc='1.17')
        self.assertNotEqual(exact['served_sales'], rounded['served_sales'])
        self.assertEqual(exact['clicks'] * F(7, 6), 10000)

    def test_threshold_reconciles(self):
        r = self.base(cpc='24')
        self.assertEqual(r['contribution_after_ads'], 0)
        self.assertEqual(r['break_even_cpc_uncapped'], 24)

    def test_vat_roundtrip(self):
        r = math.calculate(dict(mode='vat', gross='1220', rate='0.22'))
        self.assertEqual(r['net'], 1000)
        self.assertEqual(r['net'] + r['tax'], r['gross'])
        self.assertNotEqual(r['net'], F(1220) * F('0.78'))

    def test_vat_zero_rate(self):
        r = math.calculate(dict(mode='vat', gross='500', rate='0'))
        self.assertEqual(r['net'], 500)
        self.assertEqual(r['tax'], 0)

    def test_media_units(self):
        r = math.calculate(dict(mode='media', budget='12000', cpm='300',
                                ctr='0.02', cr='0.05', frequency='4'))
        self.assertEqual(r['impressions'], 40000)
        self.assertEqual(r['modeled_reach'], 10000)
        self.assertEqual(r['clicks'], 800)
        self.assertEqual(r['conversions'], 40)
        self.assertEqual(r['cpa'], 300)

    def test_media_no_results_undefined_cpa(self):
        r = math.calculate(dict(mode='media', budget='10', cpm='10', ctr='0', cr='0'))
        self.assertIsNone(r['cpa'])

    def test_reject_invalid_values(self):
        for change in [dict(cpc='0'), dict(cr=['1.1']), dict(cr=[]), dict(cr='0.1'),
                       dict(budget='-1'), dict(margin='NaN'), dict(capacity='-1'),
                       dict(cpc=True), dict(aov='Infinity'), dict(margin='40')]:
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.base(**change)

    def test_reject_unknown_field(self):
        with self.assertRaises(ValueError):
            self.base(capcity='8')

    def test_reject_invalid_schema(self):
        for data in [[], {'mode': []}, {'mode': 'unknown'}, {'mode': 'unit'}]:
            with self.subTest(data=data), self.assertRaises(ValueError):
                math.calculate(data)

    def test_exact_render(self):
        self.assertEqual(math.render(F(1, 3)), {'exact': '1/3', 'display': '0.33'})
        self.assertIsNone(math.render(None))

    def test_boolean_audience_algebra(self):
        viewers, buyers = {'a', 'b', 'c'}, {'b', 'd'}
        self.assertEqual(viewers | buyers, {'a', 'b', 'c', 'd'})
        self.assertEqual(viewers & buyers, {'b'})
        self.assertEqual(viewers - buyers, {'a', 'c'})


if __name__ == '__main__':
    unittest.main()
