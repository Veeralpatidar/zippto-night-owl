from pathlib import Path
from streamlit.testing.v1 import AppTest
from dashboard.chat import ask
import pandas as pd

a = AppTest.from_file(str(Path("app.py").resolve()), default_timeout=30).run()
assert not a.exception and a.metric[0].value == "173,726"
a.sidebar.selectbox[1].select("Night").run()
print([(m.label, m.value) for m in a.metric])
assert a.metric[0].value == "29,343" and a.metric[3].value == "₹-21.52"
a.sidebar.selectbox[0].select("Hyderabad").run()
assert a.metric[3].value == "₹-52.14"
a.sidebar.selectbox[2].select(3).run()
a.sidebar.selectbox[3].select("control").run()
a.selectbox[0].select("SHYD00").run()
assert not a.exception
for name in a.radio[0].options:
    a.radio[0].set_value(name).run()
    assert not a.exception, name
    print(name, "passed")
a.chat_input[0].set_value("repeat by arm").run()
assert not a.exception
d = pd.read_parquet("out/orders.parquet")
assert abs(ask("night margin by city", d)[1].result.min() + 52.143089) < 0.00001
assert abs(ask("repeat night", d)[1].result[0] - 85.715879) < 0.00001
assert ask("day orders in week 1", d)[1].result[0] == 18008
print("Filters, drill-down and chat passed")
assert ask("night orders in free_delivery", d)[1].result[0] == 15754
assert ask("orders in Mumbai and Hyderabad", d)[1].result.sum() == 53326 + 30642
assert ask("orders by day", d)[1].result.sum() == 173726
assert ask("night orders in hour 1", d)[1].result[0] == (d.hr == 1).sum()
for invalid in [
    "orders in Delhi",
    "orders and AOV",
    "night orders in week 9",
    "orders excluding Mumbai",
    "night orders per user",
]:
    try:
        ask(invalid, d)
    except ValueError:
        continue
    raise AssertionError(invalid)
