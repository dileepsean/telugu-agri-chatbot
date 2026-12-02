"""Load curated Telugu and English markdown notes into citation-ready chunks."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

_SECTION = re.compile(r"(?m)^(?=## )")
_META = re.compile(r"<!--(.*?)-->", re.DOTALL)
_REQUIRED = ("id", "source", "url")


@dataclass(frozen=True)
class Chunk:
    id: str
    lang: str
    title: str
    body: str
    source: str
    url: str
    also: tuple[str, ...]
    keywords: str
    path: str

    @property
    def search_text(self) -> str:
        return f"{self.title}\n{self.keywords}\n{self.body}"

    @property
    def links(self) -> tuple[str, ...]:
        ordered: list[str] = []
        for link in (self.url, *self.also):
            if link and link not in ordered:
                ordered.append(link)
        return tuple(ordered)


def _parse_meta(block: str) -> dict[str, str]:
    meta: dict[str, str] = {}
    for raw in block.splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or ":" not in line:
            continue
        key, value = line.split(":", 1)
        meta[key.strip().lower()] = value.strip()
    return meta


def parse_markdown(text: str, lang: str, path: str) -> list[Chunk]:
    chunks: list[Chunk] = []
    for part in _SECTION.split(text):
        if not part.startswith("## "):
            continue
        lines = part.splitlines()
        title = lines[0][3:].strip()
        match = _META.search(part)
        if match is None:
            raise ValueError(f"{path}: section '{title}' is missing a metadata comment")
        meta = _parse_meta(match.group(1))
        missing = [key for key in _REQUIRED if not meta.get(key)]
        if missing:
            raise ValueError(f"{path}: section '{title}' missing {', '.join(missing)}")
        body = (part[match.end() :]).strip()
        if not body:
            raise ValueError(f"{path}: section '{title}' has an empty body")
        also = tuple(item for item in meta.get("also", "").split() if item)
        chunks.append(
            Chunk(
                id=meta["id"],
                lang=lang,
                title=title,
                body=body,
                source=meta["source"],
                url=meta["url"],
                also=also,
                keywords=meta.get("keywords", ""),
                path=path,
            )
        )
    if not chunks:
        raise ValueError(f"{path}: no sections found")
    return chunks


def load_knowledge(root: Path | None = None) -> list[Chunk]:
    base = root or Path(__file__).resolve().parent.parent / "knowledge"
    chunks: list[Chunk] = []
    for lang in ("en", "te"):
        folder = base / lang
        files = sorted(folder.glob("*.md"))
        if not files:
            raise FileNotFoundError(f"No markdown notes in {folder}")
        seen: set[str] = set()
        for file in files:
            for chunk in parse_markdown(file.read_text(encoding="utf-8"), lang, str(file)):
                if chunk.id in seen:
                    raise ValueError(f"Duplicate chunk id '{chunk.id}' in {lang}")
                seen.add(chunk.id)
                if not chunk.url.startswith("https://"):
                    raise ValueError(f"{chunk.id}: url must be https")
                chunks.append(chunk)
    return chunks


def chunk_ids(chunks: list[Chunk], lang: str) -> set[str]:
    return {chunk.id for chunk in chunks if chunk.lang == lang}
