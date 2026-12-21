"""Independent Pandas calculation from raw CSVs. Compare all 12 SQL answers."""

import pandas as pd, numpy as np, json, re
from pathlib import Path

o = pd.read_csv("raw/orders.csv")
utc = o.created_at.str.endswith("Z")
t = pd.to_datetime(o.created_at, format="mixed", utc=True).dt.tz_localize(None)
o["local"] = t + pd.to_timedelta(utc.astype(int) * 330, unit="m")
print(
    "band changes",
    ((t.dt.hour < 4) != (o.local.dt.hour < 4)).sum(),
    "launch changes",
    ((t < "2026-09-28") != (o.local < "2026-09-28")).sum(),
)
d = o.drop_duplicates("order_id", keep="last")
d = d[~d.is_test].set_index("order_id")
refund = -d.loc[d.status == "REFUNDED", "gmv"].rename(
    index=lambda x: x.removesuffix("-R")
)
f = d.loc[d.status == "DELIVERED"].copy()
f["refund"] = refund.reindex(f.index, fill_value=0)
a = pd.read_csv("raw/experiment_assignment.csv").set_index("customer_id")
s = pd.read_csv("raw/stores.csv").set_index("store_id")
p = f[f.local >= "2026-09-28"].copy()
p.city = p.store_id.map(s.city)
p["night"] = p.local.dt.hour < 4
k = json.loads(Path("raw/cost_sheet.json").read_text())
p["var"] = (
    (p.gmv - p.discount) * k["gross_margin_on_goods"]
    + p.delivery_fee
    - p.local.dt.hour.map(
        pd.read_csv("raw/cost_rider_by_hour.csv").set_index("hour").rider_cost_per_order
    )
    - k["packaging_cost_per_order"]
)
n = p[p.night]
fixed = (
    s.groupby("city").night_enabled.sum()
    * 56
    * k["night_store_cost_per_store_per_night_inr"]
)
city = (n.groupby("city")["var"].sum() - fixed) / n.city.value_counts()
g = p.groupby("night")
counts = n.customer_id.value_counts()
freq = counts.reindex(a.index, fill_value=0).groupby(a.experiment_group).mean()
net = (p.gmv - p.refund).groupby(p.city).sum().sort_values(ascending=False)
expected = [
    [len(f)],
    sum(([i, x] for i, x in enumerate(net, 1)), []),
    [100 * p.night.mean()],
    g.gmv.mean(),
    100 * (p.delivered_minutes <= p.promised_minutes).groupby(p.night).mean(),
    [p.loc[~p.night, "var"].mean(), (n["var"].sum() - fixed.sum()) / len(n)],
    [city.min()],
    [100 * (counts >= 2).mean()],
    100 * g.refund.sum() / g.gmv.sum(),
    [len(o) - o.order_id.nunique()],
    [utc.sum()],
    [freq.free_delivery, freq.control, 100 * (freq.free_delivery / freq.control - 1)],
]
answers = pd.read_csv("out/answers.csv")
assert len(answers) == 12 and city.idxmin() in answers.Answer[6]
for i, values in enumerate(expected):
    ans = answers.Answer[i].replace(",", "")
    if i == 1:
        assert re.findall("[A-Za-z]+", ans.split("\n", 1)[1]) == list(net.index)
    np.testing.assert_allclose(
        [float(x) for x in re.findall(r"-?\d+\.?\d*", ans)], values, rtol=0, atol=1e-6
    )
public = pd.read_parquet("out/orders.parquet")
assert len(public) == len(p)
np.testing.assert_allclose(public.cm.sum(), p["var"].sum() - fixed.sum())
print(
    "12 answers and dashboard total agree",
    len(p),
    n["var"].sum() - fixed.sum(),
    n["var"].mean(),
    n.refund.sum(),
    n.gmv.sum(),
    n.discount.sum(),
    n.delivery_fee.sum(),
    (counts >= 2).sum(),
)
print(
    "missing promo",
    f.promo_code.isna().sum(),
    "city changed after dedup",
    sum(f.city != f.store_id.map(s.city)),
)
