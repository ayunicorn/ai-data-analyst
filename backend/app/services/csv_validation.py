import csv
import io
from dataclasses import dataclass
from pathlib import Path

import pandas as pd


class CsvValidationError(ValueError):
    def __init__(self, message: str, status_code: int = 422) -> None:
        super().__init__(message)
        self.status_code = status_code


@dataclass(frozen=True)
class ValidatedCsv:
    filename: str
    dataframe: pd.DataFrame
    content: bytes
    encoding: str


def _decode(content: bytes) -> tuple[str, str]:
    if b"\x00" in content:
        raise CsvValidationError("The file contains binary data and is not a valid CSV.")
    for encoding in ("utf-8-sig", "utf-8"):
        try:
            return content.decode(encoding), encoding
        except UnicodeDecodeError:
            continue
    raise CsvValidationError("The CSV must use UTF-8 encoding.")


def validate_csv(
    filename: str | None,
    content: bytes,
    *,
    max_bytes: int,
    max_columns: int = 200,
    max_rows: int = 250_000,
) -> ValidatedCsv:
    safe_name = Path(filename or "dataset.csv").name
    if Path(safe_name).suffix.lower() != ".csv":
        raise CsvValidationError("Only files with a .csv extension are supported.", 415)
    if not content:
        raise CsvValidationError("The uploaded file is empty.", 400)
    if len(content) > max_bytes:
        raise CsvValidationError(f"File exceeds the {max_bytes // (1024 * 1024)} MB limit.", 413)

    text, encoding = _decode(content)
    sample = text[:16_384]
    try:
        dialect = csv.Sniffer().sniff(sample, delimiters=",;\t|")
    except csv.Error as exc:
        first_line = text.splitlines()[0] if text.splitlines() else ""
        if any(delimiter in first_line for delimiter in ";\t|"):
            raise CsvValidationError("A consistent CSV delimiter could not be detected.") from exc
        dialect = csv.excel
    if dialect.delimiter != ",":
        raise CsvValidationError("Use comma-separated CSV format; other delimiters are not supported.")

    try:
        raw_headers = next(csv.reader(io.StringIO(text), dialect=dialect))
    except (csv.Error, StopIteration) as exc:
        raise CsvValidationError("The CSV does not contain a readable header row.") from exc
    cleaned_headers = [header.strip() for header in raw_headers]
    if any(not header for header in cleaned_headers):
        raise CsvValidationError("Every column must have a non-empty header.")
    if len({header.casefold() for header in cleaned_headers}) != len(cleaned_headers):
        raise CsvValidationError("Column headers must be unique (case-insensitive).")

    try:
        dataframe = pd.read_csv(
            io.StringIO(text),
            sep=",",
            on_bad_lines="error",
            low_memory=False,
        )
    except (pd.errors.ParserError, pd.errors.EmptyDataError) as exc:
        raise CsvValidationError("The file has malformed rows or no readable CSV header.") from exc

    if dataframe.empty:
        raise CsvValidationError("The CSV must contain at least one data row.")
    if len(dataframe) > max_rows:
        raise CsvValidationError(f"The CSV cannot contain more than {max_rows:,} rows.")
    if len(dataframe.columns) > max_columns:
        raise CsvValidationError(f"The CSV cannot contain more than {max_columns} columns.")

    dataframe.columns = cleaned_headers

    entirely_empty = [str(column) for column in dataframe.columns if dataframe[column].isna().all()]
    if len(entirely_empty) == len(dataframe.columns):
        raise CsvValidationError("The CSV contains no usable values.")
    return ValidatedCsv(safe_name, dataframe, content, encoding)
