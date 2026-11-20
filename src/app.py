import json
from pathlib import Path

import streamlit as st

options = json.loads((Path(__file__).parent / "reader_study_options.json").read_text(encoding="utf-8"))

for name, values in options.items():
    if isinstance(values, dict):
        category = st.selectbox(name, list(values), index=None, key=name)
        if category is not None and values[category] is not None:
            st.selectbox("Hauptdiagnose", values[category], index=None, key=f"{name}_{category}")
    else:
        st.selectbox(name, values, index=None, key=name)
