"""Run from the repository root. Raw files stay local."""

import hashlib, zipfile, urllib.request
from pathlib import Path
import duckdb, pandas as pd, numpy as np
from scipy import stats

out = Path("out")
out.mkdir(exist_ok=True)
if not Path("raw/orders.csv").exists():
    url = "https://d2ufls9ug2ki79.cloudfront.net/uploaded/1797833337810-zippto_night_owl_v1.1.zip"
    urllib.request.urlretrieve(url, "dataset.zip")
    assert (
        hashlib.sha256(Path("dataset.zip").read_bytes()).hexdigest()
        == "51695f151f550dbf3268389acac242c2fae7973002977125c353b34df342946e"
    )
    zipfile.ZipFile("dataset.zip").extractall("raw")
db = duckdb.connect()
db.execute(Path("data_cleaning/clean.sql").read_text())


def query(sql):
    return db.sql(sql).df()


def save(frame, name):
    frame.to_csv(out / (name + ".csv"), index=False, float_format="%.16g")


answers = []
# The numbered SQL files are the single source for the dashboard answer table.
questions = sorted(Path("sql").glob("[0-9][0-9]_*.sql"))
if [q.name[:2] for q in questions] != [f"{i:02}" for i in range(1, 13)]:
    raise ValueError("Expected exactly one SQL file for each question 01 to 12")
for question in questions:
    lines = question.read_text(encoding="utf-8").splitlines()
    title = lines[0].removeprefix("-- ")
    sql = "\n".join(line for line in lines if not line.lstrip().startswith("--")).strip()
    result = query(sql)
    answers.append([title, result.to_string(index=False, float_format=lambda x: f"{x:,.6f}"), sql])
save(pd.DataFrame(answers, columns=["Question", "Answer", "SQL"]), "answers")


def scalar(sql):
    return db.sql(sql).fetchall()[0][0]


assert (
    scalar(
        "select count(*) from (select order_id from src group by 1 having min(ist)<>max(ist) or count(distinct (customer_id,store_id,rider_id,status,gmv,discount,delivery_fee,is_test,delivered_minutes,promised_minutes,promo_code))>1)"
    )
    == 0
)
assert (
    scalar(
        "select count(*) from src where canonical is null or (source_system='legacy_pos')<>ends_with(created_at,'Z')"
    )
    == 0
)
assert (
    scalar("select count(*) from assignments")
    == scalar("select count(distinct customer_id) from assignments")
    == 42000
)
assert (
    scalar("select count(*) from assignments where assigned_at<>date '2026-09-28'") == 0
)
assert (
    scalar(
        "select count(*) from facts where on_time is null or arm is null or cm is null or refund>gmv or (band='Night' and not night_enabled)"
    )
    == 0
)
assert scalar("select count(*) from facts where refund>0") == scalar(
    "select count(*) from events where status='REFUNDED'"
)
assert (
    abs(scalar("select sum(fixed) from post") - scalar("select sum(cost) from nights"))
    < 0.001
)
assert (
    scalar(
        "select count(*) from facts f join 'raw/riders.csv' r using(rider_id) join 'raw/customers.csv' c using(customer_id) where f.city=r.city and f.city=c.city"
    )
    == 316981
)
save(
    query(
        "select city,canonical as mapped,count(*) as raw_rows from src group by all order by 2,1"
    ),
    "cities",
)
save(
    query(
        "select city,band,count(*) orders, sum(gmv) gmv,sum(refund) refunds,sum(discount) discounts,sum(delivery_fee) fees,round(sum(revenue),4) revenue,sum(rider) riders,sum(pack) packaging,round(sum(fixed),2) overhead,round(sum(cm),4) contribution,avg(cm) per_order from post group by all order by band,city"
    ),
    "economics",
)
save(query("select city,store_id,dt,n,cost from nights order by dt,store_id"), "shifts")
db.execute(
    """copy (select dense_rank() over(order by customer_id)::int as buyer,city,store_id,dt,hr,wk,band,arm,gmv,refund,discount,delivery_fee,on_time,revenue,rider,pack,fixed,cm from post order by wk,city,band) to 'out/orders.parquet' (format parquet,compression zstd)"""
)
# Every assigned customer contributes one row, even when they never ordered.
u = query("""select a.customer_id,experiment_group arm,c.city,
count(*) filter(wk<=0) pre,count(*) filter(wk>0 and band='Day') daytime,
coalesce(sum(gmv) filter(wk<=0),0) prior_gmv,
count(*) filter(wk>0 and band='Night') n,
coalesce(sum(gmv) filter(wk>0 and band='Night'),0) sales,
coalesce(sum(cm) filter(wk>0 and band='Night'),0) margin,
coalesce(sum(revenue-rider-pack) filter(wk>0 and band='Night'),0) variable,
coalesce(sum(revenue-rider-pack) filter(wk>0),0) total
from assignments a join 'raw/customers.csv' c using(customer_id)
left join facts f using(customer_id) group by 1,2,3""")
assert len(u) == 42000
u["conversion"] = 100 * (u.n > 0)
u["change"] = u.daytime - u.pre
free = u.arm.eq("free_delivery")
rows = []


def effect(label, values, den=None):
    # Delta method for a ratio of totals, clustered by randomized user.
    estimates = []
    variances = []
    for mask in [free, ~free]:
        x = values[mask].astype(float)
        y = den[mask].astype(float) if den is not None else np.ones(len(x))
        est = x.mean() / y.mean()
        estimates.append(est)
        variances.append(((x - est * y) / y.mean()).var(ddof=1) / len(x))
    diff = estimates[0] - estimates[1]
    se = np.sqrt(sum(variances))
    rows.append(
        [
            label,
            *estimates,
            diff,
            diff - 1.96 * se,
            diff + 1.96 * se,
            2 * stats.norm.sf(abs(diff / se)),
        ]
    )


columns = ["Metric", "Free", "Control", "Delta", "Low", "High", "p"]
for label, key in [
    ("Prior orders", "pre"),
    ("Prior GMV", "prior_gmv"),
    ("Conversion (%)", "conversion"),
    ("Night orders/user", "n"),
    ("AOV", "sales"),
    ("CM/order", "margin"),
    ("CM/user", "margin"),
    ("Variable CM/user", "variable"),
    ("Day orders/user", "daytime"),
    ("All variable CM/user", "total"),
]:
    effect(label, u[key], u.n if label in ["AOV", "CM/order"] else None)
save(pd.DataFrame(rows, columns=columns), "effects")
balance = pd.crosstab(u.city, u.arm)
save(balance.reset_index(), "balance")
print(
    "SRM, city p",
    stats.chisquare(balance.sum()).pvalue,
    stats.chi2_contingency(balance).pvalue,
)
save(
    u.groupby(u.n.gt(0).map({True: "Night buyer", False: "No night"}).rename("Cohort"))
    .agg(
        users=("n", "size"),
        before=("pre", "mean"),
        after=("daytime", "mean"),
        change=("change", "mean"),
    )
    .reset_index(),
    "spillover",
)
weekly = (
    query("select customer_id,wk,count(*) n from post where band='Night' group by all")
    .pivot(index="customer_id", columns="wk", values="n")
    .reindex(u.customer_id)
    .fillna(0)
    .reset_index(drop=True)
)
rows = []
for w in weekly:
    effect(f"W{w}", weekly[w])
effect(
    "Last 4 minus first 4",
    weekly.iloc[:, 4:].mean(axis=1) - weekly.iloc[:, :4].mean(axis=1),
)
save(pd.DataFrame(rows, columns=columns), "weeks")
# Forecast each horizon from a trailing four-week mean. Validate against last week.
y = weekly.sum().to_numpy()
back = []
for origin in range(4, 8):
    for h, actual in enumerate(y[origin : origin + 4], 1):
        back.append([origin, h, actual, y[origin - 1], y[origin - 4 : origin].mean()])
b = pd.DataFrame(back, columns=["origin", "horizon", "actual", "last", "mean4"])
save(b, "backtest")
errors = b[["last", "mean4"]].sub(b.actual, axis=0).abs().sum() / b.actual.sum()
print(errors)
best = errors.idxmin()
pred = y[-1] if best == "last" else y[-4:].mean()
save(
    pd.DataFrame(
        {
            "Monday": pd.date_range("2026-11-23", periods=4, freq="7D"),
            "orders": pred,
            "method": best,
        }
    ),
    "forecast",
)

# A log ratio keeps the interval positive before mapping back to lift.
rates = [u.loc[m, "n"] for m in (free, ~free)]
ratio = rates[0].mean() / rates[1].mean()
log_se = np.sqrt(sum(x.var(ddof=1) / (len(x) * x.mean() ** 2) for x in rates))
save(
    pd.DataFrame(
        [100 * (ratio * np.exp(np.array([0, -1.96, 1.96]) * log_se) - 1)],
        columns=["Lift %", "Lower 95%", "Upper 95%"],
    ),
    "lift",
)
