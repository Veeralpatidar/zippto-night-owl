"""Competition v1.1 snapshot. Editorial conclusions must be reviewed for new data."""

from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.utils import simpleSplit
import pandas as pd
from pathlib import Path
import textwrap

navy = "#142D44"
green = "#00776D"
muted = "#456175"
red = "#B64433"


def label(x, y, t, size=11, font="Helvetica", color=navy):
    c.setFillColor(color)
    c.setFont(font, size)
    c.drawString(x, y, str(t))


def rect(x, y, w, h, color):
    c.setFillColor(color)
    c.rect(x, y, w, h, fill=1, stroke=0)


def page(section, title):
    global y
    rect(0, 832, 595, 10, green)
    label(
        40,
        792,
        "ZIP P TO    /    NIGHT OWL".replace("ZIP P TO", "ZIPPTO"),
        11,
        "Helvetica-Bold",
        green,
    )
    label(365, 792, section, 10, "Helvetica-Bold", muted)
    label(40, 744, title, 23, "Helvetica-Bold")
    rect(40, 44, 515, 1, "#C8D7E1")
    label(
        40,
        26,
        "ZIP P TO".replace("ZIP P TO", "ZIPPTO")
        + "    /    INDIA AI OPEN     +     DATA V1.1     /     INR, IST",
        8,
        "Helvetica-Bold",
        muted,
    )
    label(531, 26, "%02d" % c.getPageNumber(), 9, "Helvetica-Bold")
    y = 710


def end():
    assert y > 37, y
    c.showPage()


def para(t, size=11):
    global y
    for line in simpleSplit(t, "Helvetica", size, 510):
        label(40, y, line, size)
        y -= size + 5
    y -= 10


def heading(t):
    global y
    y -= 6
    label(40, y, t, 14, "Helvetica-Bold", green)
    y -= 22


def table(rows, widths, h=23, size=10):
    global y
    for i, row in enumerate(rows):
        rect(
            40, y - h + 6, 515, h, navy if not i else "#EBF3F6" if i % 2 else "#F6F9FB"
        )
        x = 46
        for val, w in zip(row, widths):
            font = "Helvetica-Bold" if not i else "Helvetica"
            assert c.stringWidth(str(val), font, size) < w - 4, (val, w)
            label(x, y - h + 13, val, size, font, "#FFFFFF" if not i else navy)
            x += w
        y -= h
    y -= 17


def memo():
    global y
    page("FINANCE    /    DECISION MEMO", "End the blanket fee waiver")
    para(
        "Hold expansion. Keep Bengaluru as a paid pilot and test fewer overnight shifts in Mumbai, Gurugram and Hyderabad. Review each store after four weeks. Protect delivery times and track displaced daytime sales.",
        12,
    )
    for i, (value, key) in enumerate(
        [
            ("-INR 6.32 lakh", "Night contribution"),
            ("-INR 21.52", "Per night order"),
            ("+14.85%", "Orders per user lift"),
        ]
    ):
        x = 40 + i * 174
        rect(x, y - 58, 166, 65, "#E8F3F1")
        label(x + 9, y - 19, value, 16, "Helvetica-Bold", red if i < 2 else green)
        label(x + 9, y - 42, key, 10, "Helvetica", muted)
    y -= 85
    heading("1    Sales do not cover overnight staffing")
    para(
        "Over 56 nights, 29,343 deliveries earned INR 48.71 each after riders and packaging. Keeping 16 stores open cost INR 70.23 per delivery. Daytime contribution was positive at INR 97.17 per order."
    )
    heading("2    The same shift cost buys different volumes")
    para(
        "Bengaluru lost INR 1.77 per order and Mumbai lost INR 9.41. Hyderabad lost INR 52.14 and Gurugram lost INR 50.65. At the current mix, a shift needs about 48 orders to cover INR 2,300. The network averaged 32.7."
    )
    heading("3    Extra frequency came at a cost")
    para(
        "Free delivery added 0.097 night orders per assigned user. Variable night contribution fell INR 12.48 per user (95% interval for the loss, INR 10.80 to 14.16). The order gap was near zero by week eight. Daytime lift remains uncertain."
    )
    heading("Decision gate and risks")
    para(
        "Continue a shift if its contribution covers its cost without lowering on-time service. Compare paid and reduced schedules across matched stores. Watch refunds, repeat purchases, lost demand and rider availability. The experiment tested fees only. Closing shifts could change travel distances and demand."
    )
    para(
        "Source   /   28 September to 22 November 2026. The supplied revenue rule excludes a separate refund deduction. Contribution excludes unspecified corporate costs.",
        9.5,
    )
    end()


c = Canvas("CFO.pdf", pagesize=(595, 842))
memo()
c.save()
c = Canvas("Report.pdf", pagesize=(595, 842))
memo()
page("OPERATIONS    /    COST BRIDGE", "Where the night margin goes")
para(
    "173,726 deliveries since launch. Nights accounted for 16.89%. All amounts below are INR per delivered order, using the order placement hour in IST."
)
table(
    [
        ["Line item", "Day", "Night"],
        ["Gross basket", "575.30", "475.08"],
        ["Discount", "11.73", "10.84"],
        ["Delivery fee", "15.00", "11.58"],
        ["Revenue = 22% x (basket - discount) + fee", "138.99", "113.71"],
        ["Rider", "34.81", "58.00"],
        ["Packaging", "7.00", "7.00"],
        ["Night store allocation", "0.00", "70.23"],
        ["Contribution", "97.17", "-21.52"],
    ],
    [315, 100, 100],
)
heading("Every city lost money at night")
econ = pd.read_csv("out/economics.csv")
table(
    [["City", "Day CM", "Night orders", "Night CM", "Night total"]]
    + [
        [
            city,
            f"{x.per_order.iloc[0]:.2f}",
            f"{x.orders.iloc[1]:,}",
            f"{x.per_order.iloc[1]:.2f}",
            f"{x.contribution.iloc[1]:,.0f}",
        ]
        for city, x in econ.groupby("city")
    ],
    [120, 80, 105, 85, 125],
)
para(
    "Each city had four enabled stores and 224 store-nights. A calendar left join counts every shift, even with no deliveries. All 896 shifts had orders. Total cost was INR 2,060,800. Orders share their own shift cost equally."
)
heading("Refund sensitivity")
para(
    "The cost sheet uses 22% of discounted GMV plus delivery fees. Refunds reduce net GMV and enter the refund rate. If refunds also reduced the goods base by INR 378,998.28 at night, contribution would fall by another INR 2.84 per order to about -24.36."
)
end()
page("DATA    /    AUDIT", "From events to delivered orders")
table(
    [
        ["Step", "Affected", "Remaining"],
        ["Raw events", "-", "340,249"],
        ["Repeated event IDs", "3,702", "336,547"],
        ["Test flags after deduplication", "900", "335,647"],
        ["Cancelled orders", "8,661", "326,986"],
        ["Refund events joined to deliveries", "10,005", "316,981"],
        ["Restrict to launch and later", "143,255", "173,726"],
    ],
    [315, 100, 100],
)
heading("What changed without dropping rows")
para(
    "102,224 raw timestamps end in Z. Add 330 minutes only to these UTC rows. The remaining 238,025 already use IST. Conversion changes 17,710 raw night labels and 201 launch labels. Night includes midnight and excludes 04:00."
)
para(
    "13 raw city labels become four store cities. 102,359 raw labels change, including 95,190 final deliveries. Customer and rider cities agree with the store. The dashboard lists each spelling and its count."
)
para(
    "All 917 raw tests use C_TEST_QA, absent from assignments and customers. In 171 tests the discount exceeds GMV. After deduplication, 870 test deliveries and 30 test cancellations remain. Repeated IDs comprise 3,477 delivery, 102 cancellation and 123 refund copies. Normalised times and financial fields agree."
)
para(
    "Keep the -R suffix through deduplication. Match each negative refund to the original delivery and use that delivery time. All 10,005 match, including 66 full refunds. No delivered row lacks delivery minutes. Keep the 259,991 deliveries with blank promo codes and use the recorded discount."
)
heading("AI judgment")
para(
    "AI drafted cleaning SQL, tests and the dashboard. Its first week calculation placed 33,540 daytime deliveries in launch week by grouping dates incorrectly. Seven-day blocks anchored on 28 September give 18,008. An independent Pandas pass kept the last duplicate, rebuilt costs and verified all 12 answers."
)
end()
page("EXPERIMENT    /    INFERENCE", "More orders, less contribution")
para(
    "Of 21,098 assigned free delivery, 4,542 bought at night. Of 20,902 controls, 4,426 bought at INR 25 per delivery. All 42,000 users count. Split p = 0.339 and city mix p = 0.492. Frequency lift was 14.85% (95% log-ratio interval 10.09% to 19.83%)."
)
e = pd.read_csv("out/effects.csv")
table(
    [["Metric", "Free", "Control", "Change", "95% interval", "p"]]
    + [
        [
            r.Metric,
            *[f"{z:.3f}" for z in [r.Free, r.Control, r.Delta]],
            f"{r.Low:.3f} to {r.High:.3f}",
            f"{r.p:.3f}" if r.p >= 0.001 else "<.001",
        ]
        for r in e.itertuples()
    ],
    [116, 70, 66, 65, 147, 51],
    21,
    8.8,
)
para(
    "Change is free minus control. Conversion is any night purchase, with change in percentage points. Money is INR. CM is contribution margin. AOV and CM/order divide arm totals by order counts. AOV can change with the mix of buyers.",
    10,
)
heading("The early gain faded")
w = pd.read_csv("out/weeks.csv")
for i, r in enumerate(w.iloc[:8].itertuples()):
    x = 53 + i * 63
    h = max(0, r.Delta) * 2850
    rect(x, y - 94, 36, h, green)
    label(x, y - 88 + h, f"{r.Delta:.3f}" if r.Delta > 0 else "~0", 9, "Helvetica-Bold")
    label(x, y - 108, r.Metric, 9)
y -= 132
para(
    "Weekly extra night orders per assigned user fell by 0.0119 from the first four weeks to the last four (95% CI -0.0159 to -0.0079, p < 0.001). Compare each user with their own earlier weekly average. This pattern is consistent with novelty. Other time effects could contribute.",
    10,
)
para(
    "Two-sided normal tests use independent users and user-level ratio linearisation. The margin allocation holds observed shift volumes fixed. Variable CM better isolates fee economics at unchanged capacity. Frequency is primary. Other intervals are exploratory and unadjusted for multiple tests.",
    10,
)
end()
page("GROWTH    /    OUTLOOK", "Does the habit carry into daytime?")
para(
    "7,687 of 8,968 night customers ordered at least twice. Repetition during a promotion cannot establish a lasting change after it ends."
)
table(
    [
        ["Day orders per user", "Users", "Prior 8 weeks", "Next 8 weeks"],
        ["Night buyers", "8,968", "3.454", "3.439"],
        ["Other users", "33,032", "3.399", "3.437"],
    ],
    [180, 90, 125, 120],
)
para(
    "Night buyers placed only 0.002 more daytime orders per person after launch. Their pre-launch lead was larger. These groups reflect customer choices. Random assignment estimates the effect of the fee waiver on daytime orders at +0.033 per user, with a 95% interval from -0.026 to +0.091."
)
heading("Four weeks from the last observed Sunday")
table(
    [["Week beginning", "Expected night orders"]]
    + [
        [r.Monday, f"{r.orders:,}"]
        for r in pd.read_csv("out/forecast.csv").itertuples()
    ],
    [250, 265],
)
para(
    "Plan for 14,152 orders across the four cities under unchanged pricing and coverage. Even at that pace, 448 shifts would average only 31.6 deliveries each. Reforecast after any fee or scheduling change."
)
heading("Why the forecast stays flat")
para(
    "Start with weeks 1-4. Predict the next one to four weeks, move forward one week and repeat using available outcomes. Across ten overlapping forecast errors, last-week persistence had 1.27% WAPE versus 3.44% for the trailing four-week mean. WAPE divides total absolute error by total actual demand."
)
para(
    "Only one four-week holdout exists. The observed errors overlap and model selection uses the same folds. Treat these as planning figures. A 10% demand swing would put the total near 12,737 to 15,567 orders. This is a scenario range, not a confidence interval."
)
end()
for i, r in enumerate(pd.read_csv("out/answers.csv").itertuples()):
    if i % 3 == 0:
        page(
            "APPENDIX    /    DUCKDB", "Answer table   /   %02d - %02d" % (i + 1, i + 3)
        )
    heading(r.Question)
    for line in r.Answer.splitlines():
        label(42, y, line, 10, "Courier-Bold")
        y -= 14
    y -= 6
    for line in textwrap.wrap(r.SQL, 92, break_on_hyphens=False):
        label(42, y, line, 9, "Courier", muted)
        y -= 13
    y -= 24
    if i % 3 == 2:
        end()
c.save()
