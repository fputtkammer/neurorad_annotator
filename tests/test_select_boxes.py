import pytest
import json

from utils import uploaded_app, SRC

OPTIONS = json.loads((SRC / "reader_study_options.json").read_text(encoding="utf-8"))
DIAGNOSES = OPTIONS["Hauptdiagnose-Kategorie"]

def test_app_runs_without_exception():
    at = uploaded_app()
    assert not at.exception


def test_one_select_box_per_top_level_key():
    at = uploaded_app()
    assert [box.label for box in at.selectbox] == [*(f"**{name}**" for name in OPTIONS), "**Hauptdiagnose**"]
    assert at.selectbox(key="Zuweisung").options == OPTIONS["Zuweisung"]
    assert at.selectbox(key="Triage").options == OPTIONS["Triage"]
    assert at.selectbox(key="Hauptdiagnose-Kategorie").options == list(DIAGNOSES)


@pytest.mark.parametrize("category", [c for c, v in DIAGNOSES.items() if v is not None])
def test_category_with_list_shows_second_select_box(category):
    at = uploaded_app()
    at.selectbox(key="Hauptdiagnose-Kategorie").select(category).run()
    assert len(at.selectbox) == len(OPTIONS) + 1
    assert at.selectbox[-1].label == "**Hauptdiagnose**"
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


def test_only_selected_options_too_long_for_select_box_are_shown_as_text():
    at = uploaded_app()
    assert not at.exception
    # The selected category fits into its select box, Triage is never shown.
    assert [text.value for text in at.markdown] == [
        ":small[Ausgewählt: Wirbelsäulenchirurgie (Neurochirurgie oder Orthopädie)]",
        ":small[Ausgewählt: Ossifikation des hinteren Längsbandes (OPLL)]",
    ]
    at.selectbox(key="Hauptdiagnose-Kategorie").select("Demyelinisierende und entzündliche Erkrankungen").run()
    at.selectbox[-1].select("Neuromyelitis-optica-Spektrum-Erkrankung (NMOSD)").run()
    at.selectbox(key="Zuweisung").select("Neurologie").run()
    assert not at.exception
    assert [text.value for text in at.markdown] == [
        ":small[Ausgewählt: Demyelinisierende und entzündliche Erkrankungen]",
        ":small[Ausgewählt: Neuromyelitis-optica-Spektrum-Erkrankung (NMOSD)]",
    ]
