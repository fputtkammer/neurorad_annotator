import json
from pathlib import Path

import pandas as pd
import streamlit as st

st.set_page_config(layout="wide")

options = json.loads((Path(__file__).parent / "reader_study_options.json").read_text(encoding="utf-8"))
diagnoses = options["Hauptdiagnose-Kategorie"]

if "report" not in st.session_state:
    uploaded = st.file_uploader("Reader study CSV", type="csv")
    if uploaded is None:
        st.stop()
    record = pd.read_csv(uploaded, sep=";", encoding="utf-8-sig").iloc[0]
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
    st.session_state.report = record["report"]
    st.session_state.save_name = f"{record['id']}_{record['patient']}.json"
    st.rerun()

with st.container(horizontal=True):
    with st.container(height=600):
        st.text(st.session_state.report)
    with st.container(width=300):
        selection = {}
        for name, values in options.items():
            if isinstance(values, dict):
                category = st.selectbox(name, list(values), index=None, key=name)
                selection[name] = category
                if category is not None and values[category] is not None:
                    selection["Hauptdiagnose"] = st.selectbox(
                        "Hauptdiagnose", values[category], index=None, key=f"{name}_{category}"
                    )
            else:
                selection[name] = st.selectbox(name, values, index=None, key=name)

# Every widget change reruns the script, so the selection is saved on each change.
results = Path(__file__).parent.parent / "results"
results.mkdir(exist_ok=True)
(results / st.session_state.save_name).write_text(json.dumps(selection, ensure_ascii=False, indent=2), encoding="utf-8")
