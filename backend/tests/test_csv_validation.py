import pytest
from app.services.csv_validation import CsvValidationError, validate_csv


def validated(content: bytes, filename: str = "data.csv"):
    return validate_csv(filename, content, max_bytes=1_000, max_rows=10, max_columns=5)


def test_accepts_utf8_csv_and_trims_headers():
    result = validated(b" region ,sales\nNorth,120\nSouth,180\n")
    assert result.filename == "data.csv"
    assert list(result.dataframe.columns) == ["region", "sales"]
    assert len(result.dataframe) == 2


def test_accepts_a_valid_single_column_csv():
    result = validated(b"score\n10\n20\n")
    assert result.dataframe["score"].tolist() == [10, 20]


@pytest.mark.parametrize(
    ("filename", "content", "message"),
    [
        ("data.txt", b"a,b\n1,2\n", "Only files with a .csv extension"),
        ("data.csv", b"a,b\x00\n1,2\n", "binary data"),
        ("data.csv", b"a;b\n1;2\n", "comma-separated"),
        ("data.csv", b"a,A\n1,2\n", "headers must be unique"),
        ("data.csv", b",value\nrow,2\n", "non-empty header"),
    ],
)
def test_rejects_unsafe_or_malformed_csv(filename, content, message):
    with pytest.raises(CsvValidationError, match=message):
        validated(content, filename)


def test_enforces_size_row_and_column_limits():
    with pytest.raises(CsvValidationError, match="exceeds"):
        validate_csv("data.csv", b"a\n" + b"1\n" * 20, max_bytes=10)
    with pytest.raises(CsvValidationError, match="more than 2 rows"):
        validate_csv("data.csv", b"a,b\n1,2\n3,4\n5,6\n", max_bytes=1_000, max_rows=2)
    with pytest.raises(CsvValidationError, match="more than 2 columns"):
        validate_csv("data.csv", b"a,b,c\n1,2,3\n", max_bytes=1_000, max_columns=2)
