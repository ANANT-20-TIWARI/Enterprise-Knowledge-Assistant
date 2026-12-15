# Enterprise Knowledge Assistant

A document search web app. Upload one or more files, ask a question, and get the most relevant passages with the matching words highlighted.

**Live demo:** https://anant-20-tiwari-enterprise-knowledge-assistant-app-nvujuv.streamlit.app/

## Features
- Upload up to 10 files: `.txt`, `.md`, `.pdf` (with selectable text) and `.docx`, up to 5 MB each
- **BM25** ranking (rare words count more), light stemming (*leaves* matches *leave*) and stop-word removal
- Long paragraphs are split into passages; results show their source file, relevance score and matched words
- Highlighted matches, summary metrics, adjustable result count and a download button for the results
- Responsive layout; built-in sample document

## Structure
| File | Purpose |
|---|---|
| `app.py` | Streamlit user interface |
| `search.py` | Chunking, stemming, BM25 ranking, highlighting (standard library only) |
| `loaders.py` | Converts uploaded files to text |
| `test_search.py` | Unit tests |
| `demo.txt` | Sample HR document |

## Run
```
pip install -r requirements.txt
streamlit run app.py
```

## Test
```
python -m unittest
```

## Limitations
Keyword matching only: it does not understand meaning or synonyms. Scanned PDFs have no text to search. RAG, LLMs and agents are not implemented yet. Public demo: do not upload confidential files.
