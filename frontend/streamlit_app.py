import os
import requests
import streamlit as st

st.set_page_config(page_title="Multi-Agent Research", page_icon="🔎", layout="wide")
st.title("🔎 Multi-Agent Research System")
st.caption("A LangGraph team that plans, researches, analyzes, reviews sources, and writes a cited report.")

api_url = os.getenv("API_BASE_URL", "http://127.0.0.1:8000").rstrip("/")
question = st.text_area(
    "What would you like to research?",
    placeholder="Example: How are small businesses adopting AI agents for customer support?",
    height=120,
)
max_results = st.slider("Maximum web sources", min_value=1, max_value=10, value=6)

if st.button("Run research", type="primary", disabled=len(question.strip()) < 8):
    with st.spinner("The research team is working. This may take a few minutes on CPU..."):
        try:
            response = requests.post(
                f"{api_url}/research",
                json={"question": question.strip(), "max_results": max_results},
                timeout=900,
            )
            response.raise_for_status()
            data = response.json()
            st.session_state["research_result"] = data
        except requests.RequestException as exc:
            st.error(f"Could not reach the API: {exc}. Start it with uvicorn api.main:app --reload.")

result = st.session_state.get("research_result")
if result:
    st.divider()
    st.markdown(result.get("report", "No report returned."))
    with st.expander("Research workflow details"):
        st.subheader("Research plan")
        st.write(result.get("plan", ""))
        st.subheader("Analysis")
        st.write(result.get("analysis", ""))
        st.subheader("Source review")
        st.write(result.get("verification", ""))
        if result.get("errors"):
            st.warning("\\n".join(result["errors"]))
    st.subheader("Retrieved sources")
    for index, source in enumerate(result.get("sources", []), 1):
        st.markdown(f"{index}. [{source['title']}]({source['url']})")
        if source.get("content"):
            st.caption(source["content"][:400])
    st.download_button(
        "Download report",
        data=result.get("report", ""),
        file_name="research_report.md",
        mime="text/markdown",
    )
