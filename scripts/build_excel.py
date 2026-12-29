"""Builds excel/Beauty_Sales_Analysis.xlsx from beauty_sales.db. Analysis tabs are live formulas over the Data tab."""
import sqlite3, pandas as pd, xlsxwriter
from xlsxwriter.utility import xl_rowcol_to_cell as rc
con=sqlite3.connect("beauty_sales.db"); q=lambda s:pd.read_sql(s,con)
D=q("""select f.order_date,f.fiscal_year,f.month_start,f.channel_name,f.region,r.rep_name,f.sku,p.sub_category,
 coalesce(f.promo_id,'None') promo_id,f.order_status,f.quantity,f.gross_sales,f.discount_amount,f.returns_amount,f.net_revenue,
 f.product_cost,f.return_writeoff,f.channel_fee,f.shipping_cost,f.contribution_margin
 from fact_sales f join products p using(sku) join sales_reps r on r.rep_id=f.rep_id order by f.order_date,f.order_line_id""")
T=q("select r.rep_name,r.region,r.team,t.month_start,t.target_net_revenue from targets t join sales_reps r using(rep_id)")
P=q("select * from products"); R=q("select rep_name,region,team from sales_reps"); PR=q("select * from promotions")
CH=["Own Website","Marketplace A","Marketplace B","Retail Stores"]; RG=["North","South","East","West"]
COL=dict(zip(CH,["#257de0","#f47230","#00b894","#f2a600"])); BLUE="#257de0"; RED="#dc3c3d"; GREY="#8c8c8c"
wb=xlsxwriter.Workbook("excel/Beauty_Sales_Analysis.xlsx"); wb.set_calc_mode("auto")
wb.formats[0].set_font_name("Arial"); wb.formats[0].set_font_size(10)
F=lambda **k: wb.add_format({"font_name":"Arial","font_size":10,"valign":"vcenter",**k})
title=F(bold=1,font_size=16); sub=F(font_color="#666666"); h2=F(bold=1,font_size=12)
hd=F(bold=1,bg_color="#0e3d7e",font_color="white",text_wrap=1,align="center"); hl=F(bold=1,bg_color="#0e3d7e",font_color="white",text_wrap=1)
tx=F(); inr=F(num_format='#,##0;(#,##0);-'); pc=F(num_format='0.0%;-0.0%;0.0%'); pts=F(num_format='+0.0" pts";-0.0" pts";0.0" pts"')
tb=F(bold=1,top=1); ti=F(bold=1,top=1,num_format='#,##0;(#,##0);-'); tp=F(bold=1,top=1,num_format='0.0%;-0.0%;0.0%')
inp=F(bg_color="#ffff00",font_color="#0000ff",border=1,border_color="#bbbbbb"); inpp=F(bg_color="#ffff00",font_color="#0000ff",border=1,border_color="#bbbbbb",num_format="0%")
wrap=F(text_wrap=1,valign="top"); bad=wb.add_format({"font_color":"#a61b1c","bg_color":"#fde4e4"}); good=wb.add_format({"font_color":"#006c10","bg_color":"#e3f6e5"})
names=["Summary","Margin Waterfall","Channel & Region","SKU Watchlist","Target vs Actual","Promotions","Notes","Data","Targets"]
S={n:wb.add_worksheet(n) for n in names}
for n in names: S[n].hide_gridlines(2)
for n in names[:7]: S[n].set_landscape(); S[n].fit_to_pages(1,0)
def head(n,t,s): S[n].write(0,0,t,title); S[n].set_row(0,26); S[n].write(1,0,s,sub)
def style(c,t,w=620,h=300,leg=False,fmt=None):
    c.set_title({"name":t,"overlay":False,"name_font":{"name":"Arial","size":12,"color":"#191919"}}); c.set_size({"width":w,"height":h})
    c.set_legend({"position":"bottom","font":{"name":"Arial","color":"#666666"}} if leg else {"none":True})
    ax={"num_font":{"name":"Arial","color":"#666666"},"line":{"color":"#cccccc"}}
    c.set_x_axis(dict(ax)); c.set_y_axis({**ax,"major_gridlines":{"visible":True,"line":{"color":"#eeeeee"}},"line":{"none":True},**({"num_format":fmt} if fmt else {})}); c.set_chartarea({"border":{"none":True}})
# ---- data tabs
w=S["Data"]; N=len(D)+1
heads=["Order date","Fiscal year","Month","Channel","Region","Sales rep","SKU","Sub-category","Promo","Status","Quantity","Gross sales","Discount","Returns","Net revenue","Product cost","Return write-off","Channel fee","Shipping","Contribution margin"]
dt=F(num_format="dd-mmm-yyyy"); mf=F(num_format="mmm-yy")
for i,h in enumerate(heads): w.write(0,i,h,hl)
for i,c in enumerate(D.columns):
    if c in("order_date","month_start"): w.write_column(1,i,[x.to_pydatetime() for x in pd.to_datetime(D[c])],dt if c=="order_date" else mf)
    else: w.write_column(1,i,D[c].tolist(),F(num_format="#,##0.00") if i>10 else tx)
w.set_column(0,19,14); w.freeze_panes(1,0); w.autofilter(0,0,N-1,19)
w=S["Targets"]
for i,h in enumerate(["Sales rep","Region","Team","Month","Target net revenue"]): w.write(0,i,h,hl)
for i,r in enumerate(T.itertuples(index=False),1):
    w.write_row(i,0,r[:3],tx); w.write_datetime(i,3,pd.Timestamp(r[3]).to_pydatetime(),mf); w.write_number(i,4,r[4],inr)
w.set_column(0,4,18); w.freeze_panes(1,0)
rng={h:f"Data!${chr(65+i)}$2:${chr(65+i)}${N}" for i,h in enumerate(heads)}
def si(m,**k):  # SUMIFS builder
    m2={"fy":"Fiscal year","ch":"Channel","rg":"Region","rep":"Sales rep","sku":"SKU","promo":"Promo","st":"Status","mon":"Month"}
    return f"SUMIFS({rng[m]},"+",".join(f"{rng[m2[a]]},{v}" for a,v in k.items())+")"
# ---- waterfall
n="Margin Waterfall"; w=S[n]; head(n,"Where the money goes: gross sales to contribution margin","Pick a year, channel and region in the yellow cells. Amounts in ₹.")
for i,(l,v,o) in enumerate([("Fiscal year","FY26",["FY25","FY26"]),("Channel","All",["All"]+CH),("Region","All",["All"]+RG)]):
    w.write(3+i,0,l,tx); w.write(3+i,1,v,inp); w.data_validation(3+i,1,3+i,1,{"validate":"list","source":o})
for i,h in enumerate(["Step","Amount (₹)","% of gross sales","Chart: base","Chart: total","Chart: reduction"]): w.write(7,i,h,hd if i else hl)
steps=[("Gross sales","Gross sales"),("Discounts","Discount"),("Returns","Returns"),("Net revenue",None),("Product cost","Product cost"),("Return write-off","Return write-off"),("Channel fees","Channel fee"),("Shipping","Shipping"),("Contribution margin",None)]
for i,(l,m) in enumerate(steps):
    r=8+i; x=r+1; tot=i in(0,3,8); f1,f2,f3=(tb,ti,tp) if tot else (tx,inr,pc); w.write(r,0,l,f1)
    if m: fm=("" if i==0 else "-")+si(m,fy="$B$4",ch='IF($B$5="All","*",$B$5)',rg='IF($B$6="All","*",$B$6)')
    else: fm="SUM(B9:B11)" if i==3 else "SUM(B12:B16)"
    w.write_formula(r,1,"="+fm,f2); w.write_formula(r,2,f"=IF($B$9=0,0,B{x}/$B$9)",f3)
    w.write_formula(r,3,"=0" if tot else (f"=E{x-1}+D{x-1}+B{x}" if i in(1,4) else f"=D{x-1}+B{x}"),inr)
    w.write_formula(r,4,f"=B{x}" if tot else "=0",inr); w.write_formula(r,5,"=0" if tot else f"=-B{x}",inr)
w.write(18,0,"Contribution margin % of net revenue",tb); w.write_formula(18,1,"=IF(B12=0,0,B17/B12)",tp)
c=wb.add_chart({"type":"column","subtype":"stacked"})
for col,color in((3,None),(4,BLUE),(5,RED)):
    c.add_series({"name":[n,7,col],"categories":[n,8,0,16,0],"values":[n,8,col,16,col],"gap":40,"fill":{"color":color} if color else {"none":True}})
style(c,"Blue = totals, red = money lost along the way",820,380,fmt='#,##0'); w.insert_chart("H4",c); w.set_column(0,0,36); w.set_column(1,5,15)
# ---- channel & region
n="Channel & Region"; w=S[n]; head(n,"Channel and region performance","Net revenue and contribution margin (CM), FY25 vs FY26. Amounts in ₹.")
H=["FY25 net revenue","FY26 net revenue","Growth","FY25 CM","FY26 CM","FY25 CM %","FY26 CM %","CM % change","FY26 revenue share"]
def block(r0,label,items,k):
    w.write(r0,0,label,hl); [w.write(r0,1+i,h,hd) for i,h in enumerate(H)]; a=r0+2; z=r0+1+len(items)
    for i,it in enumerate(items+["Total"]):
        r=r0+1+i; x=r+1; t=it=="Total"; A,B,C=(tb,ti,tp) if t else (tx,inr,pc); w.write(r,0,it,A)
        for j,(m,fy) in {1:("Net revenue","FY25"),2:("Net revenue","FY26"),4:("Contribution margin","FY25"),5:("Contribution margin","FY26")}.items():
            L=chr(65+j); w.write_formula(r,j,f"=SUM({L}{a}:{L}{z})" if t else "="+si(m,fy=f'"{fy}"',**{k:f"$A{x}"}),B)
        w.write_formula(r,3,f"=IF(B{x}=0,0,C{x}/B{x}-1)",C); w.write_formula(r,6,f"=IF(B{x}=0,0,E{x}/B{x})",C); w.write_formula(r,7,f"=IF(C{x}=0,0,F{x}/C{x})",C)
        w.write_formula(r,8,f"=(H{x}-G{x})*100",F(bold=1,top=1,num_format='+0.0" pts";-0.0" pts"') if t else pts); w.write_formula(r,9,f"=C{x}/C${z+1}",C)
block(3,"Channel",CH,"ch"); block(10,"Region",RG,"rg")
w.write(17,0,"FY26 CM % by region and channel",h2); w.write(18,0,"Region",hl); [w.write(18,1+i,x,hd) for i,x in enumerate(CH)]
for i,r in enumerate(RG):
    w.write(19+i,0,r,tx)
    for j,_ in enumerate(CH):
        a=dict(fy='"FY26"',rg=f"$A{20+i}",ch=f"{chr(66+j)}$19"); w.write_formula(19+i,1+j,f"=IFERROR({si('Contribution margin',**a)}/{si('Net revenue',**a)},0)",pc)
w.conditional_format(19,1,22,4,{"type":"2_color_scale","min_color":"#ffffff","max_color":"#84b9f3"})
for k,(t,a,b,cols,fmt,pos) in enumerate([("CM % by channel",4,7,(6,7),"0%","A26"),("Net revenue by region (₹)",11,14,(1,2),"#,##0","G26")]):
    c=wb.add_chart({"type":"column"})
    for col,color,nm in zip(cols,("#b6d5f8",BLUE),("FY25","FY26")): c.add_series({"name":nm,"categories":[n,a,0,b,0],"values":[n,a,col,b,col],"fill":{"color":color},"gap":70,"overlap":-5})
    style(c,t,600,300,True,fmt); w.insert_chart(pos,c)
w.set_column(0,0,22); w.set_column(1,9,14); w.set_row(3,30); w.set_row(10,30)
# ---- SKU
n="SKU Watchlist"; w=S[n]; head(n,"SKU watchlist, FY26","Change the yellow thresholds to re-flag products. Sorted by FY26 net revenue when built.")
for i,(l,v) in enumerate([("Low margin: CM % below",.38),("High returns: return rate above",.10),("Margin drop: CM % fell by more than (points)",6)]): w.write(3+i,0,l,tx); w.write(3+i,2,v,inpp if v<1 else inp)
for i,h in enumerate(["SKU","Product","Sub-category","MRP","FY26 net revenue","Growth vs FY25","FY26 CM","FY26 CM %","CM % change","Return rate (units)","Flag"]): w.write(7,i,h,hd if i>2 else hl)
order=D[D.fiscal_year=="FY26"].groupby("sku").net_revenue.sum().sort_values(ascending=False).index
for i,s in enumerate(order):
    r=8+i; x=r+1; p=P.set_index("sku").loc[s]; w.write_row(r,0,[s,p.product_name,p.sub_category],tx); w.write(r,3,p.mrp,inr)
    g=lambda m,fy,**k:si(m,fy=f'"{fy}"',sku=f"$A{x}",**k)
    w.write_formula(r,4,"="+g("Net revenue","FY26"),inr); w.write_formula(r,5,f"=IFERROR(E{x}/{g('Net revenue','FY25')}-1,0)",pc); w.write_formula(r,6,"="+g("Contribution margin","FY26"),inr)
    w.write_formula(r,7,f"=IF(E{x}=0,0,G{x}/E{x})",pc); w.write_formula(r,8,f"=(H{x}-IFERROR({g('Contribution margin','FY25')}/{g('Net revenue','FY25')},0))*100",pts)
    ret,dl=g("Quantity","FY26",st='"Returned"'),g("Quantity","FY26",st='"Delivered"'); w.write_formula(r,9,f"=IFERROR({ret}/({ret}+{dl}),0)",pc)
    w.write_formula(r,10,f'=IF(J{x}>$C$5,"High returns",IF(H{x}<$C$4,"Low margin",IF(I{x}<-$C$6,"Margin drop","OK")))',F(indent=1))
e=7+len(order); w.conditional_format(8,10,e,10,{"type":"cell","criteria":"!=","value":'"OK"',"format":bad}); w.autofilter(7,0,e,10); w.freeze_panes(8,2)
w.set_column(0,0,11); w.set_column(1,1,26); w.set_column(2,2,14); w.set_column(3,9,13); w.set_column(10,10,14); w.set_row(7,30)
# ---- targets
n="Target vs Actual"; w=S[n]; head(n,"Sales rep performance, FY26","Net revenue against target. Discount % counts only sales with no promo code. Amounts in ₹.")
w.write(3,0,"On-target level",tx); w.write(3,1,.95,inpp); w.write(4,0,"Discount limit without a promo code",tx); w.write(4,1,.10,inpp)
for i,h in enumerate(["Sales rep","Region","Team","Target","Actual","Gap","Attainment","CM %","Non-promo discount %","Status"]): w.write(6,i,h,hd if i>2 else hl)
a0,z0=8,7+len(R)
for i,r0 in enumerate(R.sort_values(["team","region"]).itertuples(index=False)):
    r=7+i; x=r+1; w.write_row(r,0,list(r0),tx); k=dict(fy='"FY26"',rep=f"$A{x}")
    w.write_formula(r,3,f'=SUMIFS(Targets!$E$2:$E${len(T)+1},Targets!$A$2:$A${len(T)+1},$A{x},Targets!$D$2:$D${len(T)+1},">="&DATE(2025,4,1))',inr)
    w.write_formula(r,4,"="+si("Net revenue",**k),inr); w.write_formula(r,5,f"=E{x}-D{x}",inr); w.write_formula(r,6,f"=IF(D{x}=0,0,E{x}/D{x})",pc)
    w.write_formula(r,7,f"=IFERROR({si('Contribution margin',**k)}/E{x},0)",pc); w.write_formula(r,8,f"=IFERROR({si('Discount',promo=chr(34)+'None'+chr(34),**k)}/{si('Gross sales',promo=chr(34)+'None'+chr(34),**k)},0)",pc)
    w.write_formula(r,9,f'=IF(I{x}>$B$5,"Check discounts",IF(G{x}>=$B$4,"On target","Below target"))',tx)
r=7+len(R); x=r+1; w.write(r,0,"Total",tb); w.write(r,1,"",tb); w.write(r,2,"",tb)
for j,L in((3,"D"),(4,"E"),(5,"F")): w.write_formula(r,j,f"=SUM({L}{a0}:{L}{z0})",ti)
w.write_formula(r,6,f"=E{x}/D{x}",tp); w.conditional_format(7,9,r-1,9,{"type":"cell","criteria":"==","value":'"On target"',"format":good}); w.conditional_format(7,9,r-1,9,{"type":"cell","criteria":"==","value":'"Check discounts"',"format":bad})
c=wb.add_chart({"type":"bar"}); c.add_series({"name":"Attainment","categories":[n,7,0,r-1,0],"values":[n,7,6,r-1,6],"fill":{"color":BLUE},"gap":40,"data_labels":{"value":True,"num_format":"0%","font":{"name":"Arial","color":"#666666"}}})
style(c,"FY26 target attainment by rep",560,440); c.set_y_axis({"reverse":True,"num_font":{"name":"Arial","color":"#666666"},"line":{"color":"#cccccc"}}); c.set_x_axis({"visible":False,"min":0,"major_gridlines":{"visible":False}}); w.insert_chart("L4",c)
w.set_column(0,0,34); w.set_column(1,2,13); w.set_column(3,8,13); w.set_column(9,9,16); w.set_row(6,30)
# ---- promos
n="Promotions"; w=S[n]; head(n,"Promotion profitability","Only sales that used the promo code. Amounts in ₹.")
for i,h in enumerate(["Promo","Name","Start","End","Discount","Applies to","Net revenue","CM","CM %"]): w.write(3,i,h,hd if i>1 else hl)
for i,p in enumerate(PR.itertuples(index=False)):
    r=4+i; x=r+1; w.write(r,0,p.promo_id,tx); w.write(r,1,p.promo_name,tx); [w.write_datetime(r,2+j,pd.Timestamp(v).to_pydatetime(),dt) for j,v in enumerate((p.start_date,p.end_date))]
    w.write(r,4,p.discount_pct,pc); w.write(r,5,p.applies_to,tx); w.write_formula(r,6,"="+si("Net revenue",promo=f"$A{x}"),inr); w.write_formula(r,7,"="+si("Contribution margin",promo=f"$A{x}"),inr); w.write_formula(r,8,f"=IF(G{x}=0,0,H{x}/G{x})",pc)
c=wb.add_chart({"type":"bar"}); c.add_series({"name":"CM %","categories":[n,4,1,15,1],"values":[n,4,8,15,8],"fill":{"color":BLUE},"gap":40,"data_labels":{"value":True,"num_format":"0%","font":{"name":"Arial","color":"#666666"}}})
style(c,"Contribution margin % by promotion",640,380); c.set_y_axis({"reverse":True,"num_font":{"name":"Arial","color":"#666666"},"line":{"color":"#cccccc"}}); c.set_x_axis({"visible":False,"min":0,"major_gridlines":{"visible":False}}); w.insert_chart("A19",c)
w.set_column(0,0,9); w.set_column(1,1,26); w.set_column(2,8,14)
# ---- summary
n="Summary"; w=S[n]; head(n,"Beauty retail sales: FY26 summary","SYNTHETIC DATA for a portfolio project. FY26 = Apr 2025 to Mar 2026. Amounts in ₹.")
for i,h in enumerate(["Measure","FY25","FY26","Change"]): w.write(3,i,h,hd if i else hl)
for i,(l,m) in enumerate([("Gross sales","Gross sales"),("Net revenue","Net revenue"),("Contribution margin","Contribution margin")]):
    r=4+i; w.write(r,0,l,tx); [w.write_formula(r,1+j,"="+si(m,fy=f'"{y}"'),inr) for j,y in enumerate(("FY25","FY26"))]; w.write_formula(r,3,f"=C{r+1}/B{r+1}-1",pc)
for i,(l,a,b) in enumerate([("Contribution margin %","{0}7","{0}6"),("Discount % of gross sales",None,"{0}5")]):
    r=7+i; w.write(r,0,l,tx)
    for j,y in enumerate(("FY25","FY26")): L="BC"[j]; num=a.format(L) if a else si("Discount",fy=f'"{y}"'); w.write_formula(r,1+j,f"={num}/{b.format(L)}",pc)
    w.write_formula(r,3,f"=(C{r+1}-B{r+1})*100",pts)
w.write(10,0,"What the data says",h2); cr="'Channel & Region'!"; m=lambda c:f'TEXT({c},"0.0%")'; mb=lambda c:f'TEXT({c},"0%")'
F_=[f'="Revenue grew "&{m("D6")}&" but margin grew only "&{m("D7")}&": contribution margin fell from "&{m("B8")}&" to "&{m("C8")}&" of net revenue."',
 f'="Marketplace B grew "&{mb(cr+"D7")}&" but earns only "&{m(cr+"H7")}&" margin, against "&{m(cr+"H5")}&" on the own website."',
 f'="East shrank "&TEXT(-{cr}D14,"0.0%")&" while every other region grew. It also pays the most to ship."',
 f'="The two 40% Marketplace B deals earned almost nothing: "&{m("Promotions!I12")}&" and "&{m("Promotions!I15")}&" margin."',
 '="Serum and sunscreen margins dropped after supplier costs rose in July 2025 with no price change (see SKU Watchlist)."',
 f'="Sanjay Reddy leads on target attainment, but gives "&TEXT(INDEX(\'Target vs Actual\'!I8:I23,MATCH("Sanjay Reddy",\'Target vs Actual\'!A8:A23,0)),"0.0%")&" discounts without a promo code. Other retail reps give about 1%."']
for i,f in enumerate(F_): w.merge_range(11+i,0,11+i,9,"",wrap); w.write_formula(11+i,0,f,wrap); w.set_row(11+i,18)
w.write(18,0,"Recommended actions",h2)
for i,t in enumerate(["1. Stop 40% deals on Marketplace B and cap discounts there at 20%.","2. Renegotiate serum and sunscreen supply costs, or test a small price increase on the best sellers.","3. Require approval for any discount above 10% that has no promo code.","4. Add a shade guide to foundation listings on marketplaces, where about 1 in 4 units comes back.","5. Try a minimum order value or a local courier in East before spending more on growth there."]): w.write(19+i,0,t,tx)
w.write(25,0,"Monthly trend",h2); [w.write(26,i,h,hd if i else hl) for i,h in enumerate(["Month","Net revenue","CM","CM %"])]
for i,d in enumerate(pd.date_range("2024-04-01",periods=24,freq="MS")):
    r=27+i; x=r+1; w.write_datetime(r,0,d.to_pydatetime(),F(num_format="mmm-yy",align="left")); w.write_formula(r,1,"="+si("Net revenue",mon=f"$A{x}"),inr); w.write_formula(r,2,"="+si("Contribution margin",mon=f"$A{x}"),inr); w.write_formula(r,3,f"=IF(B{x}=0,0,C{x}/B{x})",pc)
for k,(t,col,fmt,typ,pos) in enumerate([("Net revenue by month (₹)",1,"#,##0","column","F27"),("Contribution margin % by month",3,"0%","line","F42")]):
    c=wb.add_chart({"type":typ}); s={"name":t,"categories":[n,27,0,50,0],"values":[n,27,col,50,col]}
    s.update({"fill":{"color":BLUE},"gap":50} if typ=="column" else {"line":{"color":BLUE,"width":2}}); c.add_series(s); style(c,t,680,285,fmt=fmt)
    c.set_x_axis({"text_axis":True,"num_format":"mmm-yy","interval_unit":3,"num_font":{"name":"Arial","color":"#666666"},"line":{"color":"#cccccc"}})
    if typ=="line": c.set_y_axis({"min":.3,"max":.55,"num_format":"0%","num_font":{"name":"Arial","color":"#666666"},"major_gridlines":{"visible":True,"line":{"color":"#eeeeee"}},"line":{"none":True}}); c.set_title({"name":t+" (axis starts at 30%)","name_font":{"name":"Arial","size":12}})
    w.insert_chart(pos,c)
w.set_column(0,0,28); w.set_column(1,3,14)
# ---- notes
n="Notes"; w=S[n]; head(n,"Definitions and assumptions","Read this before using the numbers.")
for i,(a,b) in enumerate([("Synthetic data","Every order, customer, rep and store is computer-generated. No real company's data is used."),("Net revenue","Gross sales minus discounts minus returned sales. Cancelled orders are excluded."),("Contribution margin (CM)","Net revenue minus product cost, return write-off, channel fees and shipping. Marketing, salaries and overheads are not included."),
 ("Return write-off","Assumption: 40% of returned stock cannot be resold, so 40% of its cost is lost."),("Channel fee rates","Assumptions, % of net revenue: Own Website 3% (payment gateway), Marketplace A 18%, Marketplace B 26%, Retail Stores 12% (store running costs)."),("Tax","GST is ignored for simplicity."),
 ("Yellow cells","You can change these. Everything else on the analysis tabs is a formula."),("Data tab","Values come from the cleaned SQL table fact_sales, one row per order line."),("Fiscal year","FY25 = Apr 2024 to Mar 2025. FY26 = Apr 2025 to Mar 2026.")]): w.write(3+i,0,a,F(bold=1,valign="top")); w.write(3+i,1,b,wrap); w.set_row(3+i,30)
w.set_column(0,0,26); w.set_column(1,1,100)
S["Summary"].activate(); wb.close()
