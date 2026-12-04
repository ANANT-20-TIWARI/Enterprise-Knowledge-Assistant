import streamlit as st
from search import search

st.title("Enterprise Knowledge Assistant")
file = st.file_uploader("Upload a .txt document", type="txt")
question = st.text_input("Ask a question")

if st.button("Search"):
    if not file or not question.strip():
        st.warning("Upload a document and type a question.")
    elif file.size > 2_000_000:
        st.error("File must be under 2 MB.")
    else:
        try:
            results = search(file.getvalue().decode("utf-8-sig"), question)
        except UnicodeDecodeError:
            st.error("File must be UTF-8 text.")
        else:
            if not results:
                st.info("No matching paragraph found.")
            for r in results:
                st.text(r)
                st.divider()
