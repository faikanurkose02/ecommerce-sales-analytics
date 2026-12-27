"""Independent pandas reconciliation and visual EDA on cleaned orders."""
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parent

def main():
    orders=pd.read_csv(ROOT/'data/orders_clean.csv',parse_dates=['order_date'])
    assert orders['order_id'].is_unique
    orders['month']=orders['order_date'].dt.to_period('M').astype(str)
    monthly=orders.groupby('month',as_index=False).agg(net_sales=('net_sales','sum'))
    sql=pd.read_csv(ROOT/'outputs/monthly.csv')[['month','net_sales']]
    pd.testing.assert_frame_equal(monthly,sql,check_dtype=False,atol=.01)
    channels=(orders.assign(refunded=orders.status.eq('refunded')).groupby('channel',as_index=False)
              .agg(placed=('order_id','size'),refund_rate=('refunded','mean'),net_sales=('net_sales','sum')))
    channels.to_csv(ROOT/'outputs/pandas_channel_review.csv',index=False)
    fig,axes=plt.subplots(1,2,figsize=(12,4.5),layout='constrained')
    fig.patch.set_facecolor('#f6f8fb')
    for ax in axes:
        ax.spines[['top','right']].set_visible(False)
        ax.grid(axis='y',alpha=.18)
        ax.set_axisbelow(True)
    axes[0].plot(monthly.month,monthly.net_sales/1000,marker='o',lw=2.5,color='#187d91')
    axes[0].set_title('Recognized sales by month',loc='left',weight='bold')
    axes[0].set_ylabel('Fictional USD (thousands)')
    axes[0].tick_params(axis='x',rotation=35)
    axes[1].bar(channels.channel,channels.refund_rate*100,color=['#c07a3b' if v == channels.refund_rate.max() else '#398697' for v in channels.refund_rate])
    axes[1].set_title('Refund rate by channel',loc='left',weight='bold')
    axes[1].set_ylabel('% of placed orders')
    fig.suptitle('Retail analytics | Synthetic order data',fontsize=15,weight='bold')
    fig.savefig(ROOT/'outputs/eda_summary.png',dpi=160)
    plt.close(fig)
    print('Pandas and SQL monthly revenue reconcile.')
if __name__=='__main__':main()
