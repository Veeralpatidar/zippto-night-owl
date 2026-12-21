"""Natural language to a small, auditable set of aggregate queries."""

import re
import duckdb

metrics = {
    "orders": "count(*)",
    "gmv": "sum(gmv)",
    "net gmv": "sum(gmv-refund)",
    "aov": "avg(gmv)",
    "margin": "avg(cm)",
    "total margin": "sum(cm)",
    "refund rate": "100*sum(refund)/sum(gmv)",
    "on time": "100*avg(on_time::int)",
    "repeat": "100*avg((visits>=2)::int)",
}


def ask(question, data):
    q = (
        question.lower()
        .replace("-", " ")
        .replace("average order value", "aov")
        .replace("profit", "margin")
        .replace("on time delivery", "on time")
        .replace("order count", "orders")
        .replace("hour band", "band")
        .replace("experiment group", "arm")
        .replace("group", "arm")
    )
    if re.search(
        r"\b(forecast|tomorrow|why|next|predict|conversion|lift|significant|per user|median|yesterday|before|after|last|first)\b",
        q,
    ):
        raise ValueError(
            "Use the study pages for inference or forecasts. Ask for a single observed KPI here."
        )
    key = next(
        (
            k
            for k in sorted(metrics, key=len, reverse=True)
            if re.search(r"\b" + k + r"\b", q)
        ),
        None,
    )
    if not key:
        raise ValueError("Try “night margin by city” or “day AOV by week”.")
    dim = next(
        (
            v
            for k, v in [
                ("city", "city"),
                ("week", "wk"),
                ("store", "store_id"),
                ("band", "band"),
                ("arm", "arm"),
                ("hour", "hr"),
            ]
            if "by " + k in q or "which " + k in q
        ),
        None,
    )
    filters = []
    for col, options in [
        ("city", ["Bengaluru", "Hyderabad", "Gurugram", "Mumbai"]),
        ("band", ["Night", "Day"]),
        ("arm", ["control", "free_delivery"]),
    ]:
        hits = [
            x
            for x in options
            if re.search(r"\b" + x.lower().replace("_delivery", "") + r"\b", q)
        ]
        if len(hits) == 1:
            filters.append(f"{col}='{hits[0]}'")
        if len(hits) > 1 and not dim:
            dim = col
    week = re.search(r"week\s*(\d+)", q)
    if week:
        filters.append("wk=" + str(int(week[1])))
    where = " and ".join(filters) or "true"
    prefix = (dim + ", ") if dim else ""
    source = "data where " + where
    if key == "repeat":
        source = f"(select {prefix}buyer,count(*) visits from {source} group by all)"
    sql = f"select {prefix}{metrics[key]} as result from {source} group by all"
    if dim:
        sql += " order by " + (
            "result asc"
            if "lowest" in q or "worst" in q
            else "1" if dim in ("wk", "hr") else "result desc"
        )
    with duckdb.connect() as db:
        db.register("data", data)
        return key, db.sql(sql).df(), sql
