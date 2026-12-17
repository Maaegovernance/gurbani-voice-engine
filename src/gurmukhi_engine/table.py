"""The handmade pronunciation table — Mister Dobby's own data.

His Gurbani Pattern Engine work includes a hand-built table of how
specific words must be pronounced. In this engine that table is DATA,
not code: a JSON file the rules engine consults before applying its
general rules, so a word he has settled always wins over a rule, and
the table can grow without touching the engine.

File format (JSON object, Gurmukhi word -> entry):

    {
      "ਨਾਮੁ": {
        "phonetic": "naamu",
        "ipa": "naːmʊ",
        "tone": null,
        "note": "final aunkar is sounded"
      }
    }

Fields: phonetic (readable Latin rendering), ipa, tone
("low" | "high" | null), note (free text, for humans).
An entry with only some fields overrides only those fields.
"""
from __future__ import annotations

import json
from pathlib import Path


class PronunciationTable:
    def __init__(self, entries: dict | None = None):
        self.entries: dict[str, dict] = entries or {}

    @classmethod
    def load(cls, path: str | Path | None) -> "PronunciationTable":
        if path is None:
            return cls()
        p = Path(path)
        if not p.exists():
            raise FileNotFoundError(f"pronunciation table not found: {p}")
        raw = json.loads(p.read_text(encoding="utf-8"))
        # allow a top-level {"words": {...}} wrapper or a bare mapping;
        # keys starting with "_" are documentation, never words
        entries = raw.get("words", raw)
        return cls({k: v for k, v in entries.items() if not k.startswith("_")})

    def lookup(self, word: str) -> dict | None:
        return self.entries.get(word)

    def __len__(self) -> int:
        return len(self.entries)
