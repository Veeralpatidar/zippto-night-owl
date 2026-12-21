from pathlib import Path
import streamlit as st, pandas as pd, plotly.express as px
from dashboard.chat import ask

st.set_page_config(page_title="Zippto | Night Owl", layout="wide")
st.markdown(
    """<style>[data-testid="stMetric"]{background:white;border:1px solid #dbe5ea;border-radius:14px;padding:14px} [data-testid="stMetricValue"]{font-size:1.65rem} .block-container{padding-top:2.5rem}</style>""",
    unsafe_allow_html=True,
)


@st.cache_data
def load():
    return pd.read_parquet("out/orders.parquet").astype(
        {k: float for k in ["gmv", "refund", "discount", "delivery_fee"]}
    )


def read(name):
    return pd.read_csv("out/" + name + ".csv")


def table(x):
    st.dataframe(x, hide_index=True, width="stretch")


def chart(fig):
    fig.update_layout(
        height=330,
        margin=dict(t=15, b=20, l=10, r=10),
        legend=dict(orientation="h", title=None),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
    )
    st.plotly_chart(fig, width="stretch")


colors = {"Night": "#433E91", "Day": "#008578"}
st.sidebar.title("Zippto / Night Owl")
st.sidebar.caption("28 SEP – 22 NOV 2026   ·   IST")
page = st.sidebar.radio(
    "Explore",
    [
        "Performance",
        "Unit economics",
        "Experiment",
        "Demand & habits",
        "Quality & SQL",
        "Ask the data",
    ],
)
data = load()
if page in ["Performance", "Unit economics", "Ask the data"]:
    st.sidebar.divider()
    for name, col in [
        ("City", "city"),
        ("Hour band", "band"),
        ("Week since launch", "wk"),
        ("Experiment group", "arm"),
    ]:
        choice = st.sidebar.selectbox(
            name, ["All"] + sorted(data[col].unique().tolist())
        )
        if choice != "All":
            data = data[data[col] == choice]
    st.sidebar.caption(
        "Filters apply to performance, economics and chat. Study pages use the full sample."
    )
    if data.empty:
        st.warning("No matching orders. Clear a filter.")
        st.stop()
else:
    st.sidebar.info("Full study population · fixed scope")
st.sidebar.subheader("Download reports")
for file, label in [
    ("reports/Quick_Read.pdf", "Quick read · 3 pages"),
    ("Report.pdf", "Full report & SQL · 13 pages"),
    ("reports/CFO.pdf", "CFO memo · 1 page"),
]:
    if Path(file).exists():
        st.sidebar.download_button(
            label, Path(file).read_bytes(), Path(file).name, mime="application/pdf"
        )
st.title(page)
if page == "Performance":
    with st.expander("Why night orders lost ₹21.52 each", expanded=len(data) == 173726):
        st.write(
            "Across all four cities, each night order left ₹48.71 after riders and packaging. Keeping stores open cost ₹70.23 per order. Over eight weeks, the loss reached ₹6.32 lakh."
        )
        st.write(
            "Free delivery raised orders per user by 14.85%, but the gap faded by week eight. Bring back the ₹25 fee and test fewer overnight shifts before expanding."
        )
        st.caption(
            "Full study · 28 September to 22 November 2026. Filters apply to the figures below."
        )
    st.caption(
        "Delivered orders since launch · Repeat means at least two purchases inside the selection."
    )
    metrics = [
        ("Orders", f"{len(data):,}"),
        ("Gross GMV", f"₹{data.gmv.sum():,.2f}"),
        ("AOV", f"₹{data.gmv.mean():,.2f}"),
        ("Margin / order", f"₹{data.cm.mean():,.2f}"),
        ("Repeat buyers", f"{(data.buyer.value_counts()>=2).mean():.2%}"),
        ("On time", f"{data.on_time.mean():.2%}"),
    ]
    for c, (name, value) in zip(st.columns(3) + st.columns(3), metrics):
        c.metric(name, value)
    left, right = st.columns(2)
    with left:
        st.subheader("Weekly orders")
        chart(
            px.line(
                data.groupby(["wk", "band"]).size().reset_index(name="Orders"),
                x="wk",
                y="Orders",
                color="band",
                markers=True,
                color_discrete_map=colors,
                labels={"wk": "Launch week"},
            )
        )
    with right:
        st.subheader("Contribution by city")
        chart(
            px.bar(
                data.groupby(["city", "band"]).cm.mean().reset_index(),
                x="city",
                y="cm",
                color="band",
                barmode="group",
                color_discrete_map=colors,
                labels={"cm": "₹ / order", "city": ""},
            )
        )
    st.subheader("Store drill-down")
    store = st.selectbox("Store", ["All"] + sorted(data.store_id.unique()))
    d = data if store == "All" else data[data.store_id == store]
    detail = (
        d.groupby(["city", "store_id", "dt", "hr"])
        .agg(
            orders=("buyer", "size"),
            GMV=("gmv", "sum"),
            AOV=("gmv", "mean"),
            margin_per_order=("cm", "mean"),
            on_time_pct=("on_time", "mean"),
        )
        .reset_index()
    )
    detail["on_time_pct"] *= 100
    table(detail)
    st.download_button("Export hourly detail", detail.to_csv(index=False), "detail.csv")
elif page == "Unit economics":
    st.write(
        "The cost sheet credits 22% of discounted goods plus fees. Refunds reduce net GMV. Store costs are allocated before filtering."
    )
    bridge = pd.Series(
        {
            "Goods share": 0.22 * data.gmv.mean(),
            "Discount effect": -0.22 * data.discount.mean(),
            "Fees": data.delivery_fee.mean(),
            "Rider": -data.rider.mean(),
            "Packaging": -data.pack.mean(),
            "Store": -data.fixed.mean(),
            "Contribution": data.cm.mean(),
        }
    )
    import plotly.graph_objects as go

    chart(
        go.Figure(
            go.Waterfall(
                x=bridge.index,
                y=bridge.values,
                measure=["relative"] * 6 + ["total"],
                text=[f"₹{v:.2f}" for v in bridge],
                textposition="auto",
            )
        )
    )
    st.metric("Contribution per selected order", f"₹{data.cm.mean():,.2f}")
    st.caption(
        "Night contribution is negative in all four cities over the full eight weeks. The table below reflects your filters."
    )
    st.subheader("INR per order")
    table(
        data.groupby(["city", "band"])[
            [
                "gmv",
                "refund",
                "discount",
                "delivery_fee",
                "revenue",
                "rider",
                "pack",
                "fixed",
                "cm",
            ]
        ]
        .mean()
        .reset_index()
    )
    st.caption(
        "All 896 scheduled shifts had sales. An arm receives its share of each shift by order volume. This attribution changes with volume."
    )
    table(
        data.groupby(["city", "hr"])
        .agg(orders=("cm", "size"), margin=("cm", "mean"))
        .reset_index()
    )
elif page == "Experiment":
    st.write(
        "Free delivery raised order frequency but reduced variable contribution by ₹12.48 per assigned customer. Conversion and basket size remain uncertain."
    )
    st.subheader("Randomisation")
    table(read("balance"))
    st.write(
        "Of 21,098 assigned free delivery, 4,542 placed 15,754 night orders. Of 20,902 controls, 4,426 placed 13,589 night orders. Every night fee matched assignment. The other 33,032 users remain in the denominators."
    )
    st.caption(
        "CM means contribution margin. Variable CM excludes fixed store charges. Frequency is the primary outcome. Other tests are exploratory, with no multiple-testing correction."
    )
    st.caption(
        "50/50 split χ² p = 0.339 · City mix χ² p = 0.492 · All 42,000 users included. The first two rows below check baseline balance."
    )
    st.subheader("Free minus control")
    st.caption(
        "Night orders per assigned user · relative lift with a 95% log-ratio interval"
    )
    table(read("lift"))

    def inference(df):
        df["p"] = df["p"].map(lambda x: "<0.001" if x < 0.001 else f"{x:.4f}")
        table(df)

    inference(read("effects"))
    st.caption(
        "Low and High give 95% intervals. Conversion differences are percentage points. INR for money. Two-sided user-level normal tests with ratio linearisation for per-order metrics. Allocated CM holds observed costs fixed."
    )
    w = read("weeks")
    chart(
        px.line(
            w.iloc[:8],
            x="Metric",
            y=["Free", "Control"],
            markers=True,
            labels={"value": "Night orders / assigned user", "Metric": "Launch week"},
        )
    )
    inference(w)
    st.write(
        "The weekly difference fell by 0.0119 orders/user between halves. The final row uses repeated observations of the same users."
    )
elif page == "Demand & habits":
    st.subheader("Day orders per customer over eight weeks")
    table(read("spillover"))
    st.write(
        "Night buyers and other users placed almost the same number of daytime orders after launch. Buyers self-select. Assignment gives a separate estimate of +0.033 day orders per user (95% CI −0.026 to +0.091)."
    )
    st.subheader("Four-week night demand")
    hist = data[data.band == "Night"].groupby("wk").size()
    proj = read("forecast")
    chart(
        px.line(
            pd.DataFrame(
                {
                    "Week": range(1, 13),
                    "Observed": list(hist) + [None] * 4,
                    "Forecast": [None] * 7 + [hist.iloc[-1]] + list(proj.orders),
                }
            ),
            x="Week",
            y=["Observed", "Forecast"],
            markers=True,
            labels={"value": "Orders"},
        )
    )
    table(proj)
    st.write(
        "14,152 orders if recent demand holds. Rolling WAPE was 1.27% for last week versus 3.44% for the four-week mean. Only one complete four-week holdout is available. A fee change could shift demand."
    )
    with st.expander("Rolling validation"):
        table(read("backtest"))
elif page == "Quality & SQL":
    st.write(
        "340,249 rows → 336,547 unique events → 335,647 real events → 326,986 after cancellations → 316,981 deliveries after linking 10,005 refunds."
    )
    st.write(
        "102,224 UTC rows were converted to IST. This changes 17,710 raw day/night labels. Store IDs resolve 102,359 raw city spellings."
    )
    st.write(
        "917 raw test events use C_TEST_QA, absent from customers and assignments. Of those, 171 have discounts above GMV. Deduplication leaves 900 tests, all removed. No unmatched real users or unlinked refunds. Time conversion changes 201 raw launch labels."
    )
    table(read("cities"))
    st.subheader("Answer table")
    st.download_button(
        "Answers with SQL", Path("out/answers.csv").read_bytes(), "answers.csv"
    )
    for row in read("answers").itertuples():
        with st.expander(row.Question):
            st.code(row.Answer, language=None)
            st.code(row.SQL, language="sql")
    with st.expander("Cleaning and cost SQL"):
        st.code(Path("data_cleaning/clean.sql").read_text(), language="sql")
    st.subheader("AI review")
    st.write(
        "AI helped write SQL and tests. Its first week formula counted 33,540 daytime deliveries in launch week instead of 18,008. Checking daily counts caught the issue. The final version counts seven-day blocks from Monday. Independent Pandas checks matched all 12 answers."
    )
else:
    st.caption(
        "Local query assistant · one metric at a time · current filters apply. Check the SQL for the interpretation. Money is in INR and rates are percentages."
    )
    st.write(
        "Try “night margin by city”, “net GMV by week” or “repeat by arm”. Also supports orders, AOV, refund rate, on time and total margin."
    )
    prompt = st.chat_input("Ask a question about the selection")
    if prompt:
        st.session_state["question"] = prompt
    q = st.session_state.get("question", "Margin by city")
    st.chat_message("user").write(q)
    with st.chat_message("assistant"):
        try:
            key, answer, sql = ask(q, data)
            st.write(
                key.title()
                + " · "
                + ("per order" if key == "margin" else "filtered deliveries")
            )
            if answer.result.dropna().empty:
                st.warning("No matching observations.")
            else:
                table(answer)
            st.code(sql, language="sql")
        except ValueError as e:
            st.warning(str(e))
