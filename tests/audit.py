"""Independent full-population audit of the v1.1 snapshot. Run after analysis/build.py."""

from pathlib import Path
import pandas as pd, numpy as np, duckdb, json
from scipy.stats import norm


def read(name):
    return pd.read_csv("raw/" + name + ".csv", keep_default_na=False)


o = read("orders")
assert len(o) == 340249
for file, key in [
    ("customers", "customer_id"),
    ("stores", "store_id"),
    ("riders", "rider_id"),
    ("experiment_assignment", "customer_id"),
    ("cost_rider_by_hour", "hour"),
]:
    table = read(file).set_index(key, verify_integrity=True)
    if key == "customer_id":
        assert (~o[key].isin(table.index)).eq(o.is_test).all()
    elif key != "hour":
        assert o[key].isin(table.index).all()
    else:
        assert set(table.index) == set(range(24))
    if "city" in table:
        clean = (
            o.city.str.strip()
            .str.title()
            .replace(
                {
                    "Blr": "Bengaluru",
                    "Bangalore": "Bengaluru",
                    "Gurgaon": "Gurugram",
                    "Bombay": "Mumbai",
                    "Hyd": "Hyderabad",
                }
            )
        )
        assert (
            clean.eq(o[key].map(table.city)) | (o.is_test & (key == "customer_id"))
        ).all()
a = read("experiment_assignment").set_index("customer_id")
assert set(a.index) == set(read("customers").customer_id)
assert set(a.assigned_at) == {"2026-09-28"}
utc = o.created_at.str.endswith("Z")
assert utc.eq(o.source_system == "legacy_pos").all()
ts = pd.to_datetime(o.created_at, utc=True, format="mixed")
o["ist"] = (
    ts.dt.tz_convert("Asia/Kolkata")
    .dt.tz_localize(None)
    .where(utc, ts.dt.tz_localize(None))
)
o.city = clean
assert (
    o.drop(columns=["source_system", "created_at"]).drop_duplicates().order_id.is_unique
)
assert o.order_id.str.endswith("-R").eq(o.status.eq("REFUNDED")).all()
assert o.gmv.lt(0).eq(o.status.eq("REFUNDED")).all()
assert o.is_test.eq(o.gmv.eq(1)).all()
assert o.delivered_minutes.eq("").eq(o.status.ne("DELIVERED")).all()
assert (o.is_test & (o.discount > o.gmv)).sum() == (o.discount > o.gmv).where(
    o.status != "REFUNDED", False
).sum()
d = o[~o.is_test].drop_duplicates("order_id").set_index("order_id")
r = d[d.status == "REFUNDED"].rename(index=lambda x: x[:-2])
f = d[d.status == "DELIVERED"].copy()
assert (r.ist >= f.loc[r.index].ist).all()
assert (
    (
        r[["customer_id", "store_id", "rider_id"]]
        == f.loc[r.index, ["customer_id", "store_id", "rider_id"]]
    )
    .all()
    .all()
)
assert f.promo_code.eq("").eq(f.discount == 0).all()
assert f.ist.between("2026-08-03", "2026-11-22 23:59:59").all()
assert (
    f.ist
    >= pd.to_datetime(
        f.customer_id.map(read("customers").set_index("customer_id").signup_date)
    )
).all()
f["refund"] = -r.gmv.reindex(f.index, fill_value=0)
assert f.refund.between(0, f.gmv).all()
f["arm"] = f.customer_id.map(a.experiment_group)
f["on_time"] = f.delivered_minutes.astype(float) <= f.promised_minutes
f["dt"] = f.ist.dt.normalize()
f["hr"] = f.ist.dt.hour
f["wk"] = 1 + (f.dt - pd.Timestamp("2026-09-28")).dt.days // 7
f["band"] = np.where(f.hr.between(0, 3), "Night", "Day")
assert (f.query("wk<=0").band == "Day").all()
p = f.query("wk>0").copy()
p["buyer"] = p.customer_id.rank(method="dense").astype(int)
night = p.band.eq("Night")
assert (
    p.delivery_fee == np.where(night, np.where(p.arm == "control", 25, 0), 15)
).all()
# Integer hundredths of paise, so the 22 percent rule does not round early.
p["revenue"] = (
    (p.gmv * 100).round().astype("int64") - (p.discount * 100).round().astype("int64")
) * 22 / 10000 + p.delivery_fee
p["rider"] = np.select([night, p.hr.between(6, 21)], [58, 34], 42)
p["pack"] = 7
p["fixed"] = 0.0
p.loc[night, "fixed"] = 2300 / p[night].groupby(["store_id", "dt"]).buyer.transform(
    "size"
)
p["cm"] = p.revenue - p.rider - p.pack - p.fixed
public = pd.read_parquet("out/orders.parquet")
for key in ["gmv", "discount", "refund", "delivery_fee"]:
    public[key] = public[key].astype(float)
public.dt = pd.to_datetime(public.dt)


def compare(x, y, keys):
    pd.testing.assert_frame_equal(
        x.sort_values(keys).reset_index(drop=True),
        y.sort_values(keys).reset_index(drop=True),
        check_dtype=False,
        atol=1e-8,
        rtol=0,
    )


compare(p[public.columns], public, list(public.columns))
# Compare every cleaned record by key, including all pre-launch deliveries.
db = duckdb.connect()
db.execute(Path("data_cleaning/clean.sql").read_text())
check = db.sql(
    "select order_id,customer_id,rider_id,store_id,city,ist,wk,band,arm,on_time,gmv,refund,discount,delivery_fee from facts"
).df()
compare(f.reset_index()[check.columns], check, ["order_id"])
s = pd.read_csv("out/shifts.csv", parse_dates=["dt"])
assert len(s) == 896 and s.n.min() == 10 and s.n.max() == 66 and s.cost.sum() == 2060800
assert np.allclose(p[night].groupby(["store_id", "dt"]).fixed.sum(), 2300)


# Recompute all reported intervals from independent user aggregates and covariance.
def users(frame, col=None):
    g = frame.groupby("customer_id")
    return (g.size() if col is None else g[col].sum()).reindex(a.index, fill_value=0)


n = p[night]
prior = f[f.wk <= 0]
cnt = users(n)


def check_effect(row, x, y=None):
    mean = []
    var = []
    for group in ["free_delivery", "control"]:
        mask = a.experiment_group == group
        z = x[mask].to_numpy(dtype=float)
        if y is None:
            mean.append(z.mean())
            var.append(z.var(ddof=1) / len(z))
        else:
            den = y[mask].to_numpy(dtype=float)
            ratio = z.sum() / den.sum()
            grad = np.array([1, -ratio]) / den.mean()
            mean.append(ratio)
            var.append(grad @ np.cov(z, den) @ grad / len(z))
    delta = mean[0] - mean[1]
    se = np.sqrt(sum(var))
    np.testing.assert_allclose(
        row.iloc[1:].astype(float),
        [
            *mean,
            delta,
            delta - 1.96 * se,
            delta + 1.96 * se,
            2 * norm.sf(abs(delta / se)),
        ],
        rtol=1e-7,
        atol=1e-12,
    )


for row, (x, y) in zip(
    pd.read_csv("out/effects.csv").iterrows(),
    [
        (users(prior), None),
        (users(prior, "gmv"), None),
        (100 * (cnt > 0), None),
        (cnt, None),
        (users(n, "gmv"), cnt),
        (users(n, "cm"), cnt),
        (users(n, "cm"), None),
        (users(n.assign(v=n.cm + n.fixed), "v"), None),
        (users(p[~night]), None),
        (users(p.assign(v=p.cm + p.fixed), "v"), None),
    ],
    strict=True,
):
    check_effect(row[1], x, y)
weeks = pd.read_csv("out/weeks.csv")
for i in range(8):
    check_effect(weeks.iloc[i], users(n[n.wk == i + 1]))
check_effect(weeks.iloc[8], (users(n[n.wk > 4]) - users(n[n.wk <= 4])) / 4)
print(
    "Verified all raw records, delivery keys, dashboard rows, store charges and 19 interval estimates."
)
print("Raw tests with discount exceeding GMV", sum(o.is_test & (o.discount > o.gmv)))
print(
    "All night sales, refunds and variable contribution",
    n.gmv.sum(),
    n.refund.sum(),
    (n.cm + n.fixed).sum(),
)
print(p.groupby(["city", "band"]).gmv.sum())
econ = pd.read_csv("out/economics.csv").set_index(["city", "band"])
group = p.groupby(["city", "band"])
for akey, bkey in [
    ("gmv", "gmv"),
    ("refunds", "refund"),
    ("fees", "delivery_fee"),
    ("discounts", "discount"),
    ("revenue", "revenue"),
    ("riders", "rider"),
    ("packaging", "pack"),
    ("overhead", "fixed"),
    ("contribution", "cm"),
]:
    np.testing.assert_allclose(
        econ[akey].sort_index(), group[bkey].sum(), atol=1e-7, rtol=0
    )
for row in pd.read_csv("out/backtest.csv").itertuples():
    totals = n.groupby("wk").size()
    assert (
        row.actual == totals[row.origin + row.horizon]
        and row.last == totals[row.origin]
        and row.mean4 == totals.loc[row.origin - 3 : row.origin].mean()
    )
assert pd.read_csv("out/forecast.csv").orders.sum() == 4 * totals[8] == 14152
# Recreate every filter combination from independent raw rows.
from itertools import combinations

keys = ["city", "band", "wk", "arm"]
count = 0
for k in range(1, 5):
    for by in combinations(keys, k):

        def summary(frame):
            g = frame.groupby(list(by))
            result = g.agg(
                orders=("cm", "size"),
                gmv=("gmv", "sum"),
                aov=("gmv", "mean"),
                cm=("cm", "mean"),
                on_time=("on_time", "mean"),
            )
            result["repeat"] = (
                frame.groupby([*by, "buyer"])
                .size()
                .ge(2)
                .groupby(level=list(range(k)))
                .mean()
            )
            return result

        ex = summary(p)
        pd.testing.assert_frame_equal(
            ex,
            summary(public),
            check_dtype=False,
            check_index_type=False,
            rtol=1e-12,
            atol=1e-7,
        )
        count += len(ex)
assert count == 404
print(
    count,
    "non-default filter combinations passed, plus all eight city/band bridges and rolling forecasts.",
)

# A counterfactual empty shift must leave total scheduled cost unchanged.
# Only the in-memory test database is altered.
assert db.sql("select count(*) from nights where n=0").fetchall() == [(0,)]
db.execute(
    "delete from base where band='Night' and store_id='SBEN00' and dt=date '2026-09-28'"
)
db.execute("drop view post; drop table facts; drop table nights")
db.execute(
    "create table nights as"
    + Path("data_cleaning/clean.sql").read_text().split("create table nights as", 1)[1]
)
assert db.sql("select sum(cost),sum(n=0) from nights").fetchall() == [(2060800, 1)]
assert abs(db.sql("select sum(fixed) from post").fetchall()[0][0] - 2060800) < 1e-6
print("Simulated one empty shift. The full 896 shifts remained charged.")
