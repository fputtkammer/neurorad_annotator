import pandas as pd
import pytest

from utils import CSV, SRC


@pytest.fixture(autouse=True)
def remove_results():
    yield
    for record in pd.read_csv(CSV, sep=";", encoding="utf-8-sig").itertuples():
        (SRC.parent / "results" / f"{record.id}_{record.patient}.json").unlink(missing_ok=True)
