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
    q = question.lower().replace("free_delivery", "free delivery").replace("-", " ")
    for phrase, word in [
        ("average order value", "aov"),
        ("on time delivery", "on time"),
        ("order count", "orders"),
        ("hour band", "band"),
        ("experiment group", "arm"),
        ("group", "arm"),
        ("contribution margin", "margin"),
        ("margin per order", "margin"),
        ("profit", "margin"),
        ("free delivery", "free"),
        ("repeat rate", "repeat"),
        ("bangalore", "bengaluru"),
        ("bombay", "mumbai"),
        ("gurgaon", "gurugram"),
        ("late night", "night"),
        ("net sales", "net gmv"),
        ("gross gmv", "gmv"),
    ]:
        q = q.replace(phrase, word)
    q = re.sub(r"[?,.%]", " ", q)
    q = " ".join(q.split())
    error = "Try one metric and one grouping, such as ‘night margin by city’. Use weeks 1–8 and the four supported cities."
    if re.search(r"\b(share|percent|percentage)\b", q) and not re.search(
        r"\b(on time|refund rate|repeat)\b", q
    ):
        raise ValueError(error)
    keys = []
    for key in sorted(metrics, key=len, reverse=True):
        q, num = re.subn(r"\b" + key + r"\b", " ", q)
        if num:
            keys.append(key)
    if len(keys) != 1:
        raise ValueError(error)
    key = keys[0]
    dimensions = {
        "city": "city",
        "week": "wk",
        "store": "store_id",
        "band": "band",
        "arm": "arm",
        "hour": "hr",
        "day": "dt",
    }
    dims = re.findall(r"\b(?:by|which|per) (city|week|store|band|arm|hour|day)\b", q)
    if len(dims) > 1:
        raise ValueError(error)
    dim = dimensions[dims[0]] if dims else None
    q = re.sub(r"\b(?:by|which|per) (city|week|store|band|arm|hour|day)\b", " ", q)
    filters = []
    for col, options in [
        ("city", ["Bengaluru", "Hyderabad", "Gurugram", "Mumbai"]),
        ("band", ["Night", "Day"]),
        ("arm", ["control", "free_delivery"]),
    ]:
        hits = []
        for x in options:
            q, num = re.subn(r"\b" + x.lower().replace("_delivery", "") + r"\b", " ", q)
            if num:
                hits.append(x)
        if hits:
            if len(hits) > 1 and not dim:
                dim = col
            filters.append(col + " in (" + ",".join(repr(x) for x in hits) + ")")
    for noun, col, lo, hi in [("week", "wk", 1, 8), ("hour", "hr", 0, 23)]:
        values = re.findall(r"\b" + noun + r" *(\d+)\b", q)
        if values:
            if len(values) != 1 or not lo <= int(values[0]) <= hi:
                raise ValueError(error)
            filters.append(col + "=" + str(int(values[0])))
            q = re.sub(r"\b" + noun + r" *\d+\b", " ", q)
    if set(q.split()) - set(
        "what was is were are how many much show me tell the a an in for during of at and vs versus with since launch lowest highest worst best had has did compare please to rate".split()
    ):
        raise ValueError(error)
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
            else "1" if dim in ("wk", "hr", "dt") else "result desc"
        )
    with duckdb.connect() as db:
        db.register("data", data)
        return key, db.sql(sql).df(), sql
