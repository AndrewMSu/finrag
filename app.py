import streamlit as st
import requests

st.set_page_config(page_title="FinRAG", layout="wide")

st.title("FinRAG - Financial Intelligence Engine")
st.markdown("Ask questions about company financails using SEC EDGAR filings.")

query = st.text_input("Ask a financial question")

selected_company = st.selectbox("Company", ["All", "Apple", "Microsoft", "Google", "Amazon", "Meta"])



if st.button("Analyze"):
    with st.spinner("Analyzing..."):
        full_query = f"{query} {selected_company}" if selected_company != "All" else query
        response = requests.get(f"http://localhost:8080/query?q={full_query}")

    if response.status_code != 200:
        st.error("API error — make sure FastAPI and vLLM are running")
    else:
        result = response.json()

        company_name = result.get("company")
        summary = result.get("summary")
        sentiment = result.get("sentiment")
        risks = result.get("risks")

        st.header(company_name)

        if sentiment == "positive":
            st.success(f"Sentiment: {sentiment}")
        elif sentiment == "negative":
            st.error(f"Sentiment: {sentiment}")
        else:
            st.warning(f"Sentiment: {sentiment}")

        st.subheader("Summary")
        st.write(summary)

        st.subheader("Risks")
        for i, risk in enumerate(risks, 1):
            st.write(f"{i}. {risk}")
