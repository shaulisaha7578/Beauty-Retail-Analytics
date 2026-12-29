"""Generates the SYNTHETIC dataset for the Beauty Retail Sales Operations project.
Every brand, person, store and number is invented. Fixed seed = same data every run.
Run from the project root:  python scripts/generate_data.py"""
import numpy as np, pandas as pd
from pathlib import Path
rng = np.random.default_rng(42)
RAW = Path("data/raw"); RAW.mkdir(parents=True, exist_ok=True)
START, END = pd.Timestamp("2024-04-01"), pd.Timestamp("2026-03-31")   # FY25 and FY26
N_ORDERS, N_CUST = 34000, 12000
REGIONS = ["North", "South", "East", "West"]

# ---------- products ----------
cat = {  # sub_category: (category, [(name, mrp)], cost share of MRP)
 "Serum": ("Skincare", [("Vitamin C Serum",699),("Niacinamide Serum",599),("Hyaluronic Serum",649),("Retinol Night Serum",899),("Peptide Serum",1099)], .30),
 "Sunscreen": ("Skincare", [("Daily Sunscreen SPF50",499),("Matte Sunscreen SPF50",549),("Tinted Sunscreen SPF40",599),("Kids Sunscreen SPF30",449)], .34),
 "Moisturiser": ("Skincare", [("Gel Moisturiser",399),("Ceramide Cream",549),("Night Repair Cream",799),("Oil-Free Lotion",349)], .31),
 "Cleanser": ("Skincare", [("Foaming Face Wash",249),("Gentle Cleanser",299),("Clay Cleanser",329),("Micellar Water",279)], .36),
 "Mask": ("Skincare", [("Clay Mask",449),("Sheet Mask Pack",299),("Overnight Mask",599)], .33),
 "Foundation": ("Makeup", [("Skin Tint Foundation",899),("Matte Foundation",999),("Serum Foundation",1199)], .31),
 "Lipstick": ("Makeup", [("Matte Lipstick",499),("Creme Lipstick",549),("Liquid Lipstick",599),("Lip Tint",349),("Lip Gloss",399)], .26),
 "Eye": ("Makeup", [("Kajal",199),("Liquid Eyeliner",299),("Volume Mascara",499),("Nude Eye Palette",1299)], .29),
 "Face": ("Makeup", [("Compact Powder",349),("Cream Blush",449),("Liquid Highlighter",549),("Makeup Primer",599),("Setting Spray",649)], .31),
 "Tools": ("Accessories", [("Blending Sponge",249),("Brush Set",1199),("Lash Curler",299)], .40)}
rows, i = [], 1
for sub,(c,items,share) in cat.items():
    for name,mrp in items:
        rows.append((f"BR-{i:03d}", name, c, sub, mrp, round(mrp*share*rng.uniform(.93,1.07),2))); i+=1
products = pd.DataFrame(rows, columns=["sku","product_name","category","sub_category","mrp","base_cost"])
pop = rng.lognormal(0,.55,len(products))
pop[products.sub_category.isin(["Serum","Sunscreen","Lipstick"]).values] *= 1.6
pop[(products.mrp<300).values] *= 1.4
pop /= pop.sum()
# supplier cost increase on serums and sunscreen from 1 Jul 2025
cost = []
for r in products.itertuples():
    if r.sub_category in ("Serum","Sunscreen"):
        cost += [(r.sku,"2024-04-01","2025-06-30",r.base_cost),(r.sku,"2025-07-01","2026-03-31",round(r.base_cost*1.22,2))]
    else: cost.append((r.sku,"2024-04-01","2026-03-31",r.base_cost))
costs = pd.DataFrame(cost, columns=["sku","effective_from","effective_to","unit_cost"])

# ---------- channels, stores, reps ----------
channels = pd.DataFrame([("CH1","Own Website","Online",.03),("CH2","Marketplace A","Online",.18),
  ("CH3","Marketplace B","Online",.26),("CH4","Retail Stores","Offline",.12)],
  columns=["channel_id","channel_name","channel_type","channel_fee_rate"])
cities = {"North":["Delhi","Gurugram","Lucknow","Jaipur"],"South":["Bengaluru","Chennai","Hyderabad","Kochi"],
          "East":["Kolkata","Bhubaneswar","Patna"],"West":["Mumbai","Pune","Ahmedabad","Surat"]}
names = iter(["Aditi Rao","Karan Mehta","Neha Kapoor","Rohit Sinha","Priya Nair","Arjun Iyer","Divya Menon","Sanjay Reddy",
 "Ananya Ghosh","Vikram Das","Ritika Sen","Manish Jha","Sneha Patil","Imran Shaikh","Pooja Desai","Nikhil Joshi"])
reps, stores, si = [], [], 1
for r in REGIONS:
    k = f"R{len(reps)+1:02d}"; reps.append((k,next(names),r,"Website"))
    k = f"R{len(reps)+1:02d}"; reps.append((k,next(names),r,"Marketplace"))
    a = f"R{len(reps)+1:02d}"; reps.append((a,next(names),r,"Retail"))
    b = f"R{len(reps)+1:02d}"; reps.append((b,next(names),r,"Retail"))
    for j,c in enumerate(cities[r]):
        stores.append((f"S{si:02d}",f"{c} Store",c,r,a if j%2==0 else b)); si+=1
reps = pd.DataFrame(reps, columns=["rep_id","rep_name","region","team"])
stores = pd.DataFrame(stores, columns=["store_id","store_name","city","region","rep_id"])

# ---------- promotions ----------
promos = pd.DataFrame([
 ("P01","Summer Glow","2024-05-10","2024-05-20",.15,"All"),("P02","Mid-Year Sale","2024-07-12","2024-07-21",.20,"Online"),
 ("P03","Festive Beauty Fest","2024-10-15","2024-11-03",.25,"All"),("P04","Winter Care","2024-12-18","2024-12-31",.15,"All"),
 ("P05","Valentine Edit","2025-02-07","2025-02-14",.15,"All"),("P06","Summer Glow 2","2025-05-09","2025-05-19",.15,"All"),
 ("P07","Mid-Year Sale 2","2025-07-11","2025-07-20",.20,"Online"),("P08","Marketplace Mega Deal","2025-08-20","2025-09-10",.40,"Marketplace B"),
 ("P09","Festive Beauty Fest 2","2025-10-05","2025-10-24",.25,"All"),("P10","Winter Care 2","2025-12-18","2025-12-31",.15,"All"),
 ("P11","Clearance Blast","2026-01-15","2026-02-05",.40,"Marketplace B"),("P12","Valentine Edit 2","2026-02-07","2026-02-14",.15,"All")],
 columns=["promo_id","promo_name","start_date","end_date","discount_pct","applies_to"])

# ---------- customers ----------
creg = rng.choice(REGIONS, N_CUST, p=[.31,.28,.15,.26])
customers = pd.DataFrame({"customer_id":[f"C{x:05d}" for x in range(1,N_CUST+1)],"region":creg,
  "city":[rng.choice(cities[r]) for r in creg],
  "age_band":rng.choice(["18-24","25-34","35-44","45+"],N_CUST,p=[.29,.41,.20,.10]),
  "gender":rng.choice(["Female","Male","Undisclosed"],N_CUST,p=[.78,.14,.08])})

# ---------- orders ----------
days = pd.date_range(START, END); d = np.arange(len(days))
season = np.array([days[k].month for k in d]); s = {1:.92,2:.98,3:.95,4:.92,5:1,6:.92,7:.98,8:.98,9:1,10:1.38,11:1.22,12:1.10}
w = np.array([s[m] for m in season])*(1+.16*d/365)*np.where(days.dayofweek>=5,1.2,1)
for p in promos.itertuples():
    lift = {"P08":1.10,"P11":1.06}.get(p.promo_id, 1.18)
    w[(days>=p.start_date)&(days<=p.end_date)] *= lift
oday = np.sort(rng.choice(d, N_ORDERS, p=w/w.sum()))
t = oday/len(d)
cw = rng.lognormal(0,.8,N_CUST)
east = (creg=="East"); o_cust = rng.choice(N_CUST,N_ORDERS,p=cw/cw.sum())
swap = east[o_cust] & (rng.random(N_ORDERS) < .38*t)                 # East demand fades over time
ne = np.where(~east)[0]; o_cust[swap] = rng.choice(ne, swap.sum(), p=cw[ne]/cw[ne].sum())
o_reg = creg[o_cust]
pb = .11+.17*t; pa = np.full(N_ORDERS,.24); pr = .31-.06*t; pw = 1-pa-pb-pr   # Marketplace B gains share
u = rng.random(N_ORDERS); ch = np.where(u<pw,0,np.where(u<pw+pa,1,np.where(u<pw+pa+pb,2,3)))
store_by_reg = {r:stores[stores.region==r].store_id.values for r in REGIONS}
o_store = np.array([rng.choice(store_by_reg[r]) if c==3 else "" for r,c in zip(o_reg,ch)])

nl = rng.choice([1,2,3,4],N_ORDERS,p=[.48,.29,.15,.08])
o = np.repeat(np.arange(N_ORDERS),nl); n=len(o)
prod = rng.choice(len(products),n,p=pop)
key = pd.DataFrame({"o":o,"p":prod}).duplicated().values
o,prod = o[~key],prod[~key]; n=len(o)
date = days[oday[o]]; c = ch[o]; reg = o_reg[o]; st = o_store[o]
qty = rng.choice([1,2,3],n,p=[.78,.17,.05]); mrp = products.mrp.values[prod]; sub = products.sub_category.values[prod]
disc = np.zeros(n); promo = np.array([""]*n,dtype=object)
cname = channels.channel_name.values[c]
for p in promos.itertuples():
    ok = (date>=p.start_date)&(date<=p.end_date)
    if p.applies_to=="Online": ok &= c<3
    elif p.applies_to!="All": ok &= cname==p.applies_to
    ok &= rng.random(n)<(.90 if p.discount_pct>=.4 else .72)
    promo[ok]=p.promo_id; disc[ok]=p.discount_pct
# everyday discounts given with no promo code
srep = dict(zip(stores.store_id,stores.rep_id)); lrep=np.array([srep.get(x,"") for x in st])
np_ = promo==""
prob = np.select([c==0,c==1,c==2],[.22,.42,.62],.12)
give = np_ & (rng.random(n)<prob)
disc[give] = rng.choice([.05,.08,.10,.12],give.sum())
b = give&(c==2); disc[b]=rng.choice([.10,.15,.20,.25],b.sum())
heavy = np_&(lrep=="R08")&(date>=pd.Timestamp("2025-04-01"))&(rng.random(n)<.72)     # one rep over-discounts
disc[heavy]=rng.choice([.18,.22,.28],heavy.sum())
# returns and cancellations
rr = np.where(products.category.values[prod]=="Makeup",.055,.032)*np.select([c==0,c==3],[1,.4],1.5)
f = sub=="Foundation"; rr[f] = np.select([c[f]==0,c[f]==3],[.13,.04],.25)
x = rng.random(n); canc = (rng.random(N_ORDERS)<.03)[o]&(c<3)
status = np.where(canc,"Cancelled",np.where(x<rr,"Returned","Delivered"))
lines_in = np.bincount(o)[o]
ship = np.where(c==3,6.,(np.where(reg=="East",112,68)*rng.uniform(.88,1.12,n))/np.sqrt(lines_in))
ship = np.where(status=="Returned",ship+np.where(c==3,0,65),ship); ship=np.where(status=="Cancelled",0,ship).round(2)
sales = pd.DataFrame({"order_line_id":[f"L{k:06d}" for k in range(1,n+1)],"order_id":[f"O{k+1:06d}" for k in o],
 "order_date":date.strftime("%Y-%m-%d"),"customer_id":customers.customer_id.values[o_cust[o]],"sku":products.sku.values[prod],
 "channel_name":cname,"store_id":st,"region":reg,"quantity":qty,"unit_mrp":mrp,"discount_pct":disc.round(2),
 "promo_id":promo,"order_status":status,"shipping_cost":ship})

# ---------- monthly targets per rep ----------
sales["rep_id"]=lrep
for r in reps[reps.team!="Retail"].itertuples():
    m=(sales.region==r.region)&(sales.channel_name.isin(["Own Website"] if r.team=="Website" else ["Marketplace A","Marketplace B"]))
    sales.loc[m,"rep_id"]=r.rep_id
v=sales.assign(net=np.where(sales.order_status=="Delivered",sales.quantity*sales.unit_mrp*(1-sales.discount_pct),0),month=sales.order_date.str[:7])
base=v.groupby(["rep_id","month"]).net.sum().unstack(fill_value=0); mon=list(base.columns); share=base.sum()/base.sum().sum()
stretch={r:rng.uniform(.97,1.09) for r in reps.rep_id}; stretch.update({"R09":1.17,"R10":1.10,"R11":1.24,"R12":1.20,"R08":.96})
tg=[]
for r in reps.rep_id:
    for fy in (mon[:12],mon[12:]):
        tot=base.loc[r,fy].sum()*stretch[r]*(1.03 if fy[0]=="2025-04" else .99); sh=share[fy]/share[fy].sum()
        tg += [(r,m+"-01",int(round(tot*sh[m],-2))) for m in fy]
targets=pd.DataFrame(tg,columns=["rep_id","month_start","target_net_revenue"])
sales=sales.drop(columns="rep_id")
sales.to_pickle("/tmp/truth.pkl") if Path("/tmp").exists() else None

# ---------- make the sales extract messy, as real exports are ----------
raw=sales.copy(); raw["quantity"]=raw.quantity.astype(object); raw["discount_pct"]=raw.discount_pct.astype(object)
pick=lambda frac: rng.random(n)<frac
m=pick(.18); raw.loc[m,"order_date"]=pd.to_datetime(raw.order_date[m]).dt.strftime("%d/%m/%Y")
m=pick(.04); raw.loc[m,"sku"]=raw.sku[m].str.lower()
m=pick(.03); raw.loc[m,"sku"]=raw.sku[m].str.replace("-","_")
m=pick(.02); raw.loc[m,"sku"]=" "+raw.sku[m]+" "
m=pick(.05); raw.loc[m,"region"]=raw.region[m].str.upper()
m=pick(.03); raw.loc[m,"region"]=raw.region[m].str[0]
m=pick(.05)&((raw.promo_id!="")|(raw.discount_pct.astype(float)==0)).values; raw.loc[m,"discount_pct"]=""
junk=raw.sample(60,random_state=1).copy(); junk["order_line_id"]=[f"T{k:05d}" for k in range(60)]; junk["order_id"]="TEST"; junk["quantity"]=0
raw=pd.concat([raw,raw.sample(650,random_state=2),junk]).sample(frac=1,random_state=3)
for nme,df in dict(sales_raw=raw,products=products.drop(columns="base_cost"),product_costs=costs,channels=channels,stores=stores,
   sales_reps=reps,promotions=promos,customers=customers,targets=targets).items():
    df.to_csv(RAW/f"{nme}.csv",index=False); print(f"{nme:15s}{len(df):>8,}")
