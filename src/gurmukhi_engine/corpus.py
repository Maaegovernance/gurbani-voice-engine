"""Corpus loader with SHA-256 text-integrity verification.

The drishya (on-screen text) is corpus-exact or it is nothing. This module
is the only door through which bani enters the engine:

* lines are read from the held corpus (Unicode Gurmukhi text file +
  BaniDB per-ang JSON, which also carries the English translation);
* the two held copies are cross-checked against each other, line by line;
* a SHA-256 is computed over the extracted lines and over the source
  text file, so any later drift is detectable and any build can prove
  exactly which text it used.

Nothing in this module ever edits, normalises or transliterates the bani.
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from pathlib import Path


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


@dataclass
class CorpusLine:
    verse_id: int
    text: str                    # corpus-exact Unicode Gurmukhi
    translation_en: str = ""     # BaniDB English (bdb), display only

    def to_dict(self) -> dict:
        return {"verse_id": self.verse_id, "text": self.text,
                "translation_en": self.translation_en}


@dataclass
class Passage:
    ang: int
    lines: list[CorpusLine] = field(default_factory=list)

    @property
    def text(self) -> str:
        return "\n".join(l.text for l in self.lines)

    @property
    def sha256(self) -> str:
        """SHA-256 over the extracted lines, newline-joined, UTF-8."""
        return sha256_text(self.text)

    def to_dict(self) -> dict:
        return {"ang": self.ang,
                "lines": [l.to_dict() for l in self.lines],
                "sha256_lines": self.sha256}


class CorpusError(RuntimeError):
    pass


class Corpus:
    """The held corpus: guru-granth-sahib-gurmukhi-unicode.txt + banidb-angs-json/."""

    def __init__(self, corpus_dir: str | Path):
        self.dir = Path(corpus_dir)
        self.text_path = self.dir / "guru-granth-sahib-gurmukhi-unicode.txt"
        self.ang_dir = self.dir / "banidb-angs-json"
        if not self.text_path.exists():
            raise CorpusError(f"corpus text not found: {self.text_path}")
        self._txt_lines = self.text_path.read_text(encoding="utf-8").split("\n")
        self._txt_set = set(self._txt_lines)

    def source_sha256(self) -> str:
        return sha256_file(self.text_path)

    def ang_verses(self, ang: int) -> list[dict]:
        p = self.ang_dir / f"ang-{ang:04d}.json"
        if not p.exists():
            raise CorpusError(f"ang JSON not found: {p}")
        data = json.loads(p.read_text(encoding="utf-8"))
        return data["page"]

    def get_passage(self, ang: int, first_verse_id: int, last_verse_id: int,
                    verify_against_text: bool = True) -> Passage:
        """Extract verses [first_verse_id, last_verse_id] of an ang, in order,
        cross-checked against the held Unicode text file."""
        verses = {v["verseId"]: v for v in self.ang_verses(ang)}
        lines: list[CorpusLine] = []
        for vid in range(first_verse_id, last_verse_id + 1):
            if vid not in verses:
                raise CorpusError(f"verseId {vid} missing on ang {ang}")
            v = verses[vid]
            text = v["verse"]["unicode"]
            if verify_against_text and text not in self._txt_set:
                raise CorpusError(
                    f"integrity failure: verse {vid} (ang {ang}) not found "
                    f"verbatim in {self.text_path.name}: {text!r}")
            tr = (v.get("translation", {}).get("en", {}) or {}).get("bdb", "")
            lines.append(CorpusLine(verse_id=vid, text=text, translation_en=tr))
        return Passage(ang=ang, lines=lines)


# The v1 reference passage: Japji Pauri 12, Ang 3, BaniDB verseIds 85-90.
PAURI12 = dict(ang=3, first_verse_id=85, last_verse_id=90)


def pauri12(corpus: Corpus) -> Passage:
    return corpus.get_passage(**PAURI12)


# The next reference passage: Japji Pauri 13, Ang 3, BaniDB verseIds 91-96.
# Added 19 December 2026. Its pronunciation is DRAFT until ear-approved
# (see data/pronunciation-rules.pauri13.draft.json).
PAURI13 = dict(ang=3, first_verse_id=91, last_verse_id=96)


def pauri13(corpus: Corpus) -> Passage:
    return corpus.get_passage(**PAURI13)


# Passages the command line can select with --passage. Each entry:
#   loader       — extracts the passage through the corpus door above
#   ear_status   — DRAFT until the passage's own lines are ear-approved
#   draft_rules  — the passage's DRAFT pronunciation rules (never APPROVED
#                  by the machine), or None for the ear-approved passage
PASSAGES = {
    "pauri12": dict(loader=pauri12, ear_status="APPROVED",
                    draft_rules=None),
    "pauri13": dict(loader=pauri13, ear_status="DRAFT",
                    draft_rules="data/pronunciation-rules.pauri13.draft.json"),
}
