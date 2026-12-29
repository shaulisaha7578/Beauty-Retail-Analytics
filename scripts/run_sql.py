"""Loads the CSVs, runs the SQL files, saves query results and the Power BI tables. Run from the project root."""
import sqlite3, re, pandas as pd
from pathlib import Path
Path("beauty_sales.db").unlink(missing_ok=True)
con=sqlite3.connect("beauty_sales.db"); con.executescript(Path("sql/01_schema.sql").read_text())
for t in ["products","product_costs","channels","stores","sales_reps","promotions","customers","targets","sales_raw"]:
    kw=dict(dtype=str,keep_default_na=False) if t=="sales_raw" else {}
    pd.read_csv(f"data/raw/{t}.csv",**kw).to_sql(t,con,if_exists="append",index=False)
def table(df):
    s=lambda v:"" if pd.isna(v) else str(v)
    return "\n".join(["| "+" | ".join(df.columns)+" |","|"+"---|"*len(df.columns)]+["| "+" | ".join(map(s,r))+" |" for r in df.itertuples(index=False)])
out=["# SQL results\n\nOutput of `sql/02_clean.sql` and `sql/03_analysis.sql`. Synthetic data.\n"]
for f in ["02_clean","03_analysis"]:
    out.append(f"\n## {f}.sql\n"); txt=Path(f"sql/{f}.sql").read_text(); buf=""
    for line in txt.splitlines(True):
        buf+=line
        if sqlite3.complete_statement(buf):
            title=[l[3:].strip() for l in buf.splitlines() if re.match(r"-- (Q\d|[A-D]\.)",l)]
            body="\n".join(l for l in buf.splitlines() if not l.startswith("--")).strip()
            if body.upper().startswith(("SELECT","WITH")): out.append(f"\n**{title[0]}**\n\n{table(pd.read_sql(buf,con))}\n")
            else: con.execute(buf)
            buf=""
con.commit(); Path("docs/sql_results.md").write_text("\n".join(out))
P=Path("data/powerbi"); P.mkdir(exist_ok=True,parents=True)
for t,n in {"fact_sales":"fact_sales","products":"dim_product","channels":"dim_channel","sales_reps":"dim_rep","stores":"dim_store","promotions":"dim_promotion","customers":"dim_customer","targets":"fact_targets"}.items():
    df=pd.read_sql(f"select * from {t}",con)
    # Power BI reads blank text as "" rather than null, so give "no promo" and "no store" their own rows
    if t=="fact_sales": df=df.fillna({"promo_id":"NONE","store_id":"ONLINE"})
    if t=="promotions": df.loc[len(df)]=["NONE","No promotion","2024-04-01","2026-03-31",0,"All"]
    if t=="stores": df.loc[len(df)]=["ONLINE","Online order","Online","Online",""]
    df.to_csv(P/f"{n}.csv",index=False)
con.commit(); con.execute("VACUUM")
