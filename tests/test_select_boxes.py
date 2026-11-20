import json
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

SRC = Path(__file__).parent.parent / "src"
APP = str(SRC / "app.py")
OPTIONS = json.loads((SRC / "reader_study_options.json").read_text(encoding="utf-8"))
DIAGNOSES = OPTIONS["Hauptdiagnose-Kategorie"]
CSV = Path(__file__).parent / "data" / "reader_study_trial_samples.csv"


def uploaded_app():
    at = AppTest.from_file(APP).run()
    at.file_uploader[0].upload("samples.csv", CSV.read_bytes()).run()
    return at


def test_app_runs_without_exception():
    at = uploaded_app()
    assert not at.exception


def test_one_select_box_per_top_level_key():
    at = uploaded_app()
    assert [box.label for box in at.selectbox] == [*OPTIONS, "Hauptdiagnose"]
    assert at.selectbox(key="Zuweisung").options == OPTIONS["Zuweisung"]
    assert at.selectbox(key="Triage").options == OPTIONS["Triage"]
    assert at.selectbox(key="Hauptdiagnose-Kategorie").options == list(DIAGNOSES)


@pytest.mark.parametrize("category", [c for c, v in DIAGNOSES.items() if v is not None])
def test_category_with_list_shows_second_select_box(category):
    at = uploaded_app()
    at.selectbox(key="Hauptdiagnose-Kategorie").select(category).run()
    assert len(at.selectbox) == len(OPTIONS) + 1
    assert at.selectbox[-1].label == "Hauptdiagnose"
    assert at.selectbox[-1].options == DIAGNOSES[category]


@pytest.mark.parametrize("category", [c for c, v in DIAGNOSES.items() if v is None])
def test_null_category_shows_no_second_select_box(category):
    at = uploaded_app()
    at.selectbox(key="Hauptdiagnose-Kategorie").select(category).run()
    assert len(at.selectbox) == len(OPTIONS)


def test_switching_category_updates_second_select_box():
    at = uploaded_app()
    at.selectbox(key="Hauptdiagnose-Kategorie").select("Neoplasien").run()
    at.selectbox(key="Hauptdiagnose-Kategorie").select("Infektionen").run()
    assert at.selectbox[-1].options == DIAGNOSES["Infektionen"]
    assert at.selectbox[-1].value is None

    at.selectbox(key="Hauptdiagnose-Kategorie").select("nicht beurteilbar").run()
    assert len(at.selectbox) == len(OPTIONS)


def test_start_page_shows_only_uploader():
    at = AppTest.from_file(APP).run()
    assert not at.exception
    assert len(at.file_uploader) == 1
    assert len(at.selectbox) == 0
    assert len(at.text) == 0

def test_upload_loads_first_record():
    at = uploaded_app()
    assert not at.exception
    assert len(at.file_uploader) == 0
    assert at.text[0].value.startswith("MRT Schädel nativ und mit KM vom 03.2025")
    assert at.selectbox(key="Hauptdiagnose-Kategorie").value == "Spinale degenerative Erkrankungen"
    assert at.selectbox[-1].value == "Ossifikation des hinteren Längsbandes (OPLL)"
    assert at.selectbox(key="Zuweisung").value == "Wirbelsäulenchirurgie (Neurochirurgie oder Orthopädie)"
    assert at.selectbox(key="Triage").value == "4 Kein Handlungsbedarf (–)"
