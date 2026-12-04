import streamlit as st
from search import search, words

st.set_page_config(page_title="Enterprise Knowledge Assistant", page_icon="🔎")
st.title("🔎 Knowledge Assistant")
st.write("Find the most relevant paragraphs in a text document.")

with st.form("search"):
    file = st.file_uploader("Upload a .txt document", type="txt")
    sample = st.checkbox("Use sample document instead")
    question = st.text_input("Ask a question", placeholder="When does the office open?")
    submitted = st.form_submit_button("Search", type="primary", use_container_width=True)

if submitted:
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
            for number, result in enumerate(results, 1):
                with st.container(border=True):
                    st.caption(f"Result {number} · Matching words: {len(words(question) & words(result))}")
                    st.text(result)

with st.expander("How it works"):
    st.write("Common words are removed, then paragraphs are ranked by how many question words they contain.")
st.caption("Public demo: do not upload confidential files.")
