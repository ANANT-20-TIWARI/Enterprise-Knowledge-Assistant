# Enterprise Knowledge Assistant

A document search web app: upload a text file, ask a question, and get the most relevant paragraphs (keyword search).

**Live demo:** https://anant-20-tiwari-enterprise-knowledge-assistant-app-nvujuv.streamlit.app/

## Run
`pip install -r requirements.txt`

`streamlit run app.py`

## Test
`python -m unittest`

## Limitations
UTF-8 .txt files up to 2 MB. Matches exact words only. RAG, LLMs and agents are not implemented yet.
