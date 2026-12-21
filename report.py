from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as m
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit
import pandas as pd, textwrap, re, zipfile, io

for name, file in [("R", "inter/Inter_400Regular"), ("B", "dm-sans/DMSans_700Bold")]:
    m.registerFont(
        TTFont(
            name, io.BytesIO(zipfile.ZipFile("report-fonts.zip").read(file + ".ttf"))
        )
    )


def render(filename, limit):
    c = Canvas(filename, pagesize=(600, 840))

    c.setTitle("Zippto Night Owl | Are late-night orders profitable?")
    c.setAuthor("Veeral Patidar")
    ink = "#102C40"
    teal = "#006A62"
    light = "#E6F5EF"
    red = "#AF3723"
    rose = "#FDEBE5"
    gray = "#486170"
    line = "#D5E2E5"
    white = "#FFFFFF"

    def box(x, y, w, h, col):
        c.setFillColor(col)
        c.rect(x, 840 - y - h, w, h, fill=1, stroke=0)

    def t(x, y, s, z=13, f="R", color=ink, a="L"):
        s = str(s)
        w = m.stringWidth(s, f, z)
        x = x - (w if a == "R" else w / 2 if a == "C" else 0)
        assert x >= 0 and x + w < 596, (s, x, w)
        c.setFillColor(color)
        c.setFont(f, z)
        c.drawString(x, 840 - y, s)

    def p(y, s, z=13, x=42, w=516, col=ink, lead=1.42):
        for l in simpleSplit(s, "R", z, w):
            t(x, y, l, z, "R", col)
            y += z * lead
        return y

    def h(y, s):
        t(42, y, s, 18, "B")

    def page(tag, title):
        n = c.getPageNumber()
        c.bookmarkPage(str(n))
        c.addOutlineEntry(title, str(n))
        box(42, 31, 10, 10, teal)
        t(
            59,
            41,
            "ZIP P TO   /   NIGHT OWL".replace("ZIP P TO", "ZIPPTO"),
            11,
            "B",
            teal,
        )
        t(558, 41, tag, 10.5, "B", gray, "R")
        box(42, 56, 516, 1, line)
        size = 29
        while m.stringWidth(title, "B", size) > 516:
            size -= 0.5
        t(42, 100, title, size, "B")
        box(42, 790, 516, 1, line)
        for x, s, url in [
            (42, "Live dashboard", "https://zippto-night-owl-veeral.streamlit.app/"),
            (
                160,
                "SQL & source files",
                "https://github.com/Veeralpatidar/zippto-night-owl",
            ),
        ]:
            t(x, 813, s, 10, "B", teal)
            c.linkURL(url, (x, 22, x + 102, 40), relative=0)
        t(558, 813, "Veeral Patidar     /     " + str(n), 10, "R", gray, "R")

    def end():
        c.showPage()

    def table(y, rows, widths, ht=32, z=12, highlight=-1):
        assert sum(widths) == 516
        for i, row in enumerate(rows):
            box(
                42,
                y,
                516,
                ht,
                (
                    ink
                    if i == 0
                    else light if i == highlight else "#F0F5F6" if i % 2 else white
                ),
            )
            x = 42
            for j, (s, w) in enumerate(zip(row, widths)):
                f = "B" if i in [0, highlight] else "R"
                size = z if i else z - 0.2
                assert m.stringWidth(s, f, size) < w - 12, (s, w)
                t(
                    x + 8 if not j else x + w - 8,
                    y + ht * 0.5 + size * 0.34,
                    s,
                    size,
                    f,
                    white if i == 0 else teal if i == highlight else ink,
                    "R" if j else "L",
                )
                x += w
            y += ht
        return y

    def note(y, heading, body, height=100):
        box(42, y, 516, height, light)
        box(42, y, 4, height, teal)
        t(58, y + 26, heading, 15, "B", teal)
        assert p(y + 49, body, 12, 58, 484, ink) < y + height + 12

    page("CFO MEMO     /     28 SEP – 22 NOV 2026", "Each night order lost ₹21.52")
    p(
        133,
        "Pause expansion and bring back the ₹25 night delivery fee. Keep Bengaluru open as a paid pilot and test fewer overnight shifts in the other three cities.",
        14,
    )
    box(42, 195, 516, 95, ink)
    t(60, 242, "₹6.32 lakh", 33, "B", white)
    t(60, 267, "lost over eight weeks", 12, "R", white)
    t(315, 234, "29,343 night deliveries", 17, "B", white)
    t(315, 260, "16 stores across four cities", 12, "R", white)
    h(331, "Why change course?")
    for i, (heading, body) in enumerate(
        [
            (
                "The average store was 15 orders short each night.",
                "A store handled about 33 orders a night. It needed about 48 to cover its ₹2,300 nightly cost at the current mix of orders and fees.",
            ),
            (
                "Bengaluru came closest to breaking even.",
                "It lost ₹1.77 per order. Mumbai lost ₹9.41. Gurugram and Hyderabad each lost more than ₹50 per order.",
            ),
            (
                "Free delivery brought an early boost that faded.",
                "Customers offered free delivery placed 14.85% more night orders per user. By week eight the two groups ordered at nearly the same rate.",
            ),
        ]
    ):
        y = 366 + i * 85
        t(42, y, str(i + 1), 16, "B", teal)
        t(70, y, heading, 14, "B")
        p(y + 22, body, 12.4, 70, 482)
    note(
        610,
        "What to check after four weeks",
        "Compare similar stores on full and reduced schedules. Keep shifts that cover their costs without hurting on-time delivery. Watch for longer rider trips, lost orders and higher refunds.",
        114,
    )
    p(
        750,
        "Night means midnight up to 4 am IST. The loss includes riders, packaging and overnight store costs. It excludes corporate overhead.",
        10.8,
        col=gray,
    )
    end()
    if limit == 1:
        c.save()
        return
    page("STORE COSTS     /     02", "Why did night delivery lose money?")
    p(
        131,
        "An average night order left ₹48.71 after paying the rider and packing the order. Keeping the store open cost another ₹70.23 per order.",
    )
    t(42, 193, "Money left before store costs", 12, "B", teal)
    t(558, 193, "₹48.71", 14, "B", teal, "R")
    box(42, 205, 516 * 48.71 / 70.23, 19, teal)
    t(42, 252, "Overnight store cost per order", 12, "B")
    t(558, 252, "₹70.23", 14, "B", ink, "R")
    box(42, 264, 516, 19, ink)
    box(42 + 516 * 48.71 / 70.23, 264, 516 * 21.52 / 70.23, 19, red)
    t(479, 278, "₹21.52 gap", 11, "B", white, "C")
    h(323, "Day and night, one order at a time")
    table(
        340,
        [
            ["Average per delivery", "Day", "Night"],
            ["Basket value", "₹575.30", "₹475.08"],
            ["Discount", "₹11.73", "₹10.84"],
            ["Delivery fee collected", "₹15.00", "₹11.58"],
            ["Zippto’s share including the fee", "₹138.99", "₹113.71"],
            ["Rider and packaging", "₹41.81", "₹65.00"],
            ["Overnight store cost", "₹0.00", "₹70.23"],
            ["Contribution per order", "+₹97.17", "−₹21.52"],
        ],
        [308, 104, 104],
        26,
        11.6,
        7,
    )
    p(
        570,
        "Zippto keeps 22% of the discounted basket plus the delivery fee. Packaging costs ₹7 per order. Riders cost ₹58 at night and ₹34.81 on average during the day.",
        11.3,
        col=gray,
    )
    h(632, "The same store cost was spread over fewer orders")
    table(
        648,
        [["City", "Night orders", "Orders per shift", "Loss per order"]]
        + [
            [city, f"{n:,}", f"{n/224:.1f}", loss]
            for city, n, loss in [
                ("Bengaluru", 10070, "₹1.77"),
                ("Mumbai", 8973, "₹9.41"),
                ("Gurugram", 5239, "₹50.65"),
                ("Hyderabad", 5061, "₹52.14"),
            ]
        ],
        [130, 110, 145, 131],
        25,
        11.3,
    )
    end()
    page("FREE DELIVERY TEST     /     03", "Did free delivery build a habit?")
    p(
        132,
        "The early boost faded. Many customers came back during the test, but we don’t know whether they’ll keep ordering once the offer ends.",
        13.5,
    )
    h(204, "Extra night orders per 1,000 people offered free delivery")
    p(
        228,
        "Each week compares the free group with the group charged ₹25 per delivery.",
        11.5,
        col=gray,
    )
    w = pd.read_csv("out/weeks.csv").Delta[:8] * 1000
    for v in [0, 10, 20, 30]:
        y = 380 - v * 4
        box(42, y, 516, 0.7, line)
    for i, v in enumerate(w):
        x = 74 + i * 64.4
        ht = max(v * 4, 0)
        box(x - 18, 380 - ht, 36, max(ht, 1), teal if i < 4 else "#679C99")
        t(x, 371 - ht, f"{v:.1f}" if i < 7 else "≈ 0", 11.5, "B", teal, "C")
        t(x, 400, "W" + str(i + 1), 10.5, "R", gray, "C")
    h(444, "More orders, but less money left per customer")
    table(
        460,
        [
            ["Eight-week results", "Free delivery", "₹25 fee"],
            ["People assigned", "21,098", "20,902"],
            ["People who ordered at night", "4,542 (21.53%)", "4,426 (21.18%)"],
            ["Night orders per person", "0.747", "0.650"],
            ["Average night basket", "₹475.54", "₹474.54"],
            ["Amount left per person before store costs", "₹27.82", "₹40.30"],
        ],
        [290, 113, 113],
        28,
        11.4,
        5,
    )
    p(
        650,
        "The waiver cost ₹12.48 per assigned person before fixed store costs. The test found no clear change in the share of people who ordered or how much they spent per order.",
        12.2,
    )
    p(
        722,
        "7,687 of 8,968 night buyers ordered twice or more (85.72%). Day orders per user went from 3.45 to 3.44 for night buyers and from 3.40 to 3.44 for others. These groups chose their own shopping hours.",
        12.2,
    )
    end()
    if limit == 3:
        c.save()
        return
    page("APPENDIX     /     DATA CHECKS", "How we counted orders")
    p(
        133,
        "The source file mixes purchases, cancellations and refunds. Matching those records gave us one row per delivered order.",
    )
    table(
        182,
        [
            ["Step", "Rows set aside", "Rows left"],
            ["Start with all 16 weeks", "—", "340,249"],
            ["Remove duplicate event IDs", "3,702", "336,547"],
            ["Remove test records", "900", "335,647"],
            ["Exclude cancellations", "8,661", "326,986"],
            ["Link refunds to their original deliveries", "10,005", "316,981"],
            ["Keep orders from 28 September onward", "143,255", "173,726"],
        ],
        [284, 129, 103],
        30,
        11.5,
        6,
    )
    for i, (head, body) in enumerate(
        [
            (
                "Time zones",
                "We converted 102,224 UTC timestamps to IST and kept 238,025 local timestamps. This changed 17,710 day or night labels and moved 201 rows across the launch date.",
            ),
            (
                "City names",
                "We used store IDs to map 13 spellings to four cities. This corrected 102,359 raw labels, including 95,190 delivered orders. Rider and customer cities agreed.",
            ),
            (
                "Test orders",
                "All 917 raw test rows used C_TEST_QA. In 171, the discount exceeded the order value. After removing duplicate IDs, 870 test deliveries and 30 test cancellations remained.",
            ),
            (
                "Refunds",
                "Every negative refund matched a delivery, including 66 full refunds. We used the original order time. All deliveries had a delivery time. For 259,991 blank promo codes we kept the recorded discount.",
            ),
        ]
    ):
        y = 424 + i * 88
        t(42, y, head, 13.5, "B", teal)
        p(y + 19, body, 11.6)
    end()
    page("APPENDIX     /     EXPERIMENT", "How reliable is the result?")
    p(
        132,
        "The offer increased night orders per assigned user by 14.85%. The 95% confidence interval runs from 10.09% to 19.83%. We included all 42,000 people, even those who placed no orders.",
        12.6,
    )
    e = pd.read_csv("out/effects.csv")
    rows = [["Measure", "Free minus control", "95% interval", "p-value"]]
    for name, r in zip(
        [
            "Prior orders per user",
            "Prior spend per user (₹)",
            "Night conversion (points)",
            "Night orders per user",
            "Night basket value (₹)",
            "Night margin per order (₹)",
            "Night margin per user (₹)",
            "Before store costs per user (₹)",
            "Day orders per user",
            "Day + night variable margin¹ (₹)",
        ],
        e.itertuples(),
    ):
        rows.append(
            [
                name,
                f"{r.Delta:+.3f}",
                f"{r.Low:.3f} to {r.High:.3f}",
                f"{r.p:.3f}" if r.p >= 0.001 else "<0.001",
            ]
        )
    table(203, rows, [190, 124, 143, 59], 26, 10.4, 4)
    p(
        509,
        "¹ Per assigned user before fixed store costs. Conversion is the share who ordered at night. Its difference is in percentage points. An interval crossing zero leaves the direction uncertain.",
        10.5,
        col=gray,
    )
    h(570, "Did the groups start out similar?")
    p(
        594,
        "We found no clear imbalance in group size (p = 0.339), city mix (p = 0.492), earlier orders or spending. Each night order had the fee its group was assigned.",
        11.8,
    )
    h(653, "Was the early lift different from the later lift?")
    p(
        677,
        "Yes. The gap fell by 11.9 orders per 1,000 users per week between the first and last four weeks (95% interval for the drop, 7.9 to 15.9). We compared each person’s weekly averages across the two periods.",
        11.8,
    )
    p(
        748,
        "Two-sided tests use customer-level variation and the delta method for ratios. Frequency was primary. Other tests are exploratory. Allocated margins assume observed shift volumes.",
        10.5,
        col=gray,
    )
    end()
    page("APPENDIX     /     PLANNING", "How many night orders should we expect?")
    p(
        133,
        "If prices and store hours stay the same, plan for 14,152 night deliveries over the next four weeks. That works out to 31.6 orders per store per night.",
        13,
    )
    table(
        190,
        [["Week starting in 2026", "Forecast night orders"]]
        + [
            [d, "3,538"]
            for d in ["23 November", "30 November", "7 December", "14 December"]
        ]
        + [["Four-week total", "14,152"]],
        [284, 232],
        27,
        12,
        5,
    )
    h(391, "Why does each week look the same?")
    p(
        415,
        "With only eight weeks of history, repeating the latest week gave a smaller forecast error (1.27%) than using the previous four weeks’ average (3.44%). We tested ten overlapping predictions. Only one test window covered all four weeks.",
        12,
    )
    p(
        484,
        "Forecast error here is total absolute error divided by actual orders. A change in fees or opening hours would call for a fresh forecast.",
        11.5,
        col=gray,
    )
    h(543, "How we counted store costs and refunds")
    p(
        568,
        "Sixteen stores ran for 56 nights each. We charged ₹2,300 for each of the 896 shifts, or ₹20,60,800 in total. All shifts had orders. A separate test confirmed that even an empty shift would still count.",
        11.7,
    )
    p(
        633,
        "Refunds reduce net sales. Zippto’s cost sheet uses the discounted basket to calculate its 22% share. If we also deducted refunds from that basket, the night loss would rise from ₹21.52 to ₹24.36 per order.",
        11.7,
    )
    note(
        685,
        "Where AI got it wrong",
        "AI helped draft SQL, tests and the dashboard. Its first query counted 33,540 day orders in week one. Seven-day weeks starting on launch day gave 18,008. A separate Pandas calculation matched all 12 final answers.",
        100,
    )
    end()
    qas = [
        (
            "How many orders were delivered over 16 weeks?",
            "316,981 deliveries after cleaning.",
        ),
        (
            "Which city had the highest sales after refunds?",
            "1. Bengaluru   ₹3,21,23,771.74\n2. Mumbai   ₹2,91,64,027.49\n3. Gurugram   ₹1,70,17,372.66\n4. Hyderabad   ₹1,68,15,852.52",
        ),
        (
            "What share of orders came at night?",
            "16.89%   ·   29,343 of 173,726 deliveries.",
        ),
        (
            "How much did people spend per order?",
            "Night   ₹475.08      /      Day   ₹575.30",
        ),
        (
            "What percentage arrived within the promised time?",
            "Night   80.31%      /      Day   66.58%",
        ),
        (
            "How much did Zippto make or lose per delivery?",
            "Night   ₹21.52 loss      /      Day   ₹97.17 gain",
        ),
        (
            "Which city lost the most per night order?",
            "Hyderabad lost ₹52.14 per delivery.",
        ),
        (
            "How many night buyers ordered at least twice?",
            "85.72%   ·   7,687 of 8,968 night buyers.",
        ),
        (
            "What share of basket value was refunded?",
            "Night   2.72%      /      Day   1.81%",
        ),
        (
            "How many duplicate rows did we remove?",
            "3,702 extra rows across all event IDs.",
        ),
        ("How many raw rows used UTC?", "102,224 rows before cleaning."),
        (
            "Did free delivery increase orders per assigned user?",
            "Free   0.746706      /      Control   0.650129      /      Lift   14.85%",
        ),
    ]
    for i, ((q, ans), sql) in enumerate(zip(qas, pd.read_csv("out/answers.csv").SQL)):
        if i % 3 == 0:
            page(
                "APPENDIX     /     DUCKDB",
                "Answers and SQL   ·   " + str(i + 1) + "–" + str(i + 3),
            )
            p(
                130,
                "Questions 2–9 and 12 cover deliveries from 28 September 2026. Run clean.sql first.",
                11.3,
                col=gray,
            )
            y = 179
        t(42, y, str(i + 1).zfill(2), 13, "B", teal)
        t(76, y, q, 15, "B")
        y += 26
        for l in ans.splitlines():
            t(76, y, l, 13, "B", teal)
            y += 20
        sql = re.sub(
            r"\b(select|from|where|group by|order by|limit|as|with|left join|on|and|filter|distinct)\b",
            lambda x: x[0].upper(),
            sql,
        )
        sql = sql.replace(",", ", ").replace("  ", " ")
        sql = re.sub(
            r" (?=FROM |WHERE |GROUP BY |LEFT JOIN |ORDER BY |LIMIT |SELECT )",
            "\n",
            sql,
        )
        sql = sql.replace(") AS free, ", ") AS free,\n       ").replace(
            ") AS control, ", ") AS control,\n       "
        )
        lines = sum(
            [
                textwrap.wrap(
                    l,
                    80,
                    break_long_words=False,
                    break_on_hyphens=False,
                    subsequent_indent="    ",
                )
                for l in sql.splitlines()
            ],
            [],
        )
        box(42, y - 5, 516, len(lines) * 16 + 20, "#EFF4F6")
        for l in lines:
            t(53, y + 13, l, 10.3, "Courier")
            y += 16
        y += 65
        if i % 3 == 2:
            print("end", i, y - 42)
            end()
    c.save()


if __name__ == "__main__":
    render("Report.pdf", 10)
    render("Quick_Read.pdf", 3)
    render("CFO.pdf", 1)
