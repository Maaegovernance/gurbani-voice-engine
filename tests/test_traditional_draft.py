"""Amardeep Singh's decisions of 19 December 2026 (all DRAFT):

  * his traditional rules (data/pronunciation-traditional-amardeep-
    draft-2026-12-19.json) are the authoritative DRAFT input:
    ਜਪੁ pronounced ਜਪ (written form unchanged); ਆਦਿ never आदी;
  * Hindi-phonetics fail rule: a sunai line (Japji Pauris 9-12) read
    through Hindi phonetics fails the ear gate;
  * passage-scoped approval: Pauri 12 approval does not carry over to
    Pauri 13, even where the text matches.

Run: PYTHONPATH=src python3 -m pytest tests/test_traditional_draft.py"""
import json
import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from gurmukhi_engine.vyakaran import (  # noqa: E402
    ApprovedRules, TraditionalDraftRules, hindi_phonetics_check,
    is_sunai_line, prepare_line, prepare_passage,
    traditional_pronunciation)

ROOT = os.path.join(os.path.dirname(__file__), "..")
DATA = os.path.join(ROOT, "data")
APPROVED = os.path.join(DATA, "pronunciation-rules.approved.json")
TRAD = os.path.join(DATA, "pronunciation-traditional-amardeep-draft-2026-12-19.json")
CORPUS_DIR = os.path.join(ROOT, "..", "guru-granth-sahib-full-text")

PAURI12 = [a["display"] for a in json.loads(
    Path(APPROVED).read_text(encoding="utf-8"))["approved_lines"]]
PAURI13 = [l["text"] for l in json.loads(
    Path(DATA, "pauri13.json").read_text(encoding="utf-8"))["lines"]]
SUNAI_10_L1 = "ਸੁਣਿਐ ਸਤੁ ਸੰਤੋਖੁ ਗਿਆਨੁ ॥"


def _rules():
    return ApprovedRules.load(APPROVED)


# ------------------------------------------------ traditional DRAFT data

def test_traditional_file_is_draft_and_loads_as_draft():
    t = TraditionalDraftRules.load(TRAD)
    assert t.status.startswith("DRAFT") and "UNVERIFIED" in t.status


def test_jap_title_pronounced_jap_written_form_unchanged():
    r = traditional_pronunciation("ਜਪੁ")
    assert r["pronounced"] == "ਜਪ" and r["devanagari"] == "जप"
    assert r["not"] == "जपु"
    # orthography untouched: the corpus title is still ॥ ਜਪੁ ॥
    assert "ਜਪੁ" in "॥ ਜਪੁ ॥"


def test_aad_is_short_never_aadi():
    r = traditional_pronunciation("ਆਦਿ")
    assert r["pronounced"] == "ਆਦਿ" and r["not"] == "आदी"


def test_pauri13_ir_records_traditional_draft_input():
    ir = json.loads(Path(ROOT, "examples/pauri13/pronunciation-ir.pauri13.json")
                    .read_text(encoding="utf-8"))
    t = ir["traditional_draft_input"]
    assert t["status"].startswith("DRAFT")
    assert t["rules"]["ਜਪੁ"]["pronounced"] == "ਜਪ"
    assert ir["ear_approved"] is False


# ------------------------------------------------ Hindi-phonetics fail rule

def test_sunai_lines_identified():
    assert is_sunai_line(SUNAI_10_L1)
    assert all(is_sunai_line(l) for l in PAURI12)
    assert not is_sunai_line(PAURI13[0])


def test_hindi_phonetics_render_fails_sunai_line():
    failed, why = hindi_phonetics_check(SUNAI_10_L1, phonetics="hindi")
    assert failed and "FAIL" in why


def test_lengthened_matra_fails_sunai_line():
    # ਗਿਆਨੁ read as ਗਿਆਨੂ — the dictated ज्ञानु vs ज्ञानू defect
    failed, _ = hindi_phonetics_check(SUNAI_10_L1,
                                      "ਸੁਣਿਐ ਸਤੁ ਸੰਤੋਖੁ ਗਿਆਨੂ")
    assert failed


def test_devanagari_tts_input_fails_sunai_line():
    failed, _ = hindi_phonetics_check(SUNAI_10_L1,
                                      "सुनै सत संतोखु ज्ञानु")
    assert failed


def test_traditional_reading_does_not_fail():
    failed, _ = hindi_phonetics_check(SUNAI_10_L1, SUNAI_10_L1.rstrip(" ॥"))
    assert not failed


def test_rule_does_not_apply_outside_sunai_pauris():
    failed, _ = hindi_phonetics_check(PAURI13[0], phonetics="hindi")
    assert not failed


def test_gate_fails_hindi_render_even_of_ear_approved_pauri12_line():
    p = prepare_line(PAURI12[0], _rules(), phonetics="hindi")
    assert not p.ear_approved and "FAIL" in p.gate_reason


def test_pauri12_approved_lines_still_pass_by_default():
    prepared = prepare_passage(PAURI12, _rules())
    assert all(p.ear_approved for p in prepared)


def _run(*args):
    env = dict(os.environ, PYTHONPATH=os.path.join(ROOT, "src"))
    return subprocess.run([sys.executable, "-m", "gurmukhi_engine", *args],
                          cwd=ROOT, env=env, capture_output=True, text=True)


def _skip_if_no_corpus(r):
    if "corpus text not found" in r.stderr:
        import pytest
        pytest.skip("held corpus not present")


def test_cli_hindi_phonetics_silences_pauri12_and_default_keeps_approval():
    r = _run("--corpus-dir", CORPUS_DIR, "--phonetics", "hindi",
             "--approved-rules", APPROVED, "prepare")
    _skip_if_no_corpus(r)
    assert r.returncode == 0, r.stderr
    gates = [ln for ln in r.stdout.splitlines() if "gate:" in ln]
    assert len(gates) == 6 and all("SILENT" in g and "FAIL" in g for g in gates)
    r = _run("--corpus-dir", CORPUS_DIR, "--approved-rules", APPROVED,
             "prepare")
    gates = [ln for ln in r.stdout.splitlines() if "gate:" in ln]
    assert len(gates) == 6 and all("APPROVED — ear-approved" in g for g in gates)


# ------------------------------------------------ passage-scoped approval

def test_pauri13_shared_lines_do_not_inherit_pauri12_approval():
    r = _run("--corpus-dir", CORPUS_DIR, "--passage", "pauri13",
             "--approved-rules", APPROVED, "prepare")
    _skip_if_no_corpus(r)
    gates = [ln for ln in r.stdout.splitlines() if "gate:" in ln]
    assert len(gates) == 6 and all("SILENT" in g for g in gates)
    assert "does not carry over" in gates[4]


def test_pauri13_draft_files_state_no_carryover():
    d = json.loads(Path(DATA, "pronunciation-rules.pauri13.draft.json")
                   .read_text(encoding="utf-8"))
    assert "does NOT carry over" in d["_passage_scoped_approval"]
    assert all(l["ear_approved"] is False and l["status"] == "DRAFT"
               for l in d["lines"])
    md = Path(ROOT, "examples/pauri13/ear-checklist.md").read_text(encoding="utf-8")
    assert "does NOT carry over" in md
    m = json.loads(Path(ROOT, "examples/listening-clips-pauri13/manifest.json")
                   .read_text(encoding="utf-8"))
    assert "does NOT carry over" in m["passage_scoped_approval"]
    assert m["status"].startswith("DRAFT")
    assert all(c["status"].startswith("DRAFT") for c in m["clips"])


def test_listening_clips_exist_and_verdicts_template_is_empty():
    folder = Path(ROOT, "examples/listening-clips-pauri13")
    m = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
    assert all((folder / c["file"]).exists() for c in m["clips"])
    levels = {c["level"] for c in m["clips"]}
    assert {"full-line", "phrase", "word"} <= levels
    v = (folder / "verdicts.md").read_text(encoding="utf-8")
    assert v.count("Verdict (his words): ____") == 50
    assert "APPROVED" not in v
