import re

STOP = {"a","an","the","is","are","was","of","to","in","on","and","or","what","how","who","for","does","do"}

def words(text):
    return set(re.findall(r"\w+", text.lower())) - STOP

def search(document, question, top=3):
    query = words(question)
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", document.replace("\r\n", "\n")) if p.strip()]
    scored = [(len(query & words(p)), p) for p in paragraphs]
    scored.sort(key=lambda s: s[0], reverse=True)
    return [p for score, p in scored if score > 0][:top]
