import json
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

SRC = Path(__file__).parent.parent / "src"
APP = str(SRC / "app.py")
OPTIONS = json.loads((SRC / "reader_study_options.json").read_text(encoding="utf-8"))
DIAGNOSES = OPTIONS["Hauptdiagnose-Kategorie"]


def test_app_runs_without_exception():
    at = AppTest.from_file(APP).run()
    assert not at.exception


def test_one_select_box_per_top_level_key():
    at = AppTest.from_file(APP).run()
    assert [box.label for box in at.selectbox] == list(OPTIONS)
    assert at.selectbox(key="Zuweisung").options == OPTIONS["Zuweisung"]
    assert at.selectbox(key="Triage").options == OPTIONS["Triage"]
    assert at.selectbox(key="Hauptdiagnose-Kategorie").options == list(DIAGNOSES)


@pytest.mark.parametrize("category", [c for c, v in DIAGNOSES.items() if v is not None])
def test_category_with_list_shows_second_select_box(category):
    at = AppTest.from_file(APP).run()
    at.selectbox(key="Hauptdiagnose-Kategorie").select(category).run()
    assert len(at.selectbox) == len(OPTIONS) + 1
    assert at.selectbox[-1].label == "Hauptdiagnose"
    assert at.selectbox[-1].options == DIAGNOSES[category]


@pytest.mark.parametrize("category", [c for c, v in DIAGNOSES.items() if v is None])
def test_null_category_shows_no_second_select_box(category):
    at = AppTest.from_file(APP).run()
    at.selectbox(key="Hauptdiagnose-Kategorie").select(category).run()
    assert len(at.selectbox) == len(OPTIONS)


def test_switching_category_updates_second_select_box():
    at = AppTest.from_file(APP).run()
    at.selectbox(key="Hauptdiagnose-Kategorie").select("Neoplasien").run()
    at.selectbox(key="Hauptdiagnose-Kategorie").select("Infektionen").run()
    assert at.selectbox[-1].options == DIAGNOSES["Infektionen"]
    assert at.selectbox[-1].value is None

    at.selectbox(key="Hauptdiagnose-Kategorie").select("nicht beurteilbar").run()
    assert len(at.selectbox) == len(OPTIONS)


def test_nothing_is_preselected():
    at = AppTest.from_file(APP).run()
    assert all(box.value is None for box in at.selectbox)
    at.selectbox(key="Hauptdiagnose-Kategorie").select("Neoplasien").run()
    assert at.selectbox[-1].value is None
