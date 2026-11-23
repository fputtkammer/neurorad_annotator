import json

from utils import RESULT, SRC, uploaded_app


def test_previous_disabled_on_first_record():
    at = uploaded_app()
    assert at.button(key="previous").disabled
    assert not at.button(key="next").disabled


def test_next_shows_second_record_from_csv():
    at = uploaded_app()
    at.button(key="next").click().run()
    assert not at.exception
    assert at.text[0].value == "placeholder_text 1"
    assert at.selectbox(key="Zuweisung").value == "Neurochirurgie"
    assert at.selectbox(key="Triage").value.startswith("3 Routine")
    assert at.selectbox(key="Hauptdiagnose-Kategorie").value == "Neoplasien"
    assert at.selectbox[-1].value.startswith("Dysembryoplastischer neuroepithelialer Tumor")
    assert not at.button(key="previous").disabled


def test_next_disabled_on_last_record():
    at = uploaded_app()
    for _ in range(9):
        at.button(key="next").click().run()
    assert at.text[0].value == "placeholder_text 9"
    assert at.button(key="next").disabled


def test_previous_restores_saved_selection():
    at = uploaded_app()
    at.selectbox(key="Hauptdiagnose-Kategorie").select("Infektionen").run()
    at.selectbox[-1].select(at.selectbox[-1].options[0]).run()
    diagnosis = at.selectbox[-1].value
    at.button(key="next").click().run()
    at.button(key="previous").click().run()
    assert not at.exception
    assert at.text[0].value.startswith("MRT Schädel nativ und mit KM vom 03.2025")
    assert at.selectbox(key="Hauptdiagnose-Kategorie").value == "Infektionen"
    assert at.selectbox[-1].value == diagnosis
    assert json.loads(RESULT.read_text(encoding="utf-8"))["Hauptdiagnose"] == diagnosis



def test_next_restores_saved_selection():
    at = uploaded_app()
    at.button(key="next").click().run()
    at.selectbox(key="Hauptdiagnose-Kategorie").select("Infektionen").run()
    at.selectbox[-1].select(at.selectbox[-1].options[0]).run()
    diagnosis = at.selectbox[-1].value
    at.button(key="previous").click().run()
    at.button(key="next").click().run()
    assert not at.exception
    assert at.text[0].value == "placeholder_text 1"
    assert at.selectbox(key="Hauptdiagnose-Kategorie").value == "Infektionen"
    assert at.selectbox[-1].value == diagnosis
    saved = json.loads((SRC.parent / "results" / "S-KPSVZ2YK7R_P-B2SEE2CWGI.json").read_text(encoding="utf-8"))
    assert saved["Hauptdiagnose"] == diagnosis

def test_diagnosis_does_not_carry_over_to_next_record():
    at = uploaded_app()
    at.selectbox(key="Hauptdiagnose-Kategorie").select("Infektionen").run()
    at.selectbox[-1].select(at.selectbox[-1].options[0]).run()
    at.button(key="next").click().run()
    at.selectbox(key="Hauptdiagnose-Kategorie").select("Infektionen").run()
    assert at.selectbox[-1].value is None


def test_status_shows_saved_count_and_current_record():
    at = uploaded_app()
    assert at.get("progress")[0].proto.text == "1 / 10 gespeichert"
    assert at.text[1].value == "Anzeige von Bericht 1 / 10"
    at.button(key="next").click().run()
    at.button(key="next").click().run()
    assert not at.exception
    assert at.get("progress")[0].proto.text == "3 / 10 gespeichert"
    assert at.text[1].value == "Anzeige von Bericht 3 / 10"
    at.button(key="previous").click().run()
    assert at.get("progress")[0].proto.text == "3 / 10 gespeichert"
    assert at.text[1].value == "Anzeige von Bericht 2 / 10"


def test_next_disabled_without_main_diagnosis():
    at = uploaded_app()
    at.selectbox(key="Hauptdiagnose-Kategorie").select("Infektionen").run()
    assert at.selectbox[-1].value is None
    assert at.button(key="next").disabled
    at.selectbox[-1].select(at.selectbox[-1].options[0]).run()
    assert not at.exception
    assert not at.button(key="next").disabled
    at.selectbox(key="Hauptdiagnose-Kategorie").select("nicht beurteilbar").run()
    assert not at.exception
    assert not at.button(key="next").disabled
