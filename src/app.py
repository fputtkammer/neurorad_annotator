import json
from pathlib import Path

import pandas as pd
import streamlit as st

st.set_page_config(layout="wide")

options = json.loads((Path(__file__).parent / "reader_study_options.json").read_text(encoding="utf-8"))
diagnoses = options["Hauptdiagnose-Kategorie"]
results = Path(__file__).parent.parent / "results"
# Options longer than this are cut off in a select box of the 300 px wide column.
max_length = 40


def save():
    selection = {name: st.session_state.get(name) for name in options}
    category = selection["Hauptdiagnose-Kategorie"]
    if category is not None and diagnoses[category] is not None:
        selection["Hauptdiagnose"] = st.session_state.get(f"Hauptdiagnose-Kategorie_{category}")
    results.mkdir(exist_ok=True)
    st.session_state.save_file.write_text(json.dumps(selection, ensure_ascii=False, indent=2), encoding="utf-8")


def load_record(index):
    record = st.session_state.records.iloc[index]
    st.session_state.index = index
    st.session_state.report = record["report"]
    st.session_state.save_file = results / f"{record['id']}_{record['patient']}.json"
    # Clear the diagnosis of every category so no value carries over from the previous record.
    st.session_state.update({f"Hauptdiagnose-Kategorie_{category}": None for category in diagnoses})
    if st.session_state.save_file.exists():
        saved = json.loads(st.session_state.save_file.read_text(encoding="utf-8"))
        st.session_state.update({name: saved.get(name) for name in options})
        st.session_state[f"Hauptdiagnose-Kategorie_{saved['Hauptdiagnose-Kategorie']}"] = saved.get("Hauptdiagnose")
    else:
        prediction = json.loads(record["prediction"])
        category = prediction["kategorie"]
        for key, value, choices in [
            ("Zuweisung", prediction["zuweisung"], options["Zuweisung"]),
            ("Triage", prediction["triage"], options["Triage"]),
            ("Hauptdiagnose-Kategorie", category, list(diagnoses)),
            (f"Hauptdiagnose-Kategorie_{category}", prediction["hauptdiagnose"], diagnoses.get(category) or []),
        ]:
            # Options may carry a suffix such as "4 Kein Handlungsbedarf (–)", so match by prefix.
            st.session_state[key] = next((choice for choice in choices if choice.startswith(value)), None)


if "records" not in st.session_state:
    uploaded = st.file_uploader("Reader study CSV", type="csv")
    if uploaded is None:
        st.stop()
    st.session_state.records = pd.read_csv(uploaded, sep=";", encoding="utf-8-sig")
    # Continue at the last record with a save file, or at the first record if none is saved yet.
    load_record(max(
        (index for index, record in enumerate(st.session_state.records.itertuples())
         if (results / f"{record.id}_{record.patient}.json").exists()),
        default=0,
    ))
    st.rerun()

with st.container(horizontal=True):
    with st.container(height=600):
        st.text(st.session_state.report)
    with st.container(width=300):
        records = st.session_state.records
        # The current record is saved at the end of this run, so it already counts as saved.
        saved = sum(
            (results / f"{record.id}_{record.patient}.json").exists()
            or results / f"{record.id}_{record.patient}.json" == st.session_state.save_file
            for record in records.itertuples()
        )
        st.progress(saved / len(records), text=f"{saved} / {len(records)} gespeichert")
        st.text(f"Anzeige von Bericht {st.session_state.index + 1} / {len(records)}")
        missing_diagnosis = False
        for name, values in options.items():
            if isinstance(values, dict):
                category = st.selectbox(f"**{name}**", list(values), key=name, on_change=save)
                if category is not None and len(category) > max_length:
                    st.markdown(f":small[Ausgewählt: {category}]")
                if category is not None and values[category] is not None:
                    diagnosis = st.selectbox(
                        "**Hauptdiagnose**", values[category], index=None, key=f"{name}_{category}", on_change=save
                    )
                    missing_diagnosis = diagnosis is None
                    if diagnosis is not None and len(diagnosis) > max_length:
                        st.markdown(f":small[Ausgewählt: {diagnosis}]")
            else:
                value = st.selectbox(f"**{name}**", values, key=name, on_change=save)
                if name != "Triage" and value is not None and len(value) > max_length:
                    st.markdown(f":small[Ausgewählt: {value}]")
        # Columns share the width equally, so both buttons have the same size.
        previous_column, next_column = st.columns(2)
        index = st.session_state.index
        previous_column.button("Previous", key="previous", width="stretch", disabled=index == 0,
                               on_click=load_record, args=(index - 1,))
        next_column.button("Next", key="next", width="stretch", disabled=index == len(records) - 1 or missing_diagnosis,
                           on_click=load_record, args=(index + 1,))

# Every widget change reruns the script, so the selection is also saved at the end of each run.
save()
