import io
import zipfile

import pandas as pd

from pipelines.utils.sources_utils import read_csv, read_excel, read_zip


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


def _zip(files: dict[str, bytes | str]) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as archive:
        for name, content in files.items():
            archive.writestr(name, content)
    return buf.getvalue()


def test_read_zip_imbrique():
    inner = _zip({"Données.csv": "a;b\n1;2"})
    outer = _zip({"Année 2024.zip": inner, "racine.csv": "a;b\n3;4"})

    tables = dict(read_zip({".csv": read_csv})(outer))

    assert sorted(tables) == ["annee_2024_donnees", "racine"]
    assert tables["annee_2024_donnees"].to_pylist() == [{"a": "1", "b": "2"}]


def test_read_zip_ignore_les_extensions_inconnues():
    content = _zip({"Données.csv": "a;b\n1;2", "lisez-moi.txt": "ignoré"})
    tables = dict(read_zip({".csv": read_csv})(content))
    assert list(tables) == ["donnees"]
