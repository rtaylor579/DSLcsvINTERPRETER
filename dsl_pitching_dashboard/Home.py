import os
import streamlit as st
from utils.ui import app_header, chip
from utils.i18n import t, language_selector
from utils import data_io

st.set_page_config(page_title="CLIFFY", page_icon="⚾", layout="wide")
app_header()
language_selector()

st.subheader(t("home.data_source"))
st.write(t("home.no_db"))

with st.expander(t("home.schemas"), expanded=False):
    schemas = data_io.expected_schemas()
    for fname, cols in schemas.items():
        st.code(f"{fname}:\n" + "\n".join(cols))

# Allow two options: folder path (for local runs) OR direct uploads (for web-deployed use)
mode = st.radio(t("home.mode"), [t("home.mode.folder"), t("home.mode.upload")], horizontal=True)

if "data_store" not in st.session_state:
    st.session_state["data_store"] = {}

if mode == t("home.mode.folder"):
    folder = st.text_input(t("home.folder.label"), value=r"C:\SmithMachine\out")
    col1, col2 = st.columns([1, 1])
    with col1:
        if st.button(t("home.folder.load"), type="primary"):
            st.session_state["data_store"] = data_io.read_data_folder(folder)
            st.success(f"{t('home.loaded')} '{folder}'. {t('home.success.switch')}")
    with col2:
        if st.button("Clear Cache & Reload"):
            st.cache_data.clear()
            st.session_state["data_store"] = data_io.read_data_folder(folder)
            st.success("Cache cleared and data reloaded!")
            st.info("If you recently regenerated your CSV files, this ensures fresh data is loaded.")
else:
    st.write(t("home.upload.tip"))
    schemas = data_io.expected_schemas()
    uploads = {}
    for fname in schemas.keys():
        uploads[fname] = st.file_uploader(f"Upload {fname}", type=["csv"], accept_multiple_files=False)
    if st.button(t("home.upload.use")):
        for k, up in uploads.items():
            if up is not None:
                st.session_state["data_store"][k] = data_io.load_csv(up)
        st.success("Uploaded CSVs stored in memory. Switch pages to explore.")

# Quick peek
if st.session_state["data_store"]:
    st.markdown("### " + t("home.quick_peek"))
    cols = st.columns(4)
    i = 0
    for k, df in st.session_state["data_store"].items():
        with cols[i % 4]:
            chip(f"{k}: {len(df):,} rows")
        i += 1

st.info(t("home.navigate_tip"))
