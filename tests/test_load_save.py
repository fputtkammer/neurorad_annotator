import json

from streamlit.testing.v1 import AppTest

from utils import APP, RESULT, uploaded_app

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

