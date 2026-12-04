#This is the UI of the project
#Input: takes in the category input
#Output: outputs the top 5 products based on category

import os
import streamlit as st
import sys
sys.path.append("src")
from pipeline import run_pipeline

if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

if not st.session_state.authenticated:
    password = st.text_input("Enter password", type="password")
    if st.button("Login"):
        if password == os.environ.get("APP_PASSWORD", ""):
            st.session_state.authenticated = True
            st.rerun()
        else:
            st.error("Incorrect password")
    st.stop()

if "search_count" not in st.session_state:
    st.session_state.search_count = 0

if st.session_state.search_count >= 3:
    st.warning("Search limit reached for this session.")
    st.stop()

st.title("SocialSignals")
st.subheader("Discover trending products before your competitors")

category = st.text_input("Enter a product category to analyze")

if st.button("Find Trends"):
    if category:
        with st.spinner("Analyzing social signals..."):
            try:
                results = run_pipeline(category)
            except Exception as e:
                st.error(f"Something went wrong running the pipeline: {e}")
                st.stop()
            st.session_state.search_count += 1

        if not results["recommendations"]:
            st.info("No specific products found in recent posts for that category. Try a broader one.")
            st.stop()

        st.subheader("Top Product Recommendations")
        for rec in results["recommendations"]:
            with st.container():
                st.markdown(f"### #{rec['rank']}: {rec['product']}")
                st.markdown(f"**Tier:** {rec['tier']}")
                st.markdown(f"**Type:** {rec['product_type']}")
                st.markdown(f"**Description:** {rec['product_description']}")
                st.markdown(f"**Why:** {rec['reason']}")
                st.divider()