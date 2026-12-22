import io

import pandas as pd

from pipelines.utils.sources_utils import read_excel


def test_read_excel():
    buf = io.BytesIO()
    df = pd.DataFrame({"Col (1)": [0, 1], "Col (2)": [3, 4]})
    df.to_excel(buf, sheet_name="This is A Test", index=False)

    [(name, table)] = read_excel(buf.getvalue())

    assert name == "this_is_a_test"
    assert table.to_pydict() == {"Col (1)": [0, 1], "Col (2)": [3, 4]}
