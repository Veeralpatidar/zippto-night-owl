from streamlit.testing.v1 import AppTest
from chat import ask
import pandas as pd

a = AppTest.from_file("app.py", default_timeout=30).run()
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
