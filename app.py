import streamlit as st

from loaders import SUPPORTED, to_text
from search import chunks, highlight, rank

MAX_BYTES = 5_000_000
MAX_FILES = 10

st.set_page_config(page_title="Enterprise Knowledge Assistant", page_icon="🔎", layout="centered")
st.markdown(
    """
    <style>
    .block-container {padding-top: 2rem; max-width: 820px;}
    mark {background: #fde68a; padding: 0 2px; border-radius: 3px;}
    .card {border: 1px solid #e5e7eb; border-radius: 12px; padding: 1rem 1.1rem; margin-bottom: .8rem;
           background: #fff; line-height: 1.55; overflow-wrap: anywhere;}
    .meta {color: #6b7280; font-size: .8rem; margin-bottom: .4rem;}
    .meta b {color: #2563eb;}
    @media (max-width: 640px) {.block-container {padding: 1rem .8rem;} h1 {font-size: 1.6rem !important;}}
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("🔎 Knowledge Assistant")
st.write("Ask a question and get the most relevant passages from your documents, with the answer words highlighted.")

with st.form("search"):
    files = st.file_uploader(
        f"Upload documents ({', '.join('.' + e for e in SUPPORTED)})",
        type=list(SUPPORTED),
        accept_multiple_files=True,
    )
    sample = st.checkbox("Use sample document instead")
    question = st.text_input("Ask a question", placeholder="How many leaves do employees get?")
    top = st.slider("Number of results", 1, 10, 3)
    submitted = st.form_submit_button("Search", type="primary", use_container_width=True)

if submitted:
    corpus, errors = {}, []
    if sample:
        corpus["demo.txt"] = open("demo.txt", encoding="utf-8").read()
    else:
        if len(files) > MAX_FILES:
            errors.append(f"Please upload at most {MAX_FILES} files.")
        for f in files[:MAX_FILES]:
            if f.size > MAX_BYTES:
                errors.append(f"{f.name}: file must be under 5 MB.")
                continue
            try:
                corpus[f.name] = to_text(f.name, f.getvalue())
            except ValueError as e:
                errors.append(str(e))
    for e in errors:
        st.error(e)

    if not question.strip():
        st.warning("Type a question.")
    elif not corpus:
        if not errors:
            st.warning("Upload at least one document or tick the sample option.")
    else:
        results = rank(corpus, question, top)
        total = sum(len(chunks(t)) for t in corpus.values())
        st.markdown(
            f'<div class="meta">{len(corpus)} document(s) · {total} passages searched · '
            f'<b>{len(results)} match(es)</b></div>',
            unsafe_allow_html=True,
        )
        if not results:
            st.info("No matching passage found. Try different or fewer words.")
        for n, r in enumerate(results, 1):
            st.markdown(
                f'<div class="card"><div class="meta">Result {n} · <b>{r.source}</b> · '
                f'relevance {r.score:.2f} · matched: {", ".join(r.matched)}</div>'
                f"{highlight(r.text, question)}</div>",
                unsafe_allow_html=True,
            )
        if results:
            export = "\n\n".join(f"[{r.source}] {r.text}" for r in results)
            st.download_button("Download results (.txt)", export, "results.txt", use_container_width=True)

with st.expander("How it works"):
    st.markdown(
        "1. Files are converted to text and split into passages.\n"
        "2. Common words are dropped and word endings are trimmed, so *leaves* matches *leave*.\n"
        "3. Passages are ranked with **BM25**, a standard keyword-relevance formula. Rare words count for more.\n\n"
        "Limits: keyword matching only (no AI model yet); scanned PDFs have no text to search."
    )
st.caption("Public demo: do not upload confidential files.")
