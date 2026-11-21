from pathlib import Path

from streamlit.testing.v1 import AppTest

SRC = Path(__file__).parent.parent / "src"
APP = str(SRC / "app.py")
CSV = Path(__file__).parent / "data" / "reader_study_trial_samples.csv"


def uploaded_app():
    at = AppTest.from_file(APP).run()
    at.file_uploader[0].upload("samples.csv", CSV.read_bytes()).run()
    return at