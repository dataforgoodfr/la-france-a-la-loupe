import io
import re
import unicodedata
import zipfile
from collections.abc import Callable, Iterator
from pathlib import Path

import polars as pl
from dlt.common.typing import TDataItems
from openpyxl import load_workbook

# Reads the raw content of a file and yields (table_suffix, rows or dataframe) pairs
FileReader = Callable[[bytes], Iterator[tuple[str, TDataItems]]]


def _flatten_geometry(feature: dict) -> dict:
    return {**feature["properties"], "geometry": feature["geometry"]}


def _to_snake(name: str) -> str:
    """'Données 2025 (brut)' -> 'donnees_2025_brut'"""
    ascii_name = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "_", ascii_name.lower()).strip("_")


def _excel_unmerge(ws) -> None:
    """Remplit chaque zone fusionnée avec la valeur de son coin haut-gauche."""
    for rng in list(ws.merged_cells.ranges):
        ws.unmerge_cells(str(rng))
        val = ws.cell(row=rng.min_row, column=rng.min_col).value
        for r in range(rng.min_row, rng.max_row + 1):
            for c in range(rng.min_col, rng.max_col + 1):
                ws.cell(row=r, column=c).value = val


def read_excel(content: bytes, header_row: int = 0) -> Iterator[tuple[str, TDataItems]]:
    sheets = pl.read_excel(content, sheet_id=0, read_options={"header_row": header_row})
    for sheet_name, df in sheets.items():
        yield _to_snake(str(sheet_name)), df.to_arrow()


def read_complex_excel(
    content: bytes,
    *,
    include: list[str] | None = None,
    exclude: tuple[str, ...] = (),
    skiprows: int = 0,
    n_headers: int = 1,
    unmerge: bool = True,
) -> Iterator[tuple[str, TDataItems]]:
    wb = load_workbook(io.BytesIO(content), data_only=True)
    for sheet in wb.sheetnames:
        if (include is not None and sheet not in include) or sheet in exclude:
            continue
        ws = wb[sheet]
        if unmerge:
            _excel_unmerge(ws)

        rows = list(ws.iter_rows(values_only=True))
        header_rows, data_rows = (
            rows[skiprows : skiprows + n_headers],
            rows[skiprows + n_headers :],
        )

        n_cols = max((len(r) for r in header_rows + data_rows), default=0)
        columns = [
            _to_snake(
                "_".join(
                    str(r[c]) for r in header_rows if c < len(r) and r[c] is not None
                )
            )
            or f"col_{c}"
            for c in range(n_cols)
        ]
        records = [
            dict(zip(columns, r + (None,) * (n_cols - len(r))))
            for r in data_rows
            if any(v is not None for v in r)
        ]

        yield _to_snake(sheet), pl.DataFrame(records).to_arrow()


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
