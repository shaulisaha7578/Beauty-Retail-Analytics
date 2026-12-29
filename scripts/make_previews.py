"""Draws layout previews of the three Power BI pages from the same data."""
import sqlite3,pandas as pd,matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
con=sqlite3.connect("beauty_sales.db"); q=lambda s:pd.read_sql(s,con)
plt.rcParams.update({"font.family":["Arial","Liberation Sans","DejaVu Sans"],"font.size":10,"axes.spines.top":False,"axes.spines.right":False,"axes.spines.left":False,"axes.edgecolor":"#ccc","axes.titlelocation":"left","axes.titlesize":12,"axes.titleweight":"bold","xtick.color":"#666","ytick.color":"#444","ytick.left":False})
B,G,R="#257de0","#b6d5f8","#dc3c3d"
d=q("select f.*,p.sub_category,p.product_name,r.rep_name from fact_sales f join products p using(sku) join sales_reps r on r.rep_id=f.rep_id"); c=d[d.fiscal_year=="FY26"]
cm=lambda k,x=c:(lambda g:100*g.contribution_margin/g.net_revenue)(x.groupby(k)[["contribution_margin","net_revenue"]].sum())
def page(t):
    f=plt.figure(figsize=(16,9),facecolor="white"); f.text(.03,.945,t,size=20,weight="bold"); f.text(.97,.95,"FY26  |  Synthetic data  |  Layout preview, not Power BI",ha="right",color="#666"); return f
def hbar(a,s,t,fmt="{:.1f}%",colors=B):
    a.barh(s.index,s.values,color=colors,height=.6); a.invert_yaxis(); a.set_xticks([]); a.spines["bottom"].set_visible(False); a.set_title(t)
    for i,v in enumerate(s.values): a.text(v+s.max()*.01,i,fmt.format(v),va="center",color="#444")
def tab(a,cells,cols,widths,flag):
    a.axis("off"); t=a.table(cellText=cells,colLabels=cols,colWidths=widths,loc="upper left",cellLoc="right"); t.auto_set_font_size(False); t.set_fontsize(9.5); t.scale(1,1.55)
    for (r,k),x in t.get_celld().items():
        x.set_edgecolor("#e5e5e5"); x.visible_edges="B"
        if k==0:x.set_text_props(ha="left")
        if r==0:x.set_text_props(weight="bold")
        elif flag(r-1,k): x.set_facecolor("#fde4e4"); x.set_text_props(color="#a61b1c",weight="bold")
# page 1
f=page("Overview"); n,l=c.net_revenue.sum(),d[d.fiscal_year=="FY25"]; tg=q("select sum(target_net_revenue) t from targets where month_start>='2025-04-01'").t[0]
m1,m0=100*c.contribution_margin.sum()/n,100*l.contribution_margin.sum()/l.net_revenue.sum()
for i,(a,b) in enumerate([("Net revenue",f"₹{n/1e5:.1f} lakh"),("Growth vs FY25",f"{100*n/l.net_revenue.sum()-100:+.1f}%"),("Contribution margin %",f"{m1:.1f}%"),("Margin % change",f"{m1-m0:+.1f} pts"),("Target attainment",f"{100*n/tg:.1f}%")]):
    f.text(.03+i*.19,.88,a,color="#666",size=11); f.text(.03+i*.19,.825,b,size=22,weight="bold",family=["DejaVu Sans"])
a=f.add_axes([.05,.46,.91,.29]); m=c.groupby("month_start").net_revenue.sum()/1e5; a.bar(pd.to_datetime(m.index).strftime("%b %y"),m.values,color=B,width=.6); a.set_title("Net revenue by month (₹ lakh)"); a.grid(axis="y",color="#eee"); a.set_axisbelow(True)
hbar(f.add_axes([.11,.07,.34,.29]),cm("channel_name").sort_values(ascending=False),"Contribution margin % by channel")
a=f.add_axes([.56,.07,.40,.29]); g=d.pivot_table(index="region",columns="fiscal_year",values="net_revenue",aggfunc="sum")/1e5
for k,(y,col) in enumerate((("FY25",G),("FY26",B))):
    b=a.bar([i+k*.36 for i in range(4)],g[y],.34,color=col,label=y); a.bar_label(b,fmt="%.0f",color="#444")
a.set_xticks([i+.18 for i in range(4)],g.index); a.set_yticks([]); a.set_title("Net revenue by region (₹ lakh)"); a.legend(frameon=False,ncol=2,loc="upper right"); a.set_ylim(0,g.max().max()*1.25)
f.savefig("powerbi/preview_page1_overview.png",dpi=90); plt.close()
# page 2
f=page("Margin leakage"); a=f.add_axes([.04,.50,.92,.37]); st=[("Gross sales",c.gross_sales.sum())]+[(k,-c[v].sum()) for k,v in (("Discounts","discount_amount"),("Returns","returns_amount"),("Product cost","product_cost"),("Return write-off","return_writeoff"),("Channel fees","channel_fee"),("Shipping","shipping_cost"))]
run=0
for i,(k,v) in enumerate(st+[("Contribution margin",c.contribution_margin.sum())]):
    tot=i in(0,7); b=0 if tot else run+v; a.bar(k,abs(v)/1e5,bottom=b/1e5,color=B if tot else R,width=.6); a.text(i,(b+abs(v))/1e5+3,f"{v/1e5:.1f}",ha="center",color="#444"); run=v if i==0 else run+v
a.set_yticks([]); a.set_title("From gross sales to contribution margin (₹ lakh). Blue = totals, red = money lost",pad=14)
pn=q("select promo_id,promo_name from promotions").set_index("promo_id").promo_name; s=cm("promo_id"); s.index=pn[s.index].values; s=s.sort_values(); hbar(f.add_axes([.15,.06,.28,.34]),s,"Contribution margin % by promotion",colors=[R if v<10 else B for v in s])
a=f.add_axes([.58,.06,.38,.31]); ch=["Own Website","Retail Stores","Marketplace A","Marketplace B"]; h=cm(["sub_category","channel_name"]).unstack()[ch]
from matplotlib.colors import LinearSegmentedColormap as L
a.imshow(h.values,aspect="auto",cmap=L.from_list("b",["#ffffff","#84b9f3"])); a.set_xticks(range(4),ch); a.xaxis.tick_top(); a.tick_params(length=0); a.set_yticks(range(len(h)),h.index); a.spines[:].set_visible(False); a.set_title("Contribution margin % by sub-category and channel",pad=24)
for i in range(len(h)):
    for j in range(4): a.text(j,i,f"{h.values[i,j]:.0f}%",ha="center",va="center")
f.savefig("powerbi/preview_page2_margin_leakage.png",dpi=90); plt.close()
# page 3
f=page("Needs attention"); ly=cm("product_name",l); g=c.groupby("product_name").net_revenue.sum(); sh=c[c.order_status!="Cancelled"]; rr=100*sh[sh.order_status=="Returned"].groupby("product_name").quantity.sum()/sh.groupby("product_name").quantity.sum()
t=pd.DataFrame({"rev":g/1e5,"cm":cm("product_name"),"ch":cm("product_name")-ly,"rr":rr}); t=t[(t.rr>10)|(t.ch<-6)].sort_values("rev",ascending=False)
f.text(.03,.88,"Products to review",size=13,weight="bold"); tab(f.add_axes([.03,.1,.45,.76]),[[k,f"{r.rev:.1f}",f"{r.cm:.1f}%",f"{r.ch:+.1f}",f"{r.rr:.1f}%"] for k,r in t.iterrows()],["Product","Revenue (₹ lakh)","Margin %","Change (pts)","Return rate"],[.32,.2,.15,.17,.16],lambda r,k:(k==4 and t.rr.iloc[r]>10) or (k==3 and t.ch.iloc[r]<-6))
rp=c.groupby("rep_name").net_revenue.sum(); tt=q("select rep_name,sum(target_net_revenue) t from targets join sales_reps using(rep_id) where month_start>='2025-04-01' group by 1").set_index("rep_name").t
np_=c[c.promo_id.isna()].groupby("rep_name")[["discount_amount","gross_sales"]].sum(); x=pd.DataFrame({"t":tt/1e5,"a":rp/1e5,"p":100*rp/tt,"d":100*np_.discount_amount/np_.gross_sales}).sort_values("p",ascending=False)
f.text(.52,.88,"Sales reps",size=13,weight="bold"); tab(f.add_axes([.52,.1,.45,.76]),[[k,f"{r.t:.1f}",f"{r.a:.1f}",f"{r.p:.0f}%",f"{r.d:.1f}%"] for k,r in x.iterrows()],["Rep","Target (₹ lakh)","Actual (₹ lakh)","Attainment","Non-promo disc."],[.25,.19,.19,.17,.2],lambda r,k:k==4 and x.d.iloc[r]>10)
f.savefig("powerbi/preview_page3_needs_attention.png",dpi=90)
