from streamlit.testing.v1 import AppTest

from utils import APP, uploaded_app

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