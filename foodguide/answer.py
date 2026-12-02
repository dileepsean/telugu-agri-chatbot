"""Turn retrieved notes into a cited answer. LLM wording is optional."""

from __future__ import annotations

import json
import re
import urllib.error
import urllib.request
from dataclasses import dataclass
from urllib.parse import unquote, urlparse

from foodguide import texts
from foodguide.knowledge import Chunk
from foodguide.retrieve import Hit, Retriever, detect_language

# Hybrid scores on this corpus. Real questions in eval/questions.json land at or above
# about 0.27. Off-topic probes land below about 0.13. The gap is the refusal line.
CONFIDENT_SCORE = 0.18
SHOW_NEAREST_SCORE = 0.10

_SENTENCE = re.compile(r"(?<=[.?!।])\s+")
_CHAR = re.compile(r"\s+")


@dataclass(frozen=True)
class LLMConfig:
    provider: str
    api_key: str
    model: str
    base_url: str | None = None


def choose_language(query: str, ui_lang: str) -> str:
    detected = detect_language(query, default="")
    if detected in ("te", "en"):
        return detected
    return ui_lang if ui_lang in ("te", "en") else "te"


def _char_grams(text: str, n: int = 4) -> set[str]:
    compact = _CHAR.sub(" ", text.lower())
    if len(compact) < n:
        return {compact} if compact else set()
    return {compact[i : i + n] for i in range(len(compact) - n + 1)}


def split_sentences(text: str) -> list[str]:
    flat = _CHAR.sub(" ", text).strip()
    parts = [part.strip(" -\n\t") for part in _SENTENCE.split(flat)]
    parts = [part for part in parts if len(part) >= 24]
    return parts or ([flat] if flat else [])


def select_sentences(query: str, body: str, limit: int = 4) -> list[str]:
    sentences = split_sentences(body)
    if not sentences:
        return []
    query_grams = _char_grams(query)
    scored: list[tuple[float, int]] = []
    for index, sentence in enumerate(sentences):
        grams = _char_grams(sentence)
        overlap = (len(query_grams & grams) / len(query_grams)) if query_grams else 0.0
        scored.append((overlap, index))
    scored.sort(key=lambda item: item[0], reverse=True)
    if scored[0][0] < 0.04:
        chosen = list(range(min(3, len(sentences))))
    else:
        chosen = sorted(index for _, index in scored[:limit])
    return [sentences[index] for index in chosen]


_LINK_NAMES = (
    ("Compendium_Licensing", "Schedule 4 compendium"),
    ("about-ruco", "FSSAI RUCO"),
    ("Guidance_Note_Used_Oil", "Used-oil guidance note"),
    ("Quality_Vegetable_Oil", "2017 TPC amendment"),
    ("Revised_Turnover", "13 March 2026 turnover order"),
    ("Revised_2ndApril2026", "FoSCoS eligibility list"),
    ("Howtoapply", "How to apply on FoSCoS"),
    ("Instant", "Instant registration FAQ"),
    ("apply-for-lic", "FoSCoS application"),
    ("hygiene-requirements", "FSSAI hygiene requirements"),
    ("63f8a90", "RUCO collection advisory"),
    ("icar-crri.in", "ICAR paddy storage guide"),
    ("icrisat.org", "ICRISAT"),
    ("IndHort", "ICAR horticulture note"),
    ("foscos.fssai.gov.in", "FoSCoS"),
    ("fssai.gov.in", "FSSAI"),
)


def _link_label(url: str) -> str:
    for needle, label in _LINK_NAMES:
        if needle in url or needle in unquote(url):
            return label
    leaf = unquote(urlparse(url).path).rstrip("/").split("/")[-1]
    return leaf or urlparse(url).netloc


def _citation_block(chunk: Chunk, lang: str) -> str:
    lines = [f"**{texts.SOURCE_LABEL[lang]}:** {chunk.source}"]
    for link in chunk.links:
        lines.append(f"- [{_link_label(link)}]({link})")
    return "\n".join(lines)


def _local_text(query: str, hits: list[Hit], lang: str, confident: bool) -> str:
    if not hits:
        return texts.UNCERTAIN[lang]
    if not confident:
        lines = [texts.UNCERTAIN[lang], "", f"*{texts.NEAREST_LABEL[lang]}* {hits[0].chunk.title}"]
        return "\n".join(lines)
    blocks = [texts.LEAD[lang]]
    for hit in hits:
        sentences = select_sentences(query, hit.chunk.body)
        blocks.append(f"**{hit.chunk.title}**")
        blocks.append("\n\n".join(sentences))
    return "\n\n".join(blocks)


def _context_for_model(hits: list[Hit]) -> str:
    parts = []
    for hit in hits:
        parts.append(
            f"TITLE: {hit.chunk.title}\nSOURCE: {hit.chunk.source}\nURL: {hit.chunk.url}\n{hit.chunk.body}"
        )
    return "\n\n---\n\n".join(parts)


def _llm_prompt(query: str, hits: list[Hit], lang: str) -> str:
    language = "Telugu" if lang == "te" else "English"
    return (
        "You are a food-safety and post-harvest guide for street-food vendors and small farmers "
        "in Andhra Pradesh and Telangana. Answer in "
        f"{language}. Use ONLY the notes below. "
        "Do not invent regulation numbers, fees, temperatures, doses, or penalties. "
        "If the notes do not contain the answer, say you do not know and tell the person to call "
        "the FSSAI helpline 1800-11-2100 or ask a Food Safety Officer. "
        "Do not give pesticide or medicine doses. "
        "Write short practical sentences a vendor can follow. "
        "End with a line that starts with 'Source:' and names the source section from the notes.\n\n"
        f"NOTES:\n{_context_for_model(hits)}\n\nQUESTION: {query}"
    )


def _post_json(url: str, payload: dict, headers: dict, timeout: int = 25) -> dict:
    data = json.dumps(payload).encode("utf-8")
    request = urllib.request.Request(url, data=data, headers=headers, method="POST")
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))


def complete_llm(config: LLMConfig, prompt: str) -> str:
    if config.provider == "gemini":
        model = config.model or "gemini-2.5-flash"
        url = (
            "https://generativelanguage.googleapis.com/v1beta/models/"
            f"{model}:generateContent?key={config.api_key}"
        )
        payload = {
            "contents": [{"role": "user", "parts": [{"text": prompt}]}],
            "generationConfig": {"temperature": 0.2, "maxOutputTokens": 800},
        }
        body = _post_json(url, payload, {"Content-Type": "application/json"})
        parts = body["candidates"][0]["content"]["parts"]
        return "\n".join(part.get("text", "") for part in parts).strip()
    if config.provider == "openai":
        base = (config.base_url or "https://api.openai.com/v1").rstrip("/")
        url = f"{base}/chat/completions"
        payload = {
            "model": config.model or "gpt-4o-mini",
            "temperature": 0.2,
            "messages": [
                {"role": "system", "content": "You follow the user's source limits exactly."},
                {"role": "user", "content": prompt},
            ],
        }
        body = _post_json(
            url,
            payload,
            {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {config.api_key}",
            },
        )
        return body["choices"][0]["message"]["content"].strip()
    raise ValueError(f"Unknown LLM provider: {config.provider}")


def answer_question(
    query: str,
    retriever: Retriever,
    ui_lang: str = "te",
    k: int = 3,
    llm: LLMConfig | None = None,
    use_llm: bool = False,
) -> dict:
    query = " ".join(query.split())
    lang = choose_language(query, ui_lang)
    hits = retriever.search(query, lang, k=k) if query else []
    best = hits[0].score if hits else 0.0
    confident = bool(query) and best >= CONFIDENT_SCORE
    used = []
    if confident:
        used = [hits[0]]
        if len(hits) > 1 and hits[1].score >= hits[0].score * 0.93:
            used.append(hits[1])
    elif hits and best >= SHOW_NEAREST_SCORE:
        used = [hits[0]]

    mode = "local"
    notice = ""
    if confident and use_llm and llm is not None:
        try:
            text = complete_llm(llm, _llm_prompt(query, used, lang))
            mode = llm.provider
            notice = texts.FLUENT_NOTE[lang]
        except (urllib.error.URLError, TimeoutError, KeyError, ValueError, json.JSONDecodeError):
            text = _local_text(query, used, lang, confident)
            notice = texts.LLM_FALLBACK[lang]
    else:
        text = _local_text(query, used if confident or hits else [], lang, confident)

    citations = [
        {
            "id": hit.chunk.id,
            "title": hit.chunk.title,
            "source": hit.chunk.source,
            "url": hit.chunk.url,
            "links": list(hit.chunk.links),
            "score": round(hit.score, 4),
        }
        for hit in (used if confident else [])
    ]
    citation_md = "\n\n".join(_citation_block(hit.chunk, lang) for hit in (used if confident else []))
    pieces = [piece for piece in (notice, text, citation_md) if piece]
    return {
        "language": lang,
        "mode": mode,
        "confident": confident,
        "text": text,
        "markdown": "\n\n".join(pieces),
        "citations": citations,
        "disclaimer": texts.DISCLAIMER[lang],
        "matches": [
            {"id": hit.chunk.id, "title": hit.chunk.title, "score": round(hit.score, 4)}
            for hit in hits
        ],
    }
