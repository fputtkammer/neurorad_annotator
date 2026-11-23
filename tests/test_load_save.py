import json
from pathlib import Path

import pandas as pd
from streamlit.testing.v1 import AppTest

from utils import APP, CSV, RESULT, SRC, uploaded_app

OPTIONS = json.loads((SRC / "reader_study_options.json").read_text(encoding="utf-8"))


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


def test_initial_selection_is_saved_without_user_input():
    at = uploaded_app()
    assert not at.exception
    assert json.loads(RESULT.read_text(encoding="utf-8")) == {
        "Zuweisung": "Wirbelsäulenchirurgie (Neurochirurgie oder Orthopädie)",
        "Triage": "4 Kein Handlungsbedarf (–)",
        "Hauptdiagnose-Kategorie": "Spinale degenerative Erkrankungen",
        "Hauptdiagnose": "Ossifikation des hinteren Längsbandes (OPLL)",
    }


def test_user_selection_is_saved_automatically():
    at = uploaded_app()
    at.selectbox(key="Triage").select(at.selectbox(key="Triage").options[0]).run()
    assert not at.exception
    assert json.loads(RESULT.read_text(encoding="utf-8")) == {
        "Zuweisung": "Wirbelsäulenchirurgie (Neurochirurgie oder Orthopädie)",
        "Triage": at.selectbox(key="Triage").options[0],
        "Hauptdiagnose-Kategorie": "Spinale degenerative Erkrankungen",
        "Hauptdiagnose": "Ossifikation des hinteren Längsbandes (OPLL)",
    }


def test_existing_save_file_overrides_csv_on_startup():
    saved = {
        "Zuweisung": "Neurologie",
        "Triage": "1 Kritisch (Sofort)",
        "Hauptdiagnose-Kategorie": "Infektionen",
        "Hauptdiagnose": OPTIONS["Hauptdiagnose-Kategorie"]["Infektionen"][0],
    }
    RESULT.parent.mkdir(exist_ok=True)
    RESULT.write_text(json.dumps(saved), encoding="utf-8")
    at = uploaded_app()
    assert not at.exception
    assert at.selectbox(key="Zuweisung").value == saved["Zuweisung"]
    assert at.selectbox(key="Triage").value == saved["Triage"]
    assert at.selectbox(key="Hauptdiagnose-Kategorie").value == saved["Hauptdiagnose-Kategorie"]
    assert at.selectbox[-1].value == saved["Hauptdiagnose"]
    assert json.loads(RESULT.read_text(encoding="utf-8")) == saved


def test_changing_any_select_box_saves_in_callback(monkeypatch):
    at = uploaded_app()
    writes = []
    write_text = Path.write_text

    def record_write(path, data, *args, **kwargs):
        writes.append((path, data))
        return write_text(path, data, *args, **kwargs)

    monkeypatch.setattr(Path, "write_text", record_write)
    expected = json.loads(RESULT.read_text(encoding="utf-8"))
    # Changing the category shows the diagnosis select box of the new category, so it is changed last.
    for name in ["Zuweisung", "Triage", "Hauptdiagnose-Kategorie", "Hauptdiagnose"]:
        select_box = at.selectbox[-1] if name == "Hauptdiagnose" else at.selectbox(key=name)
        assert select_box.value != select_box.options[0]
        writes.clear()
        select_box.select(select_box.options[0]).run()
        assert not at.exception
        expected[name] = select_box.options[0]
        if name == "Hauptdiagnose-Kategorie":
            expected["Hauptdiagnose"] = None
        # One write from the on_change callback, one from the end of the run, both with the same content.
        assert [path for path, _ in writes] == [RESULT, RESULT]
        assert writes[0][1] == writes[1][1]
        assert json.loads(writes[0][1]) == expected
        assert json.loads(RESULT.read_text(encoding="utf-8")) == expected


def test_upload_loads_last_saved_record():
    records = pd.read_csv(CSV, sep=";", encoding="utf-8-sig")
    saved = {
        "Zuweisung": "Neurologie",
        "Triage": "1 Kritisch (Sofort)",
        "Hauptdiagnose-Kategorie": "Infektionen",
        "Hauptdiagnose": OPTIONS["Hauptdiagnose-Kategorie"]["Infektionen"][0],
    }
    RESULT.parent.mkdir(exist_ok=True)
    for index in [0, 3]:
        record = records.iloc[index]
        (RESULT.parent / f"{record['id']}_{record['patient']}.json").write_text(json.dumps(saved), encoding="utf-8")
    at = uploaded_app()
    assert not at.exception
    assert at.text[0].value == records.iloc[3]["report"]
    assert at.text[1].value == "Anzeige von Bericht 4 / 10"
    assert at.selectbox(key="Zuweisung").value == saved["Zuweisung"]
    assert at.selectbox(key="Triage").value == saved["Triage"]
    assert at.selectbox(key="Hauptdiagnose-Kategorie").value == saved["Hauptdiagnose-Kategorie"]
    assert at.selectbox[-1].value == saved["Hauptdiagnose"]
