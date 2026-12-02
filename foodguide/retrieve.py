"""Local hybrid retriever: character TF-IDF plus BM25. No network and no API key."""

from __future__ import annotations

import math
import re
from dataclasses import dataclass

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from foodguide.knowledge import Chunk

# Telugu vowel signs are Unicode marks, so a plain \w split breaks words into consonants.
_TOKEN = re.compile(r"[0-9]+|[a-z]+|[\u0c00-\u0c7f]+")
_EN_STOP = {
    "a", "an", "the", "is", "are", "was", "were", "be", "to", "of", "and", "or",
    "in", "on", "at", "for", "with", "what", "which", "who", "how", "should",
    "can", "i", "do", "does", "my", "your", "me", "we", "it", "this", "that",
    "from", "by", "about", "into", "if", "when", "where", "kind", "use",
}


def tokenize(text: str) -> list[str]:
    lowered = (
        text.lower()
        .replace("°", " ")
        .replace("%", " percent ")
        .replace("\u200c", "")
        .replace("\u200d", "")
    )
    return [tok for tok in _TOKEN.findall(lowered) if tok not in _EN_STOP]


def detect_language(text: str, default: str = "") -> str:
    """Return 'te', 'en', or default when the script is not clear."""
    telugu = sum(1 for ch in text if "\u0c00" <= ch <= "\u0c7f")
    latin = sum(1 for ch in text if "a" <= ch.lower() <= "z")
    if telugu >= 8 and telugu >= latin * 0.35:
        return "te"
    if latin >= 8 and latin > telugu:
        return "en"
    if telugu > latin:
        return "te"
    if latin > telugu:
        return "en"
    return default


class BM25:
    def __init__(self, docs: list[list[str]], k1: float = 1.5, b: float = 0.75) -> None:
        self.docs = docs
        self.k1 = k1
        self.b = b
        self.n = len(docs)
        self.df: dict[str, int] = {}
        total = 0
        for doc in docs:
            total += len(doc)
            for term in set(doc):
                self.df[term] = self.df.get(term, 0) + 1
        self.avgdl = (total / self.n) if self.n else 0.0
        self.idf = {
            term: math.log(1 + (self.n - freq + 0.5) / (freq + 0.5))
            for term, freq in self.df.items()
        }

    def score_all(self, query: list[str]) -> list[float]:
        scores: list[float] = []
        for doc in self.docs:
            scores.append(self._score_doc(query, doc))
        return scores

    def _score_doc(self, query: list[str], doc: list[str]) -> float:
        if not doc or self.avgdl == 0:
            return 0.0
        tf: dict[str, int] = {}
        for term in doc:
            tf[term] = tf.get(term, 0) + 1
        dl = len(doc)
        total = 0.0
        seen: set[str] = set()
        for term in query:
            if term in seen or term not in tf:
                seen.add(term)
                continue
            seen.add(term)
            freq = tf[term]
            denom = freq + self.k1 * (1 - self.b + self.b * dl / self.avgdl)
            total += self.idf.get(term, 0.0) * freq * (self.k1 + 1) / denom
        return total


@dataclass(frozen=True)
class Hit:
    chunk: Chunk
    score: float
    tfidf: float
    bm25: float


class _LangIndex:
    def __init__(self, chunks: list[Chunk]) -> None:
        self.chunks = chunks
        corpus = [chunk.search_text for chunk in chunks]
        self.vectorizer = TfidfVectorizer(
            analyzer="char_wb",
            ngram_range=(3, 5),
            min_df=1,
            sublinear_tf=True,
        )
        self.matrix = self.vectorizer.fit_transform(corpus) if corpus else None
        self.bm25 = BM25([tokenize(text) for text in corpus])

    def search(self, query: str, k: int) -> list[Hit]:
        if not self.chunks or self.matrix is None:
            return []
        q_vec = self.vectorizer.transform([query])
        tfidf_scores = cosine_similarity(q_vec, self.matrix).ravel()
        bm25_raw = self.bm25.score_all(tokenize(query))
        q_tokens = set(tokenize(query))
        hits: list[Hit] = []
        for index, chunk in enumerate(self.chunks):
            title_tokens = set(tokenize(f"{chunk.title} {chunk.keywords}"))
            overlap = (len(q_tokens & title_tokens) / len(q_tokens)) if q_tokens else 0.0
            # Saturate BM25. Dividing by the best score made a weak query look perfect.
            raw = bm25_raw[index]
            bm25_norm = raw / (raw + 8.0)
            blended = 0.78 * float(tfidf_scores[index]) + 0.12 * bm25_norm + 0.10 * overlap
            hits.append(
                Hit(
                    chunk=chunk,
                    score=blended,
                    tfidf=float(tfidf_scores[index]),
                    bm25=bm25_norm,
                )
            )
        hits.sort(key=lambda hit: hit.score, reverse=True)
        return hits[:k]


class Retriever:
    def __init__(self, chunks: list[Chunk]) -> None:
        self.chunks = list(chunks)
        self._indexes = {
            "en": _LangIndex([c for c in chunks if c.lang == "en"]),
            "te": _LangIndex([c for c in chunks if c.lang == "te"]),
        }

    def search(self, query: str, lang: str, k: int = 3) -> list[Hit]:
        if lang not in self._indexes:
            raise ValueError(f"Unsupported language: {lang}")
        query = " ".join(query.split())
        if not query:
            return []
        return self._indexes[lang].search(query, k)
