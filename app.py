import streamlit as st
from search import search, words

st.title("Enterprise Knowledge Assistant")
st.caption("Public demo: do not upload confidential files.")
sample = st.checkbox("Use sample document")
file = st.file_uploader("Upload a .txt document", type="txt")
question = st.text_input("Ask a question")

if st.button("Search"):
    if not (sample or file) or not question.strip():
        st.warning("Upload a document and type a question.")
    elif not sample and file.size > 2_000_000:
        st.error("File must be under 2 MB.")
    else:
        try:
            data = open("demo.txt", "rb").read() if sample else file.getvalue()
            results = search(data.decode("utf-8-sig"), question)
        except UnicodeDecodeError:
            st.error("File must be UTF-8 text.")
        else:
            if not results:
                st.info("No matching paragraph found.")
            for r in results:
                st.caption(f"Matching words: {len(words(question) & words(r))}")
                st.text(r)
                st.divider()
