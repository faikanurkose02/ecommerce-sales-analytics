import unittest
from analyze import generate,clean,analyze
class Tests(unittest.TestCase):
    def test_quality(self):
        rows,rej=clean(generate())
        self.assertEqual(len(rows),3600);self.assertEqual(len(rej),37)
        self.assertEqual(len({r['order_id'] for r in rows}),3600)
    def test_revenue_recognition(self):
        rows,_=clean(generate())
        for r in rows:
            self.assertAlmostEqual(r['net_sales'],r['unit_price']*r['quantity'] if r['status']=='completed' else 0)
            if r['status']!='completed':self.assertEqual(r['gross_profit'],0)
    def test_sql_totals(self):
        rows,_=clean(generate());months,channels,customers=analyze(rows)
        expected=sum(r['net_sales'] for r in rows)
        for a,key in [(months,'net_sales'),(channels,'net_sales'),(customers,'monetary')]:
            self.assertAlmostEqual(sum(r[key] for r in a),expected,places=2)
if __name__=='__main__':unittest.main()
