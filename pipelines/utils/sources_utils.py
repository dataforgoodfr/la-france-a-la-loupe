import io
import re
import unicodedata
import zipfile
from collections.abc import Callable, Iterator
from pathlib import Path

import pandas as pd
import polars as pl
from dlt.common.typing import TDataItems
from pandas._typing import DtypeArg

# Reads the raw content of a file and yields (table_suffix, rows or dataframe) pairs
FileReader = Callable[[bytes], Iterator[tuple[str, TDataItems]]]


def _flatten_geometry(feature: dict) -> dict:
    return {**feature["properties"], "geometry": feature["geometry"]}


def _to_snake(name: str) -> str:
    """'Données 2025 (brut)' -> 'donnees_2025_brut'"""
    ascii_name = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "_", ascii_name.lower()).strip("_")


def read_excel(content: bytes, header_row: int = 0) -> Iterator[tuple[str, TDataItems]]:
    sheets = pl.read_excel(content, sheet_id=0, read_options={"header_row": header_row})
    for sheet_name, df in sheets.items():
        yield _to_snake(str(sheet_name)), df.to_arrow()


def read_complex_excel(
    content: bytes,
    *,
    include: tuple[str | int, ...] | None = None,
    exclude: tuple[str | int, ...] = (),
    skiprows: int | list[int] = 0,
    header: int | list[int] | None = 0,
    dtype: DtypeArg | None = None,
) -> Iterator[tuple[str, TDataItems]]:
    xls = pd.ExcelFile(io.BytesIO(content))

    for sheet in xls.sheet_names:
        if (include and sheet not in include) or sheet in exclude:
            continue

        df = pd.read_excel(
            xls, sheet_name=sheet, skiprows=skiprows, header=header, dtype=dtype
        )
        df.columns = [
            _to_snake("_".join(str(p) for p in c if str(p) != "nan"))
            if isinstance(c, tuple)
            else _to_snake(str(c))
            for c in df.columns
        ]
        df = df.dropna(how="all")

        yield _to_snake(str(sheet)), pl.from_pandas(df).to_arrow()


def read_zip(readers: dict[str, FileReader]) -> FileReader:
    def reader(content: bytes) -> Iterator[tuple[str, TDataItems]]:
        with zipfile.ZipFile(io.BytesIO(content)) as archive:
            for name in archive.namelist():
                path = Path(name)
                ext = path.suffix.lower()
                inner = (
                    reader if ext == ".zip" else readers.get(ext)
                )  # zip imbrique : recursion
                if inner is None:
                    continue
                stem = _to_snake(path.stem)
                for suffix, rows in inner(archive.read(name)):
                    yield (f"{stem}_{suffix}" if suffix else stem), rows

    return reader


def read_csv(
    content: bytes, separator: str = ";", encoding: str = "utf-8"
) -> Iterator[tuple[str, TDataItems]]:
    if encoding.lower().replace("-", "") != "utf8":
        content = content.decode(encoding).encode()
    yield (
        "",
        pl.read_csv(content, separator=separator, infer_schema_length=0).to_arrow(),
    )
