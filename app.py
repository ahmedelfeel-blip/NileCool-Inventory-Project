import streamlit as st
import pandas as pd
import numpy as np
import math, io, zipfile
from scipy.stats import norm, poisson

st.set_page_config(page_title="NileCool | Inventory Decision Support", page_icon="📦", layout="wide")
st.title("NileCool Appliances | Inventory Decision Support System")
st.caption("IME 452 • Fall 2026 • Decision support prototype")

REQUIRED = {
"Item_Master":["sku","description","category","unit_cost_egp","supplier_id","pack_size","min_order_qty","shelf_life_days","critical","seasonal"],
"Suppliers":["supplier_id","supplier_name","order_cost_egp","lead_time_mean_days","lead_time_sd_days"],
"Demand_History":["week_start","sku","demand_units"],
"Quantity_Discounts":["sku","supplier_id","min_qty","unit_price_egp"],
"Inventory_Status":["snapshot_date","sku","on_hand_units","backorders_units","on_order_units"],
"Open_POs":["po_number","supplier_id","sku","order_date","order_qty","expected_receipt_date"],
"Seasonal_Forecast":["sku","month","forecast_units"],
"Parameters":["parameter","value","unit","description"]}
PARAM_DEFAULT={"holding_cost_rate":0.30,"weeks_per_year":52,"review_period_weeks":1,"target_fill_rate_A":0.98,"target_fill_rate_B":0.96,"target_fill_rate_C":0.93,"target_fill_rate_critical":0.995,"abc_cutoff_A":0.80,"abc_cutoff_B":0.95,"max_po_lines_per_year":500,"warehouse_cycle_stock_budget_egp":7050000}

def read_upload(upload):
    if upload.name.lower().endswith(".zip"):
        z=zipfile.ZipFile(upload)
        tables={}
        for name in z.namelist():
            if name.lower().endswith(".csv"):
                key=name.split("/")[-1][:-4]
                tables[key]=pd.read_csv(z.open(name))
        if not tables:
            xls=[n for n in z.namelist() if n.lower().endswith(".xlsx")]
            if xls:
                x=pd.ExcelFile(io.BytesIO(z.read(xls[0])))
                tables={s:pd.read_excel(x,sheet_name=s) for s in x.sheet_names}
        return tables
    if upload.name.lower().endswith(".xlsx"):
        x=pd.ExcelFile(upload)
        return {s:pd.read_excel(x,sheet_name=s) for s in x.sheet_names}
    raise ValueError("Upload the supplied ZIP or XLSX workbook.")

def validate(t):
    errors=[]
    for name, cols in REQUIRED.items():
        if name not in t:
            errors.append(f"Missing table: {name}")
        else:
            missing=[c for c in cols if c not in t[name].columns]
            if missing: errors.append(f"{name}: missing columns {missing}")
    if errors:
        return errors
    # Validate types without rejecting intentionally blank optional fields or
    # demand values that are explicitly audited and cleaned later.
    numeric_cols={
        "Item_Master":["unit_cost_egp","pack_size","min_order_qty","shelf_life_days","current_min","current_max"],
        "Suppliers":["order_cost_egp","lead_time_mean_days","lead_time_sd_days"],
        "Demand_History":["demand_units"],
        "Quantity_Discounts":["min_qty","unit_price_egp"],
        "Inventory_Status":["on_hand_units","backorders_units","on_order_units"],
        "Open_POs":["order_qty"],
        "Seasonal_Forecast":["forecast_units"],
    }
    for table, cols in numeric_cols.items():
        for col in cols:
            raw=t[table][col]
            bad=raw.notna() & pd.to_numeric(raw,errors="coerce").isna()
            if bad.any(): errors.append(f"{table}.{col}: {int(bad.sum())} non-numeric value(s)")
    date_cols={"Demand_History":["week_start"],"Inventory_Status":["snapshot_date"],"Open_POs":["order_date","expected_receipt_date"],"Seasonal_Forecast":["month"]}
    for table, cols in date_cols.items():
        for col in cols:
            raw=t[table][col]
            bad=raw.notna() & pd.to_datetime(raw,errors="coerce").isna()
            if bad.any(): errors.append(f"{table}.{col}: {int(bad.sum())} invalid date value(s)")
    # Key fields must be populated and identifiers must be unique in master tables.
    key_cols={"Item_Master":["sku","supplier_id"],"Suppliers":["supplier_id"],"Demand_History":["sku","week_start"],"Inventory_Status":["sku"],"Open_POs":["po_number","sku","supplier_id"],"Seasonal_Forecast":["sku","month"]}
    for table, cols in key_cols.items():
        for col in cols:
            if t[table][col].isna().any(): errors.append(f"{table}.{col}: missing key value(s)")
    unique_keys=[("Item_Master","sku"),("Suppliers","supplier_id"),("Inventory_Status","sku"),("Open_POs","po_number"),("Seasonal_Forecast",["sku","month"]),("Quantity_Discounts",["sku","supplier_id","min_qty"])]
    for table,cols in unique_keys:
        if t[table].duplicated(cols).any(): errors.append(f"{table}.{cols}: duplicate key row(s)")
    positive_fields={
        "Item_Master":["unit_cost_egp","pack_size","min_order_qty"],
        "Suppliers":["order_cost_egp","lead_time_mean_days"],
        "Quantity_Discounts":["unit_price_egp"],
        "Inventory_Status":["on_hand_units","backorders_units","on_order_units"],
        "Open_POs":["order_qty"],
        "Seasonal_Forecast":["forecast_units"],
    }
    for table,cols in positive_fields.items():
        for col in cols:
            vals=pd.to_numeric(t[table][col],errors="coerce")
            if (vals.dropna()<0).any(): errors.append(f"{table}.{col}: negative values are not allowed")
            if col in ["unit_cost_egp","pack_size","min_order_qty","order_cost_egp","unit_price_egp"] and (vals.dropna()<=0).any():
                errors.append(f"{table}.{col}: values must be greater than zero")
    # Referential integrity is essential for a safe buyer recommendation.
    item_skus=set(t["Item_Master"].sku.astype(str)); supplier_ids=set(t["Suppliers"].supplier_id.astype(str))
    checks=[
        ("Item_Master.supplier_id",set(t["Item_Master"].supplier_id.astype(str)),supplier_ids),
        ("Inventory_Status.sku",set(t["Inventory_Status"].sku.astype(str)),item_skus),
        ("Open_POs.sku",set(t["Open_POs"].sku.astype(str)),item_skus),
        ("Open_POs.supplier_id",set(t["Open_POs"].supplier_id.astype(str)),supplier_ids),
        ("Demand_History.sku",set(t["Demand_History"].sku.astype(str)),item_skus),
        ("Quantity_Discounts.sku",set(t["Quantity_Discounts"].sku.astype(str)),item_skus),
        ("Quantity_Discounts.supplier_id",set(t["Quantity_Discounts"].supplier_id.astype(str)),supplier_ids),
        ("Seasonal_Forecast.sku",set(t["Seasonal_Forecast"].sku.astype(str)),item_skus),
    ]
    for label, found, allowed in checks:
        unknown=found-allowed
        if unknown: errors.append(f"{label}: unknown identifier(s), e.g. {sorted(unknown)[:5]}")
    return errors


@st.cache_data(show_spinner=False)
def load_default(path):
    x=pd.ExcelFile(path)
    return {s:pd.read_excel(x,sheet_name=s) for s in x.sheet_names}

uploaded=st.sidebar.file_uploader("Upload ERP workbook / Data ZIP",type=["xlsx","zip"])
if uploaded:
    try: tables=read_upload(uploaded); st.sidebar.success("Uploaded dataset loaded")
    except Exception as e: st.error(str(e)); st.stop()
else:
    try: tables=load_default("data/NileCool_Inventory_Data.xlsx")
    except Exception:
        st.info("Upload the NileCool Excel workbook or ZIP file to begin."); st.stop()

errors=validate(tables)
if errors:
    st.error("Dataset validation failed")
    for e in errors: st.write("• "+e)
    st.stop()

items=tables["Item_Master"].copy()
sup=tables["Suppliers"].copy()
demand=tables["Demand_History"].copy()
status=tables["Inventory_Status"].copy()
pos=tables["Open_POs"].copy()
discounts=tables["Quantity_Discounts"].copy()
seasonal=tables["Seasonal_Forecast"].copy()
params=PARAM_DEFAULT.copy()
if "Parameters" in tables:
    for _,r in tables["Parameters"].iterrows():
        if r["parameter"] in params:
            try: params[r["parameter"]]=float(r["value"])
            except: pass

st.sidebar.header("Policy parameters")
holding=st.sidebar.number_input("Annual holding rate",0.01,1.0,float(params["holding_cost_rate"]),0.01)
review=st.sidebar.number_input("Review period (weeks)",1.0,4.0,float(params["review_period_weeks"]),0.5)
a_target=st.sidebar.slider("Class A P2",0.90,0.999,float(params["target_fill_rate_A"]),0.001)
b_target=st.sidebar.slider("Class B P2",0.90,0.999,float(params["target_fill_rate_B"]),0.001)
c_target=st.sidebar.slider("Class C P2",0.90,0.999,float(params["target_fill_rate_C"]),0.001)
crit_target=st.sidebar.slider("Critical P2",0.95,0.999,float(params["target_fill_rate_critical"]),0.001)
abc_a=st.sidebar.slider("ABC A cumulative cutoff",0.50,0.95,float(params["abc_cutoff_A"]),0.01)
abc_b=st.sidebar.slider("ABC B cumulative cutoff",abc_a+0.01,0.999,float(params["abc_cutoff_B"]),0.01)

# Data validation / cleaning rules
demand["week_start"]=pd.to_datetime(demand["week_start"],errors="coerce")
demand["demand_units_original"]=pd.to_numeric(demand["demand_units"],errors="coerce")
issues=[]
issues.append({"Issue":"Missing demand values","Rows":int(demand.demand_units_original.isna().sum()),"Treatment":"Impute 0 for weekly issue history; retain audit count"})
issues.append({"Issue":"Negative demand / returns","Rows":int((demand.demand_units_original<0).sum()),"Treatment":"Set negative issue quantity to 0 for demand estimation; retain audit count"})
issues.append({"Issue":"Duplicate SKU-week keys","Rows":int(demand.duplicated(["sku","week_start"]).sum()),"Treatment":"Aggregate multiple rows for the same SKU-week; inspect source before treating as erroneous"})
issues.append({"Issue":"Invalid dates","Rows":int(demand.week_start.isna().sum()),"Treatment":"Exclude from time-series calculations"})
demand["demand_clean"]=demand.demand_units_original.fillna(0).clip(lower=0)
demand=demand.dropna(subset=["week_start"])
# Weekly demand panel; missing SKU-week records are treated as zero issues
weeks=sorted(demand.week_start.unique())
all_idx=pd.MultiIndex.from_product([items.sku.unique(),weeks],names=["sku","week_start"])
weekly=(demand.groupby(["sku","week_start"],as_index=False).demand_clean.sum().set_index(["sku","week_start"]).reindex(all_idx,fill_value=0).reset_index())
annual=demand.groupby("sku").demand_clean.sum().rename("annual_units")
# Convert the observed history directly to a 52-week annual rate (avoid double scaling).
items=items.merge(annual,on="sku",how="left").fillna({"annual_units":0})
items["annual_units"] = items["annual_units"] * (52 / max(1, demand["week_start"].nunique()))
items["annual_value"]=items.annual_units*items.unit_cost_egp
items=items.sort_values("annual_value",ascending=False).reset_index(drop=True)
total_val=items.annual_value.sum()
items["cum_value_share"]=items.annual_value.cumsum()/total_val if total_val else 0
items["ABC"]=np.where(items.cum_value_share<=abc_a,"A",np.where(items.cum_value_share<=abc_b,"B","C"))
# Assign first SKU crossing cut-off to previous class
if len(items):
    items.loc[items.cum_value_share.shift(fill_value=0)<abc_a,"ABC"]=items.loc[items.cum_value_share.shift(fill_value=0)<abc_a,"ABC"].replace({"B":"A","C":"A"})
    items.loc[(items.cum_value_share.shift(fill_value=0)>=abc_a)&(items.cum_value_share.shift(fill_value=0)<abc_b),"ABC"]=items.loc[(items.cum_value_share.shift(fill_value=0)>=abc_a)&(items.cum_value_share.shift(fill_value=0)<abc_b),"ABC"].replace({"C":"B"})
targets={"A":a_target,"B":b_target,"C":c_target}
items["P2_target"]=items.apply(lambda r: crit_target if str(r.critical).upper()=="Y" else targets[r.ABC],axis=1)
weekly_stats=weekly.groupby("sku").demand_clean.agg(mu_week="mean",sd_week="std").fillna(0).reset_index()
items=items.merge(weekly_stats,on="sku",how="left").fillna({"mu_week":0,"sd_week":0})
items["demand_cv"] = np.where(items.mu_week>0,items.sd_week/items.mu_week,np.nan)
items["demand_pattern"] = np.select(
    [items.seasonal.astype(str).str.upper()=="Y",items.mu_week<1,items.demand_cv.fillna(np.inf)<=0.5],
    ["Seasonal","Slow-moving","Smooth"],default="Variable")
items=items.merge(sup[["supplier_id","order_cost_egp","lead_time_mean_days","lead_time_sd_days","supplier_name"]],on="supplier_id",how="left")
items=items.merge(status[["sku","on_hand_units","backorders_units","on_order_units"]],on="sku",how="left").fillna(0)
# Reconcile the open-PO register to the inventory snapshot. Open_POs is the
# detailed source for pipeline quantity; Inventory_Status is retained as a check.
po_check = pos.copy()
po_check["order_qty"] = pd.to_numeric(po_check["order_qty"], errors="coerce").fillna(0).clip(lower=0)
po_by_sku = po_check.groupby("sku").order_qty.sum().rename("open_po_units")
items = items.merge(po_by_sku, on="sku", how="left").fillna({"open_po_units":0})
items["on_order_status_units"] = items["on_order_units"]
items["open_po_reconciliation_diff"] = items["on_order_status_units"] - items["open_po_units"]
# Use the detailed open-PO register for inventory position, while exposing any mismatch.
items["on_order_units"] = items["open_po_units"]
items["inventory_position"]=items.on_hand_units+items.on_order_units-items.backorders_units
items["lead_weeks"]=items.lead_time_mean_days/7
items["protection_weeks"]=items.lead_weeks+review
items["sigma_protection"]=np.sqrt(items.protection_weeks*items.sd_week**2 + items.mu_week**2*(items.lead_time_sd_days/7)**2)
# P2 is unit fill rate, not cycle-service probability. Under the selected
# weekly (R,s,S) policy, expected shortage over L+R is divided by replenishment Q.
def fill_rate_k(p2, order_qty, sigma):
    """Solve the normal-loss P2 equation using practical replenishment Q."""
    if sigma <= 1e-12 or order_qty <= 1e-12: return 0.0
    from scipy.optimize import brentq
    from scipy.stats import norm as _norm
    def loss(k): return _norm.pdf(k) - k * (1 - _norm.cdf(k))
    target=(1-p2)*order_qty/sigma
    if target >= loss(-8): return -8.0
    if target <= loss(8): return 8.0
    return float(brentq(lambda k: loss(k)-target,-8,8))
items["mean_protection_demand"] = items.mu_week * items.protection_weeks
items["k"] = items.apply(lambda r: fill_rate_k(r.P2_target,r.mean_protection_demand,r.sigma_protection),axis=1)
items["safety_stock"]=np.ceil(items.k*items.sigma_protection).clip(lower=0)
items["reorder_point"]=np.ceil(items.mean_protection_demand+items.safety_stock)
# Slow movers use Poisson lead-time demand quantile rather than normal approximation
slow=items.mu_week<1
for ix,r in items[slow].iterrows():
    lam=max(0,r.mu_week*r.protection_weeks)
    items.loc[ix,"reorder_point"]=int(poisson.ppf(r.P2_target,lam))
    items.loc[ix,"safety_stock"]=max(0,items.loc[ix,"reorder_point"]-math.ceil(lam))
items["H"]=items.unit_cost_egp*holding
items["EOQ"]=np.sqrt(np.maximum(0,2*items.annual_units*items.order_cost_egp/np.maximum(items.H,1e-9)))
items["raw_Q"]=items.EOQ
# Evaluate EOQ and all-units quantity discounts with pack/MOQ and shelf-life feasibility.
disc_rows=[]
for _,r in items.iterrows():
    opts=discounts[(discounts.sku==r.sku)&(discounts.supplier_id==r.supplier_id)].copy()
    pack=max(1,int(r.pack_size) if pd.notna(r.pack_size) else 1)
    moq=max(1,int(r.min_order_qty) if pd.notna(r.min_order_qty) else 1)
    shelf_cap=np.inf
    if pd.notna(r.shelf_life_days) and float(r.shelf_life_days)>0 and r.mu_week>0:
        # Maximum units expected to be consumed within shelf life.
        shelf_cap=max(0,int(math.floor(float(r.shelf_life_days)/7*float(r.mu_week))))
    min_feasible=int(math.ceil(moq/pack)*pack)
    candidates=set()
    # Evaluate an EOQ candidate under every available all-units price tier,
    # because a lower unit price changes the annual holding cost and optimal Q.
    tier_prices=[float(r.unit_cost_egp)]
    if len(opts):
        tier_prices += [float(v) for v in opts.unit_price_egp.tolist()]
    for tier_price in tier_prices:
        tier_H=max(1e-9,tier_price*holding)
        tier_eoq=math.sqrt(max(0,2*float(r.annual_units)*float(r.order_cost_egp)/tier_H))
        tier_q=int(math.ceil(max(1,tier_eoq)/pack)*pack)
        candidates.add(max(min_feasible,tier_q))
    # Also test each price-break quantity itself after pack/MOQ rounding.
    for threshold in opts.min_qty.tolist():
        candidates.add(max(min_feasible,int(math.ceil(float(threshold)/pack)*pack)))
    feasible=[]
    for q in candidates:
        if q>shelf_cap: 
            continue
        # Re-evaluate the all-units price AFTER pack/MOQ rounding.
        elig=opts[opts.min_qty<=q]
        price=float(r.unit_cost_egp)
        if len(elig):
            price=float(elig.sort_values("min_qty").iloc[-1].unit_price_egp)
        annual_cost=(float(r.annual_units)/q)*float(r.order_cost_egp)+(q/2)*price*holding+float(r.annual_units)*price
        feasible.append((annual_cost,q,price))
    if feasible:
        best=min(feasible,key=lambda z:z[0])
        feasible_flag="Feasible"
    else:
        # Keep a visible recommendation but flag that MOQ/pack conflicts with shelf-life.
        q=min_feasible
        elig=opts[opts.min_qty<=q]
        price=float(r.unit_cost_egp) if len(elig)==0 else float(elig.sort_values("min_qty").iloc[-1].unit_price_egp)
        annual_cost=(float(r.annual_units)/q)*float(r.order_cost_egp)+(q/2)*price*holding+float(r.annual_units)*price
        best=(annual_cost,q,price)
        feasible_flag="MOQ/pack exceeds shelf-life consumption"
    disc_rows.append((*best,feasible_flag))
items["annual_relevant_total_cost"]=[x[0] for x in disc_rows]
items["recommended_Q"]=[x[1] for x in disc_rows]
items["effective_unit_price"]=[x[2] for x in disc_rows]
items["order_feasibility"]=[x[3] for x in disc_rows]
# Compare the practical quantity with the unrounded EOQ benchmark using the
# all-units price tier applicable at EOQ. This isolates the cost penalty of
# practical MOQ/pack/shelf-life/discount decisions.
def eoq_reference_cost(r):
    q=max(float(r.EOQ),1e-9)
    opts=discounts[(discounts.sku==r.sku)&(discounts.supplier_id==r.supplier_id)]
    elig=opts[opts.min_qty<=q]
    price=float(r.unit_cost_egp) if elig.empty else float(elig.sort_values("min_qty").iloc[-1].unit_price_egp)
    return (float(r.annual_units)/q)*float(r.order_cost_egp)+(q/2)*price*holding+float(r.annual_units)*price
items["EOQ_reference_total_cost"] = items.apply(eoq_reference_cost, axis=1)
# A zero-demand item has no meaningful theoretical EOQ benchmark; its contingency
# lot is a manual policy floor, not a comparable EOQ cost penalty.
items.loc[items.annual_units<=0,"EOQ_reference_total_cost"] = np.nan
items["practical_Q_cost_impact"] = items.annual_relevant_total_cost - items.EOQ_reference_total_cost

# Weekly periodic-review (R,s,S) policy: review every R weeks.
# Trigger at s; when IP < s, order up to S = s + Q.
# P2 = 1 - expected shortage over protection interval / replenishment quantity Q.
items["mean_protection_demand"] = items.mu_week * items.protection_weeks
items["review_demand"] = items.mu_week * review
items["k"] = items.apply(
    lambda r: fill_rate_k(r.P2_target, r.recommended_Q, r.sigma_protection), axis=1
)
items["safety_stock"] = np.ceil(items.k * items.sigma_protection).clip(lower=0)
items["reorder_point"] = np.ceil(items.mean_protection_demand + items.safety_stock)
items["order_up_to_level"] = items.reorder_point + items.recommended_Q
# Slow movers: discrete Poisson expected-shortage condition, not cycle-service quantile.
slow = items.mu_week < 1
for ix, r in items[slow].iterrows():
    lam = max(0.0, float(r.mean_protection_demand))
    target_shortage = (1.0 - float(r.P2_target)) * max(1.0, float(r.recommended_Q))
    s_level = 0
    while True:
        expected_shortage = lam * poisson.sf(s_level - 1, lam) - s_level * poisson.sf(s_level, lam)
        if expected_shortage <= target_shortage or s_level > lam + 20 * math.sqrt(lam + 1) + 100:
            break
        s_level += 1
    items.loc[ix, "reorder_point"] = s_level
    items.loc[ix, "order_up_to_level"] = s_level + r.recommended_Q
    items.loc[ix, "safety_stock"] = max(0, s_level - math.ceil(lam))
# Critical zero-demand SKU: no statistical distribution can be estimated.
critical_zero = (items.critical.astype(str).str.upper() == "Y") & (items.annual_units <= 0)
for ix, r in items[critical_zero].iterrows():
    floor_units = max(1, int(r.current_min) if pd.notna(r.current_min) else 1,
                      int(r.pack_size) if pd.notna(r.pack_size) else 1)
    items.loc[ix, "reorder_point"] = floor_units
    items.loc[ix, "order_up_to_level"] = floor_units + r.recommended_Q
    items.loc[ix, "safety_stock"] = floor_units
# Analytical P2 implied by integer S; zero-demand critical item is not statistically estimable.
items["expected_fill_rate"] = 1.0
normal_mask = ~slow
actual_k = np.divide(
    items.safety_stock.to_numpy(dtype=float),
    items.sigma_protection.to_numpy(dtype=float),
    out=np.zeros(len(items), dtype=float),
    where=items.sigma_protection.to_numpy(dtype=float) > 1e-12
)
normal_fill = 1.0 - items.sigma_protection.to_numpy(dtype=float) * (
    norm.pdf(actual_k) - actual_k * (1.0 - norm.cdf(actual_k))
) / np.maximum(1.0, items.recommended_Q.to_numpy(dtype=float))
items.loc[normal_mask, "expected_fill_rate"] = np.clip(normal_fill[normal_mask.to_numpy()], 0.0, 1.0)
for ix, r in items[slow].iterrows():
    lam = max(0.0, float(r.mean_protection_demand))
    s_level = int(r.reorder_point)
    exp_short = lam * poisson.sf(s_level - 1, lam) - s_level * poisson.sf(s_level, lam)
    items.loc[ix, "expected_fill_rate"] = float(np.clip(
        1.0 - exp_short / max(1.0, float(r.recommended_Q)), 0.0, 1.0
    ))
items.loc[critical_zero, "expected_fill_rate"] = np.nan
items["m3_model_note"] = ""
items.loc[slow, "m3_model_note"] = "Poisson expected-shortage method"
items.loc[critical_zero, "m3_model_note"] = "Zero demand history: current MIN / pack-size contingency floor; manual review"
items["expected_orders_per_year"] = items.annual_units / items.recommended_Q.clip(lower=1)
items["cycle_stock_value"]=items.recommended_Q/2*items.effective_unit_price
items["expected_PO_lines"]=np.where(items.annual_units>0,items.annual_units/items.recommended_Q,0)
# Do not silently inflate lot sizes to meet the annual PO-line cap: that can
# violate shelf-life and the cycle-stock budget. Report the capacity gap instead.
regular_mask=items.seasonal=="N"
base_po_lines=float(items.loc[regular_mask,"expected_PO_lines"].sum())
po_capacity=float(params["max_po_lines_per_year"])
items["base_Q_before_PO_cap"]=items.recommended_Q
items["po_capacity_gap_lines"]=max(0.0,base_po_lines-po_capacity)
items["order_flag"]=items.inventory_position<items.reorder_point
raw_order = np.maximum(0, items.order_up_to_level - items.inventory_position)
pack_units = items.pack_size.fillna(1).clip(lower=1).to_numpy(dtype=float)
moq_units = items.min_order_qty.fillna(1).clip(lower=1).to_numpy(dtype=float)
items["order_qty_now"] = np.where(
    items.order_flag,
    np.ceil(np.maximum(moq_units, raw_order) / pack_units) * pack_units,
    0
).astype(int)
items["line_value"]=items.order_qty_now*items.effective_unit_price
items["order_now_shelf_life_flag"] = False
for ix,r in items[items.order_qty_now>0].iterrows():
    if pd.notna(r.shelf_life_days) and float(r.shelf_life_days)>0 and float(r.mu_week)>0:
        shelf_cap=max(0,int(math.floor(float(r.shelf_life_days)/7*float(r.mu_week))))
        if int(r.order_qty_now)>shelf_cap:
            items.loc[ix,"order_now_shelf_life_flag"] = True
items["zero_demand_critical_flag"] = (items.critical.astype(str).str.upper()=="Y") & (items.annual_units<=0)
items["order_reason"]=np.where(
    items.order_flag,
    "IP " + items.inventory_position.round(0).astype(int).astype(str) + " < s " + items.reorder_point.round(0).astype(int).astype(str) + "; order " + items.order_qty_now.astype(str) + " units toward S" + np.where(items.order_now_shelf_life_flag," | MANUAL REVIEW: shelf-life cap","") + np.where(items.zero_demand_critical_flag," | MANUAL REVIEW: zero-demand critical contingency","") + np.where(items.order_feasibility!="Feasible"," | MANUAL REVIEW: MOQ/pack feasibility", ""),
    "IP at/above trigger s; no order"
)

# Tabs
tabs=st.tabs(["Executive Dashboard","M1 • Data & ABC","M2 • EOQ & Discounts","M3 • Safety Stock","M4 • Seasonal Plan","M5 • Sunday Orders","Validation"])
with tabs[0]:
    c1,c2,c3,c4=st.columns(4)
    c1.metric("SKUs",f"{len(items):,}")
    c2.metric("Annual usage value",f"EGP {total_val:,.0f}")
    c3.metric("On-hand inventory value",f"EGP {(items.on_hand_units*items.unit_cost_egp).sum():,.0f}")
    c4.metric("Backordered SKUs",int((items.backorders_units>0).sum()))
    c1,c2,c3,c4=st.columns(4)
    c1.metric("Current backorders",f"{items.backorders_units.sum():,.0f} units")
    c2.metric("Projected cycle stock",f"EGP {items[items.seasonal=='N'].cycle_stock_value.sum():,.0f}")
    dashboard_po_lines=float(items.loc[items.seasonal=="N","expected_PO_lines"].sum())
    c3.metric("Estimated PO lines / year",f"{dashboard_po_lines:,.0f}")
    c4.metric("Below reorder point",int(items.order_flag.sum()))
    if dashboard_po_lines > po_capacity:
        st.error(f"PO capacity exceeded: {dashboard_po_lines:,.1f} estimated lines/year vs {po_capacity:,.0f} available. Gap: {dashboard_po_lines-po_capacity:,.1f} lines/year.")
    else:
        st.success(f"PO capacity met: {dashboard_po_lines:,.1f} estimated lines/year vs {po_capacity:,.0f} available.")
    st.subheader("ABC distribution")
    abc=items.groupby("ABC",as_index=False).agg(SKUs=("sku","count"),Annual_EGP=("annual_value","sum"))
    st.bar_chart(abc.set_index("ABC")[["Annual_EGP"]])
    st.dataframe(abc,width="stretch")
    st.subheader("Inventory KPIs by ABC class — regular items")
    kpi_rows=[]
    for class_name,g in items[items.seasonal=="N"].groupby("ABC"):
        inv_value=float((g.on_hand_units*g.unit_cost_egp).sum())
        annual_value=float(g.annual_value.sum())
        valid=g.expected_fill_rate.notna()
        kpi_rows.append({
            "ABC":class_name,"SKUs":len(g),"On-hand value EGP":inv_value,
            "Annual usage value EGP":annual_value,
            "Inventory turnover":annual_value/inv_value if inv_value>0 else np.nan,
            "Days of supply":float(inv_value/annual_value*365) if annual_value>0 else np.nan,
            "Expected P2":float(np.average(g.loc[valid,"expected_fill_rate"],weights=g.loc[valid,"annual_units"].clip(lower=1))) if valid.any() else np.nan,
            "Below reorder point":int(g.order_flag.sum()),
        })
    regular_kpi=pd.DataFrame(kpi_rows)
    st.dataframe(regular_kpi,width="stretch")
    recon_bad=int((items.open_po_reconciliation_diff.abs()>1e-9).sum())
    if recon_bad:
        st.warning(f"Open-PO reconciliation: {recon_bad} SKU(s) differ between Open_POs and Inventory_Status. Inventory position uses the Open_POs register; investigate before releasing orders.")
    else:
        st.success("Open-PO reconciliation passed: detailed Open_POs quantities match Inventory_Status for all SKUs.")
    st.caption("Turnover and days of supply use EGP inventory value and annual EGP usage value; the current on-hand snapshot is a proxy for average inventory. Expected P2 is analytical, not realized historical service.")
with tabs[1]:
    st.subheader("Data validation and cleaning log")
    st.dataframe(pd.DataFrame(issues),width="stretch")
    st.write(f"Cleaned demand rows: {len(demand):,} • Weekly panel rows: {len(weekly):,}")
    st.info("Demand history covers 104 weeks. Annual usage is normalized as total cleaned demand ÷ 2 (52-week year).")
    st.subheader("ABC / Pareto")
    st.line_chart(items.sort_values("annual_value",ascending=False).reset_index(drop=True)[["cum_value_share"]])
    st.dataframe(items[["sku","description","annual_units","annual_value","mu_week","sd_week","demand_cv","demand_pattern","cum_value_share","ABC","critical","seasonal"]],width="stretch")
    st.caption("Demand pattern rule: Seasonal if the seasonal flag is Y; otherwise Slow-moving if mean weekly demand < 1; otherwise Smooth if CV ≤ 0.50; otherwise Variable.")
with tabs[2]:
    infeasible=int((items.order_feasibility!="Feasible").sum())
    if infeasible:
        st.warning(f"{infeasible} SKU(s) have MOQ/pack quantities that exceed estimated shelf-life consumption. Review supplier MOQ or shelf life before ordering.")
    st.info(f"Estimated regular-item PO lines/year: {base_po_lines:,.0f} vs capacity {po_capacity:,.0f}. Gap: {max(0,base_po_lines-po_capacity):,.0f}. Lot sizes are not auto-inflated because that could violate shelf-life and budget constraints.")

    st.subheader("EOQ and practical order quantity")
    st.caption("EOQ uses supplier order cost and annual holding cost. Final quantity evaluates all-units price breaks, MOQ, pack size and shelf-life cap.")
    st.caption("Cost impact = practical-quantity annual cost minus the theoretical EOQ reference cost. A negative value means the practical/discount choice is cheaper; a positive value is a penalty. Zero-demand contingency items have no EOQ comparison.")
    st.dataframe(items[items.seasonal=="N"][["sku","supplier_name","annual_units","order_cost_egp","H","EOQ","recommended_Q","effective_unit_price","annual_relevant_total_cost","EOQ_reference_total_cost","practical_Q_cost_impact","cycle_stock_value","expected_PO_lines","order_feasibility"]],width="stretch")
    total_cost_impact=float(items.loc[items.seasonal=="N","practical_Q_cost_impact"].sum())
    st.metric("Portfolio cost impact vs theoretical EOQ",f"EGP {total_cost_impact:,.0f}","Negative = estimated saving; positive = penalty")
    st.metric("Regular-item cycle stock budget",f"EGP {items[items.seasonal=='N'].cycle_stock_value.sum():,.0f}",f"Budget EGP {params['warehouse_cycle_stock_budget_egp']:,.0f}")
    m2_po_lines=float(items.loc[items.seasonal=="N","expected_PO_lines"].sum())
    st.metric("Regular-item PO lines/year",f"{m2_po_lines:,.0f}")
    if m2_po_lines > float(params["max_po_lines_per_year"]):
        st.error(f"PO capacity exceeded by {m2_po_lines-float(params['max_po_lines_per_year']):,.1f} lines/year.")
    else:
        st.success("Annual PO-line capacity is met.")
with tabs[3]:
    st.subheader("Probabilistic demand policy")
    st.caption("Weekly periodic-review (R,s,S) policy: R = 1 week by default; if inventory position is below s, order up to S = s + Q. Protection interval = L + R. P2 uses expected shortage divided by replenishment quantity Q.")
    st.dataframe(items[items.seasonal=="N"][["sku","ABC","critical","mu_week","sd_week","lead_time_mean_days","lead_time_sd_days","protection_weeks","P2_target","k","safety_stock","reorder_point","order_up_to_level","expected_fill_rate","expected_orders_per_year","inventory_position","m3_model_note"]],width="stretch")
    st.write("Safety stock value (regular SKUs): EGP {:,.0f}".format((items[items.seasonal=="N"].safety_stock*items[items.seasonal=="N"].unit_cost_egp).sum()))
    fill_rows = []
    for class_name, group in items[items.seasonal=="N"].groupby("ABC"):
        valid = group[group.expected_fill_rate.notna()]
        class_fill = (
            float(np.average(valid.expected_fill_rate,
                             weights=valid.annual_units.clip(lower=1)))
            if len(valid) else np.nan
        )
        fill_rows.append({"ABC": class_name, "Expected unit fill rate": class_fill})
    fill_by_class = pd.DataFrame(fill_rows)
    st.caption("reorder_point is the trigger level s; order_up_to_level is S = s + Q for the weekly (R,s,S) policy.")
    st.subheader("Expected fill rate by ABC class")
    st.dataframe(fill_by_class,width="stretch")
    st.markdown("**Sensitivity check — uniform P2 target of 98%**")
    sens_rows=[]
    regular_items=items[items.seasonal=="N"].copy()
    for lead_mult in [0.8,1.0,1.2]:
        total_ss_value=0.0
        for _, rr in regular_items.iterrows():
            prot=rr.lead_time_mean_days/7*lead_mult+review
            mean_p=rr.mu_week*prot
            sigma_p=math.sqrt(max(0,prot*rr.sd_week**2+rr.mu_week**2*(rr.lead_time_sd_days/7)**2))
            if rr.mu_week<1:
                q_sens=max(1.0,float(rr.recommended_Q))
                target_short=(1.0-0.98)*max(1.0,float(rr.recommended_Q))
                rp=0
                while True:
                    exp_short=max(0.0,mean_p*poisson.sf(rp-1,mean_p)-rp*poisson.sf(rp,mean_p))
                    if exp_short<=target_short: break
                    rp+=1
                ss=max(0,rp-math.ceil(mean_p))
            else:
                kk=fill_rate_k(0.98,float(rr.recommended_Q),sigma_p)
                ss=max(0,math.ceil(kk*sigma_p))
            total_ss_value += ss*rr.unit_cost_egp
        sens_rows.append({"Mean lead-time scenario":"-20%" if lead_mult<1 else ("Base" if lead_mult==1 else "+20%"),
                          "Safety stock value (EGP)":round(total_ss_value)})
    st.dataframe(pd.DataFrame(sens_rows),hide_index=True,width="stretch")
    st.subheader("Safety-stock versus service trade-off")
    trade_rows=[]
    for target_p2 in [0.90,0.93,0.96,0.98,0.995]:
        total_ss=0.0; weighted_fill=0.0; weight_total=0.0
        for _,rr in regular_items.iterrows():
            q=max(1.0,float(rr.recommended_Q)); lam=max(0.0,float(rr.mean_protection_demand)); sig=max(0.0,float(rr.sigma_protection))
            if rr.mu_week<1:
                rp=0
                while True:
                    shortage=lam*poisson.sf(rp-1,lam)-rp*poisson.sf(rp,lam)
                    if shortage<=(1-target_p2)*q or rp>lam+20*math.sqrt(lam+1)+100: break
                    rp+=1
                ss=max(0,rp-math.ceil(lam))
                implied=max(0.0,1.0-shortage/q)
            else:
                kk=fill_rate_k(target_p2,q,sig)
                ss=max(0,math.ceil(kk*sig))
                ki=ss/sig if sig>1e-12 else 0.0
                shortage=sig*(norm.pdf(ki)-ki*(1-norm.cdf(ki)))
                implied=float(np.clip(1.0-shortage/q,0,1))
            total_ss += ss*float(rr.unit_cost_egp)
            if float(rr.annual_units)>0:
                weighted_fill += implied*float(rr.annual_units); weight_total += float(rr.annual_units)
        trade_rows.append({"Uniform P2 target":target_p2,"Safety stock value EGP":total_ss,"Analytical weighted P2":weighted_fill/weight_total if weight_total else np.nan})
    trade_curve=pd.DataFrame(trade_rows)
    st.dataframe(trade_curve,hide_index=True,width="stretch")
    st.line_chart(trade_curve.set_index("Uniform P2 target")[["Safety stock value EGP"]])
    st.caption("Trade-off curve is an analytical uniform-target scenario across regular items, not a simulated achieved-service curve. Sensitivity is a planning diagnostic, not a validated service-level simulation.")
with tabs[4]:
    st.subheader("12-month seasonal replenishment")
    st.caption("Monthly forecast is deterministic. All four methods use the same setup + holding-cost basis; Wagner–Whitin is the exact finite-horizon optimum under these assumptions.")
    def plan_cost(d, plan, A, h):
        """Relevant setup + end-of-month holding cost for a deterministic lot plan."""
        total = 0.0
        for idx, (start, qty) in enumerate(plan):
            start0 = start - 1
            next_start = plan[idx + 1][0] - 1 if idx + 1 < len(plan) else len(d)
            total += A
            for month in range(start0, next_start):
                total += float(d[month]) * h * (month - start0)
        return total

    def wagner_whitin(d, A, h):
        """Exact dynamic-programming lot sizing; zero-demand periods do not create orders."""
        n = len(d)
        f = [0.0] + [float("inf")] * n
        previous = [0] * (n + 1)
        for end in range(1, n + 1):
            if float(d[end - 1]) <= 0:
                f[end] = f[end - 1]
                previous[end] = 0
                continue
            for start in range(1, end + 1):
                holding = sum(float(d[k - 1]) * h * (k - start) for k in range(start, end + 1))
                candidate = f[start - 1] + A + holding
                if candidate < f[end]:
                    f[end] = candidate
                    previous[end] = start
        plan = []
        end = n
        while end > 0:
            start = previous[end]
            if start == 0:
                end -= 1
                continue
            qty = sum(float(v) for v in d[start - 1:end])
            plan.append((start, qty))
            end = start - 1
        return list(reversed(plan))

    def silver_meal(d, A, h):
        """Silver-Meal: extend coverage while average cost per period does not increase."""
        n = len(d); plan = []; start = 0
        while start < n:
            if float(d[start]) <= 0:
                start += 1
                continue
            cumulative_holding = 0.0; previous_average = float("inf"); chosen = start
            for end in range(start, n):
                cumulative_holding += float(d[end]) * h * (end - start)
                average = (A + cumulative_holding) / (end - start + 1)
                if average > previous_average + 1e-12:
                    break
                previous_average = average; chosen = end
            plan.append((start + 1, sum(float(v) for v in d[start:chosen + 1])))
            start = chosen + 1
        return plan

    def least_unit_cost(d, A, h):
        """LUC: extend coverage while setup + holding cost per unit does not increase."""
        n = len(d); plan = []; start = 0
        while start < n:
            if float(d[start]) <= 0:
                start += 1
                continue
            cumulative_demand = 0.0; cumulative_holding = 0.0
            previous_metric = float("inf"); chosen = start
            for end in range(start, n):
                cumulative_demand += float(d[end])
                cumulative_holding += float(d[end]) * h * (end - start)
                metric = (A + cumulative_holding) / cumulative_demand if cumulative_demand > 0 else float("inf")
                if metric > previous_metric + 1e-12:
                    break
                previous_metric = metric; chosen = end
            plan.append((start + 1, sum(float(v) for v in d[start:chosen + 1])))
            start = chosen + 1
        return plan

    def part_period_balancing(d, A, h):
        """PPB: choose the horizon closest to the economic part-period quantity."""
        n = len(d); plan = []
        economic_part_periods = A / h if h > 0 else float("inf")
        start = 0
        while start < n:
            if float(d[start]) <= 0:
                start += 1
                continue
            cumulative_part_periods = 0.0; chosen = start; best_gap = float("inf")
            for end in range(start, n):
                if end > start:
                    cumulative_part_periods += float(d[end]) * (end - start)
                gap = abs(cumulative_part_periods - economic_part_periods)
                if gap < best_gap:
                    best_gap = gap; chosen = end
                elif cumulative_part_periods > economic_part_periods and gap > best_gap:
                    break
            plan.append((start + 1, sum(float(v) for v in d[start:chosen + 1])))
            start = chosen + 1
        return plan

    res=[]
    for sku,g in seasonal.groupby("sku"):
        g=g.sort_values("month"); row=items[items.sku==sku].iloc[0]; dem=g.forecast_units.astype(float).tolist()
        A=float(row.order_cost_egp); h=float(row.unit_cost_egp*holding/12)
        methods={"Wagner-Whitin":wagner_whitin(dem,A,h),"Silver-Meal":silver_meal(dem,A,h),"LUC":least_unit_cost(dem,A,h),"PPB":part_period_balancing(dem,A,h)}
        lead_days=float(row.lead_time_mean_days)
        for method,plan in methods.items():
            total_cost=plan_cost(dem,plan,A,h)
            for order_month,qty in plan:
                receipt_month=str(g.iloc[order_month-1]["month"])
                receipt_date=pd.to_datetime(receipt_month+"-01",errors="coerce")
                release_date=receipt_date-pd.to_timedelta(lead_days,unit="D") if pd.notna(receipt_date) else pd.NaT
                pack=max(1,int(row.pack_size) if pd.notna(row.pack_size) else 1)
                moq=max(1,int(row.min_order_qty) if pd.notna(row.min_order_qty) else 1)
                practical_qty=max(int(math.ceil(moq/pack)*pack),int(math.ceil(float(qty)/pack)*pack))
                release_status = "Missed release date" if pd.notna(release_date) and release_date.normalize() < pd.Timestamp.today().normalize() else "Upcoming release"
                res.append({"SKU":sku,"Method":method,"Planned receipt month":receipt_month,"Planned receipt date":receipt_date,"Order release date":release_date,"Release status":release_status,"Forecast lot qty":qty,"Practical MOQ/pack qty":practical_qty,"Order + holding cost (EGP)":total_cost,"Orders":len(plan)})
    seasonal_result=pd.DataFrame(res)
    st.dataframe(seasonal_result,width="stretch")
    if len(seasonal_result):
        method_totals=seasonal_result.drop_duplicates(["SKU", "Method"]).groupby("Method",as_index=False).agg(Total_relevant_cost_EGP=("Order + holding cost (EGP)","sum"),Seasonal_SKUs=("SKU","nunique"))
        st.subheader("Total relevant cost by method")
        st.dataframe(method_totals.sort_values("Total_relevant_cost_EGP"),hide_index=True,width="stretch")
        st.bar_chart(method_totals.set_index("Method")[["Total_relevant_cost_EGP"]])
        st.subheader("Recommended seasonal release schedule — Wagner–Whitin")
        ww_plan=seasonal_result[seasonal_result.Method=="Wagner-Whitin"].copy()
        st.dataframe(ww_plan[["SKU","Planned receipt month","Planned receipt date","Order release date","Release status","Forecast lot qty","Practical MOQ/pack qty"]],width="stretch")
with tabs[5]:
    st.subheader("Sunday purchase recommendation")
    snapshot_date=pd.to_datetime(status.snapshot_date,errors="coerce").max()
    today=pd.Timestamp.today().normalize()
    snapshot_age_days=(today-snapshot_date).days if pd.notna(snapshot_date) else None
    snapshot_is_stale=(snapshot_age_days is None) or snapshot_age_days>7
    if snapshot_is_stale:
        age_text="unknown" if snapshot_age_days is None else f"{snapshot_age_days} days old"
        snapshot_label="unavailable" if pd.isna(snapshot_date) else snapshot_date.strftime("%d %b %Y")
        st.error(f"Historical preview only — the inventory snapshot is {age_text} (snapshot: {snapshot_label}). Do not issue purchase orders from this page. Refresh Inventory_Status and Open_POs first.")
    else:
        st.success(f"Inventory snapshot is current for this review (snapshot: {snapshot_date:%d %b %Y}). Validate supplier and operational constraints before release.")
    orders=items[(items.order_qty_now>0)&(items.seasonal=="N")].copy().sort_values(["supplier_name","sku"])
    orders=orders.merge(sup[["supplier_id","supplier_name"]].drop_duplicates(),on="supplier_id",how="left",suffixes=("","_x"))
    regular_show=orders[["supplier_name","sku","description","inventory_position","reorder_point","order_up_to_level","order_qty_now","effective_unit_price","line_value","order_reason","order_now_shelf_life_flag","zero_demand_critical_flag","order_feasibility"]].rename(columns={"supplier_name":"Supplier","sku":"SKU","description":"Description","inventory_position":"Inventory Position","reorder_point":"Trigger s","order_up_to_level":"Order-up-to S","order_qty_now":"Order Qty","effective_unit_price":"Unit Price EGP","line_value":"Line Value EGP","order_reason":"Reason","order_now_shelf_life_flag":"Shelf-life review","zero_demand_critical_flag":"Critical zero-demand review","order_feasibility":"Order feasibility"})
    st.markdown("**Regular-item replenishment**")
    if snapshot_is_stale:
        st.caption("The following quantities are calculated from the dated snapshot and are for demonstration/analysis only, not current buying instructions.")
    if len(regular_show): st.dataframe(regular_show,width="stretch")
    else: st.success("No regular items currently below reorder point.")
    st.markdown("**Seasonal releases due by the next weekly review**")
    due_date=today+pd.to_timedelta(review*7,unit="D")
    seasonal_ww=seasonal_result[seasonal_result.Method=="Wagner-Whitin"].copy() if "seasonal_result" in locals() else pd.DataFrame()
    seasonal_due=pd.DataFrame()
    missed_seasonal=pd.DataFrame()
    if len(seasonal_ww):
        missed_seasonal=seasonal_ww[seasonal_ww["Order release date"].dt.normalize()<today].copy()
        seasonal_due=seasonal_ww[(seasonal_ww["Order release date"].dt.normalize()>=today)&(seasonal_ww["Order release date"].dt.normalize()<=due_date)].copy()
    if len(missed_seasonal):
        st.warning(f"{len(missed_seasonal)} seasonal planned release(s) have already passed their release date. They are excluded from the upcoming-release preview; do not backdate purchase orders.")
    if len(seasonal_due):
        # Net open purchase orders expected in the planned receipt month to avoid duplicate buys.
        po_dates=pos.copy(); po_dates["expected_receipt_date"]=pd.to_datetime(po_dates.expected_receipt_date,errors="coerce")
        po_dates["receipt_month"]=po_dates.expected_receipt_date.dt.to_period("M").astype(str)
        covered=po_dates.groupby(["sku","receipt_month"]).order_qty.sum().to_dict()
        adjusted=[]
        for _,sr in seasonal_due.iterrows():
            open_cover=float(covered.get((sr.SKU,str(sr["Planned receipt month"])),0))
            net=max(0.0,float(sr["Practical MOQ/pack qty"])-open_cover)
            master=items[items.sku==sr.SKU].iloc[0]
            pack=max(1,int(master.pack_size) if pd.notna(master.pack_size) else 1)
            moq=max(1,int(master.min_order_qty) if pd.notna(master.min_order_qty) else 1)
            qty=0 if net<=0 else max(int(math.ceil(moq/pack)*pack),int(math.ceil(net/pack)*pack))
            disc=discounts[(discounts.sku==sr.SKU)&(discounts.supplier_id==master.supplier_id)]
            eligible=disc[disc.min_qty<=qty]
            price=float(master.unit_cost_egp) if eligible.empty or qty==0 else float(eligible.sort_values("min_qty").iloc[-1].unit_price_egp)
            adjusted.append({"SKU":sr.SKU,"Supplier":master.supplier_name,"Receipt month":sr["Planned receipt month"],"Release date":sr["Order release date"],"Forecast lot qty":sr["Forecast lot qty"],"Open PO cover":open_cover,"Recommended order qty":qty,"Unit price EGP":price,"Line value EGP":qty*price,"Status":"Covered by open PO" if qty==0 else "Upcoming — verify after data refresh"})
        seasonal_due=pd.DataFrame(adjusted).sort_values(["Supplier","Release date","SKU"])
    if len(seasonal_due):
        if snapshot_is_stale:
            st.caption("Upcoming seasonal releases below are a schedule preview only; open-PO coverage cannot be treated as current while the inventory snapshot is stale.")
        st.dataframe(seasonal_due,width="stretch")
    else: st.info("No future seasonal planned releases fall due within the next review window.")
    combined=regular_show.copy()
    if len(seasonal_due):
        seasonal_export=seasonal_due[seasonal_due["Recommended order qty"]>0].rename(columns={"Supplier":"Supplier","SKU":"SKU","Recommended order qty":"Order Qty","Unit price EGP":"Unit Price EGP","Line value EGP":"Line Value EGP","Status":"Reason"})
        regular_export=regular_show.copy()
        seasonal_export=seasonal_export.reindex(columns=regular_export.columns)
        combined=pd.concat([regular_export,seasonal_export],ignore_index=True)
    if not snapshot_is_stale and (len(regular_show) or (len(seasonal_due) and (seasonal_due["Recommended order qty"]>0).any())):
        buff=io.BytesIO()
        with pd.ExcelWriter(buff,engine="openpyxl") as w:
            regular_show.to_excel(w,index=False,sheet_name="Regular Orders")
            if len(seasonal_due): seasonal_due.to_excel(w,index=False,sheet_name="Seasonal Releases")
        st.download_button("Download purchase recommendations (Excel)",buff.getvalue(),"NileCool_Sunday_Orders.xlsx")
    elif snapshot_is_stale:
        st.info("Excel purchase-order export is disabled because the inventory snapshot is stale. The calculations remain available for demonstration, but must not be used as current orders.")
    st.subheader("Item drill-down")
    sku=st.selectbox("Choose SKU",items.sku.tolist())
    st.json(items[items.sku==sku].iloc[0][["annual_units","annual_value","ABC","EOQ","recommended_Q","practical_Q_cost_impact","mu_week","sd_week","k","safety_stock","reorder_point","order_up_to_level","inventory_position","P2_target","expected_fill_rate","m3_model_note"]].to_dict())
with tabs[6]:
    st.subheader("Back-test status")
    st.warning("The included common-random-number replay is a diagnostic comparison, not a fully historical reconstruction. Both policies start from the same proxy opening stock (current_min); historical open POs at the replay start are unavailable, so the pipeline is initialized empty.")
    st.write("The 52-week replay uses weekly demand, one common supplier lead-time draw per SKU/week for both policies, and a one-week minimum receipt bucket. Demand not available from on-hand stock is treated as lost sales. Average inventory value is end-of-week on-hand value and excludes pipeline inventory.")
    st.info("An 8-replication class-specific calibration scenario is included in B_CLASS_SPECIFIC_CALIBRATION.md and B_CLASS_SPECIFIC_CALIBRATION.csv. The best tested candidate uses safety-stock multipliers A/B/C = 3/8/3 and practical-Q multipliers A/C = 1.13, B = 1.60. It estimates A/B/C fill rates of 99.52% / 96.19% / 96.62%, cycle stock EGP 6,997,523 (budget EGP 7,050,000), and 499.5 PO lines/year (capacity 500). This is a tight, unapproved scenario pending further validation; it is not silently applied to the live Sunday recommendations.")
    st.subheader("Capacity and inventory-budget trade-off")
    baseline_cycle=float(items.loc[regular_mask,"cycle_stock_value"].sum())
    tradeoff=pd.DataFrame([
        {"Scenario":"Current EOQ / discount baseline","Estimated PO lines/year":base_po_lines,"Cycle stock EGP":baseline_cycle,"Change vs baseline EGP":0.0,"PO capacity":po_capacity,"Cycle-stock budget EGP":float(params["warehouse_cycle_stock_budget_egp"]),"Evidence":"Analytical baseline"},
        {"Scenario":"Tested class-specific calibration candidate","Estimated PO lines/year":499.5,"Cycle stock EGP":6997523,"Change vs baseline EGP":6997523-baseline_cycle,"PO capacity":po_capacity,"Cycle-stock budget EGP":float(params["warehouse_cycle_stock_budget_egp"]),"Evidence":"8-replication diagnostic; not approved"},
    ])
    st.dataframe(tradeoff,hide_index=True,width="stretch")
    st.write("Use the exported summary and class-level CSVs in the project folder. Sensitivity to common opening stock (current_min vs current_max) is reported separately. These assumptions must be disclosed in the report; do not describe the replay as a measured ERP back-test.")
    st.write(f"EOQ-based estimated regular-item PO lines: {base_po_lines:,.0f}; annual capacity target: {po_capacity:,.0f}. The (R,s,S) simulation measures actual order events separately; any capacity gap should be handled as a management trade-off, not hidden by automatic lot-size inflation.")

st.caption("Prototype calculations are decision-support estimates. Validate edge cases, supplier price-break interpretation, shelf-life feasibility and seasonal receipt/release timing before operational use.")
