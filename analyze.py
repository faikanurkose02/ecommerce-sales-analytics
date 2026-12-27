"""Repeatable synthetic e-commerce case study, no external dependencies."""
from pathlib import Path
from datetime import date, timedelta
import csv, random, sqlite3, json, collections
ROOT=Path(__file__).resolve().parent
DATA=ROOT/'data'; OUT=ROOT/'outputs'
FIELDS=['order_id','order_date','customer_id','channel','category','quantity','unit_price','unit_cost','status']
CHANNELS=['Web','Mobile','Marketplace']
CATEGORIES=['Electronics','Home','Fashion','Sports']
STATUSES=['completed','cancelled','refunded']

def write_csv(path,rows,fields=None):
    rows=list(rows)
    if fields is None: fields=list(rows[0]) if rows else []
    with path.open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)

def generate(n=3600,seed=73):
    rng=random.Random(seed); rows=[]
    prices={'Electronics':(90,300),'Home':(20,110),'Fashion':(15,85),'Sports':(25,140)}
    for i in range(n):
        day=date(2026,1,1)+timedelta(days=rng.randrange(181))
        channel=rng.choices(CHANNELS,[42,40,18])[0]
        category=rng.choice(CATEGORIES)
        price=rng.randint(*prices[category]); cost=round(price*rng.uniform(.48,.79),2)
        refund=.115 if channel=='Marketplace' else .055
        status=rng.choices(STATUSES,[1-.055-refund,.055,refund])[0]
        rows.append(dict(order_id=f'O{i+1:05}',order_date=day.isoformat(),customer_id=f'C{rng.randrange(1,801):04}',
                         channel=channel,category=category,quantity=rng.randrange(1,5),
                         unit_price=price,unit_cost=cost,status=status))
    rows += [dict(r) for r in rows[:25]]
    for i in range(12):
        rows.append(dict(rows[i],order_id=f'INVALID{i}',quantity=-1))
    rng.shuffle(rows)
    return rows

def clean(rows):
    seen=set(); cleaned=[]; rejected=[]
    for row in rows:
        try:
            ident=row['order_id']; day=date.fromisoformat(row['order_date'])
            qty=int(row['quantity']); price=float(row['unit_price']);cost=float(row['unit_cost'])
            if not ident or not row['customer_id'] or not date(2026,1,1)<=day<=date(2026,6,30):
                raise ValueError('invalid identifier or date')
            if qty<=0 or not 0<=cost<=price or price<=0: raise ValueError('invalid values')
            if row['category'] not in CATEGORIES or row['channel'] not in CHANNELS or row['status'] not in STATUSES:
                raise ValueError('unknown dimension')
            if ident in seen: raise ValueError('duplicate order')
            seen.add(ident)
            sales=round(qty*price,2) if row['status']=='completed' else 0
            profit=round(qty*(price-cost),2) if row['status']=='completed' else 0
            cleaned.append(dict(row,quantity=qty,unit_price=price,unit_cost=cost,net_sales=sales,gross_profit=profit))
        except (ValueError,KeyError,TypeError) as e:
            rejected.append(dict(order_id=row.get('order_id',''),reason=str(e)))
    return cleaned,rejected

def analyze(cleaned):
    with sqlite3.connect(':memory:') as con:
        con.row_factory=sqlite3.Row
        con.execute('CREATE TABLE orders(order_id TEXT PRIMARY KEY,order_date TEXT,customer_id TEXT,channel TEXT,category TEXT,quantity INTEGER,unit_price REAL,unit_cost REAL,status TEXT,net_sales REAL,gross_profit REAL)')
        con.executemany('INSERT INTO orders VALUES (?,?,?,?,?,?,?,?,?,?,?)',[tuple(r[x] for x in FIELDS+['net_sales','gross_profit']) for r in cleaned])
        queries=[q.strip() for q in (ROOT/'sql/analysis.sql').read_text().split(';') if q.strip()]
        return [[dict(r) for r in con.execute(q)] for q in queries]

def make_dashboard(rows):
    # Aggregate as month/channel/category to keep the dashboard compact.
    grouped=collections.defaultdict(lambda:[0,0,0,0,0])
    for r in rows:
        key=(r['order_date'][:7],r['channel'],r['category'])
        agg=grouped[key]
        agg[0]+=1;agg[1]+=r['status']=='completed';agg[2]+=r['status']=='refunded';agg[3]+=r['net_sales'];agg[4]+=r['gross_profit']
    compact=[dict(month=m,channel=c,category=k,placed=v[0],completed=v[1],refunded=v[2],sales=round(v[3],2),profit=round(v[4],2)) for (m,c,k),v in sorted(grouped.items())]
    html=(ROOT/'docs/dashboard_template.html').read_text().replace('__DATA__',json.dumps(compact))
    (OUT/'dashboard.html').write_text(html)

def main():
    DATA.mkdir(exist_ok=True);OUT.mkdir(exist_ok=True)
    raw=generate();write_csv(DATA/'orders_raw.csv',raw,FIELDS)
    with (DATA/'orders_raw.csv').open() as f: rows,rejects=clean(csv.DictReader(f))
    write_csv(DATA/'orders_clean.csv',rows);write_csv(OUT/'rejected_rows.csv',rejects)
    monthly,channels,customers=analyze(rows)
    for name,out in [('monthly',monthly),('channels',channels),('customers',customers)]:write_csv(OUT/f'{name}.csv',out)
    count=len(rows);complete=sum(r['status']=='completed' for r in rows);gross=sum(r['net_sales'] for r in rows);profit=sum(r['gross_profit'] for r in rows)
    refund=sum(r['status']=='refunded' for r in rows)
    segments=collections.Counter(r['segment'] for r in customers)
    worst=max(channels,key=lambda r:r['refund_rate_pct'])
    best=max(channels,key=lambda r:r['net_sales'])
    peak=max(monthly,key=lambda r:r['net_sales'])
    report=f"""# Executive analysis | Jan–Jun 2026

All values are synthetic and denominated in fictional USD for demonstration.

## Quality and KPIs
- Raw rows: {len(raw):,}; accepted unique orders: {count:,}; rejected: {len(rejects):,} (duplicates and invalid quantities).
- Completed orders: {complete:,} ({complete/count:.1%}); refund rate: {refund/count:.1%} of placed orders.
- Net sales: ${gross:,.2f}; simplified gross profit: ${profit:,.2f}; gross margin: {profit/gross:.1%}.
- Average realized order value: ${gross/complete:,.2f}.
- Customer segments (completed orders only): {dict(segments)}.

## Findings and actions
1. **{best['channel']}** leads net sales (${best['net_sales']:,.2f}). Review channel conversion efficiency with real traffic and acquisition-cost data before increasing budget.
2. **{worst['channel']}** has the highest refund rate ({worst['refund_rate_pct']:.2f}%). In a real deployment, inspect return reasons and fulfillment quality by category. The simulated generator deliberately gives Marketplace a higher refund propensity; this is not a discovery about actual customers.
3. **{peak['month']}** has the highest total net sales. Validate day-normalized trends before claiming seasonality.
4. Test repeat-customer programs using the defined segments, but measure incrementality with an appropriately designed experiment.

## Limitations
Synthetic observations are not evidence of actual business performance. Refunds and cancellations contribute zero recognized sales and profit; shipping, return logistics, marketing spend, partial refunds and taxes are excluded. Gross profit is simplified item margin, not operating profit.
"""
    (OUT/'executive_summary.md').write_text(report)
    make_dashboard(rows)
    print(f'{count} clean orders; {len(rejects)} rejected; outputs regenerated')
if __name__=='__main__': main()
