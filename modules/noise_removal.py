# modules/noise_removal.py
"""Noise removal module placeholder.
Will provide Gaussian, Median, and Bilateral filtering implementations in Phase 3.
"""
import streamlit as st
from utils import state

def run_page():
    if st.session_state.get(state.ORIGINAL) is None:
        st.warning("Please upload an image in the *Document Upload* page first.")
        st.stop()
    st.header("Noise Removal (Phase 3 placeholder)")
    st.info("Noise removal filters will be available after Phase 3 implementation.")

