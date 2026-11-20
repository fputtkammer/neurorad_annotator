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
    st.rerun()

with st.container(horizontal=True):
    with st.container(height=600):
        st.text(st.session_state.report)
    with st.container(width=300):
        for name, values in options.items():
            if isinstance(values, dict):
                category = st.selectbox(name, list(values), index=None, key=name)
                if category is not None and values[category] is not None:
                    st.selectbox("Hauptdiagnose", values[category], index=None, key=f"{name}_{category}")
            else:
                st.selectbox(name, values, index=None, key=name)
