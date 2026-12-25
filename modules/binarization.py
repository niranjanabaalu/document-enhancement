# modules/binarization.py
"""Binarization module placeholder.
Implemented binarization algorithms will be added in Phase 4.
"""
import streamlit as st
from utils import state

def run_page():
    if st.session_state.get(state.ORIGINAL) is None:
        st.warning("Please upload an image in the *Document Upload* page first.")
        st.stop()
    st.header("Binarization (Phase 4 placeholder)")
    st.info("Binarization methods will be available after Phase 4 implementation.")

