import streamlit as st
from src.query import ask
st.set_page_config(page_title="RAG Assistant", layout="wide")
st.title("Unofficial Guide to Graduate School Applications")
st.write("Ask questions based only on your document collection.")
question = st.text_input("Your question")
if st.button("Ask") and question:
    with st.spinner("Retrieving and generating answer..."):
        result = ask(question)
    st.subheader("Answer")
    st.write(result["answer"])
    st.subheader("Sources")
    for s in result["sources"]:
        st.write("•", s)