"""Keyword search engine: chunking, light stemming and BM25 ranking (standard library only)."""
import html
import math
import re
from dataclasses import dataclass

STOP = {
    "a", "an", "the", "is", "are", "was", "were", "be", "of", "to", "in", "on", "at", "by", "and", "or",
    "what", "when", "where", "which", "how", "who", "why", "for", "does", "do", "did", "can", "i", "my",
    "me", "it", "its", "this", "that", "with", "from", "as", "per", "there", "any", "get", "gets",
    "must", "should", "will", "would", "may", "many", "much", "often", "have", "has", "during", "about",
}
MAX_CHUNK = 600  # characters; longer paragraphs are split into sentence groups


def stem(word):
    """Very small suffix stripper so 'leaves' matches 'leave' and 'working' matches 'work'."""
    for suffix in ("ing", "ed", "es", "s"):
        if word.endswith(suffix) and len(word) - len(suffix) >= 3:
            word = word[: -len(suffix)]
            break
    if word.endswith("e") and len(word) > 3:  # leave / leaves / leaving all become "leav"
        word = word[:-1]
    return word


def tokens(text):
    """Stemmed, stop-word-free tokens in order (duplicates kept)."""
    return [stem(w) for w in re.findall(r"\w+", text.lower()) if w not in STOP]


def words(text):
    return set(tokens(text))


@dataclass
class Result:
    text: str
    score: float
    source: str = ""
    matched: tuple = ()


def chunks(document):
    """Split text into paragraph chunks; very long paragraphs are cut at sentence ends."""
    out = []
    for para in re.split(r"\n\s*\n", document.replace("\r\n", "\n")):
        para = para.strip()
        if not para:
            continue
        if len(para) <= MAX_CHUNK:
            out.append(para)
            continue
        current = ""
        for sentence in re.split(r"(?<=[.!?])\s+", para):
            if current and len(current) + len(sentence) > MAX_CHUNK:
                out.append(current.strip())
                current = ""
            current += sentence + " "
        if current.strip():
            out.append(current.strip())
    return out


def rank(corpus, question, top=3, k1=1.5, b=0.75):
    """Rank chunks from {source_name: text} with BM25. Returns a list of Result (best first)."""
    query = set(tokens(question))
    if not query:
        return []
    items = [(name, c) for name, text in corpus.items() for c in chunks(text)]
    if not items:
        return []
    docs = [tokens(c) for _, c in items]
    avg_len = sum(len(d) for d in docs) / len(docs) or 1
    n = len(docs)
    results = []
    for (name, chunk), doc in zip(items, docs):
        matched = query & set(doc)
        if not matched:
            continue
        score = 0.0
        for term in matched:
            df = sum(1 for d in docs if term in d)
            idf = math.log(1 + (n - df + 0.5) / (df + 0.5))
            tf = doc.count(term)
            score += idf * tf * (k1 + 1) / (tf + k1 * (1 - b + b * len(doc) / avg_len))
        shown = sorted({w for w in re.findall(r"\w+", chunk.lower()) if stem(w) in matched})
        results.append(Result(chunk, round(score, 3), name, tuple(shown)))
    results.sort(key=lambda r: r.score, reverse=True)
    return results[:top]


def search(document, question, top=3):
    """Single-document convenience wrapper: returns the matching paragraphs as strings."""
    return [r.text for r in rank({"document": document}, question, top)]


def highlight(text, question):
    """HTML-escape text and wrap words that match the question in <mark>."""
    query = set(tokens(question))

    def mark(m):
        word = m.group(0)
        return f"<mark>{word}</mark>" if stem(word.lower()) in query else word

    return re.sub(r"\w+", mark, html.escape(text))
