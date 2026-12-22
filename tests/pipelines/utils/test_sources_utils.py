import io

import pandas as pd

from pipelines.utils.sources_utils import read_csv, read_excel


def test_read_excel():
    buf = io.BytesIO()
    df = pd.DataFrame({"Col (1)": [0, 1], "Col (2)": [3, 4]})
    df.to_excel(buf, sheet_name="This is A Test", index=False)

    [(name, table)] = read_excel(buf.getvalue())

    assert name == "this_is_a_test"
    assert table.to_pydict() == {"Col (1)": [0, 1], "Col (2)": [3, 4]}


def test_read_csv_leading_zeros():
    content = "code;nom\n01234;Nöm".encode("latin-1")
    [(_, table)] = read_csv(content, encoding="latin-1")
    assert table.to_pylist()[0] == {"code": "01234", "nom": "Nöm"}
