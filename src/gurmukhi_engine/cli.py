"""Command line: gurmukhi-engine <command>

  extract   corpus -> passage record (data/pauri12.json) with SHA-256
  pronounce passage -> pronunciation IR (phonetic, IPA, pauses)
  prepare   passage -> Vyakaran pre-processor output: approved TTS
            input per line + the ear gate's decision for each line
  speak     passage -> one audio file per line, via the chosen backend
            (azure stops cleanly if its key/region are not provided;
            with --approved-rules the ear gate is enforced — a line
            with no ear-approved pass is rendered silent, not guessed)
  build     full pipeline: extract, pronounce, speak, render the
            36-second vertical video, write a build record
  verify    ASR round-trip + ear checklist for a produced audio/video

Configuration: --config config.toml (see config.example.toml).
Credentials come from the environment first, config second, and are
never written into any output.
"""
from __future__ import annotations

import argparse
import json
import sys
import tomllib
from pathlib import Path

from .backends import MissingCredentialError, get_backend
from .corpus import PASSAGES, Corpus, pauri12
from .pronunciation import RuleSet, pronounce_passage
from .table import PronunciationTable


def _load_config(path: str | None) -> dict:
    if not path:
        return {}
    with open(path, "rb") as f:
        return tomllib.load(f)


def _passage_and_ir(args):
    cfg = _load_config(args.config)
    corpus_dir = (cfg.get("paths", {}) or {}).get("corpus_dir") or args.corpus_dir
    corpus = Corpus(corpus_dir)
    passage = PASSAGES[getattr(args, "passage", "pauri12")]["loader"](corpus)
    table = PronunciationTable.load(args.table) if args.table else PronunciationTable()
    rules = RuleSet.from_json(args.phoneme_table) if args.phoneme_table else RuleSet()
    ir = pronounce_passage([l.text for l in passage.lines], table=table,
                           rules=rules)
    return cfg, corpus, passage, ir, rules


def cmd_extract(args) -> int:
    cfg, corpus, passage, _ir, _rules = _passage_and_ir(args)
    rec = passage.to_dict()
    if not args.out:
        args.out = f"data/{_passage_name(args)}.json"
    rec["source_file"] = corpus.text_path.name
    rec["source_sha256"] = corpus.source_sha256()
    out = Path(args.out)
    out.write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"wrote {out}")
    print(f"lines: {len(passage.lines)}  sha256(lines): {passage.sha256}")
    print(f"sha256(source file): {rec['source_sha256']}")
    return 0


def cmd_pronounce(args) -> int:
    _cfg, _c, _p, ir, rules = _passage_and_ir(args)
    print(f"# rule set: {rules.status}")
    for i, l in enumerate(ir, 1):
        print(f"L{i}  {l.display_text}")
        print(f"    speech:   {l.speech_text}")
        print(f"    phonetic: {l.phonetic}")
        print(f"    ipa:      {l.ipa}")
    return 0


def _speak(args, cfg, ir, out_dir: Path) -> list[Path]:
    backend = get_backend(args.backend, config=cfg)
    out_dir.mkdir(parents=True, exist_ok=True)
    files = []
    for i, l in enumerate(ir, 1):
        f = out_dir / f"line{i:02d}.wav"
        backend.synthesise_line(l, f)
        files.append(f)
    return files


def _passage_name(args) -> str:
    return getattr(args, "passage", "pauri12")


def _draft_passage_gate(args, prepared):
    """Passage-level ear gate for a passage whose pronunciation is DRAFT.

    The line gate in vyakaran.py matches approved lines letter-for-letter.
    Pauri 13 line 5 (ਐਸਾ ਨਾਮੁ ਨਿਰੰਜਨੁ ਹੋਇ ॥) is letter-identical to the
    ear-approved Pauri 12 line 5, so the line gate alone would voice it.
    Amardeep Singh decided on 19 December 2026 that Pauri 12 approval
    does NOT carry over to Pauri 13: each passage needs its own ear
    approval, even where the text matches.
    Until Mister Dobby ear-approves Pauri 13 itself, every line of a
    DRAFT passage is held silent — the first-class no-narration mode.
    Pauri 12 (ear_status APPROVED) is never affected.
    """
    if prepared is None:
        return prepared
    spec = PASSAGES[_passage_name(args)]
    if spec["ear_status"] == "APPROVED":
        return prepared
    for p in prepared:
        shared = p.ear_approved
        p.ear_approved = False
        p.gate_reason = (
            f"{_passage_name(args)} pronunciation is DRAFT — not yet "
            "ear-approved by Mister Dobby — silent mode"
            + (" (line text matches an ear-approved Pauri 12 line, but "
               "Pauri 12 approval does not carry over: each passage "
               "needs its own ear approval — Amardeep Singh, 19 Dec "
               "2026)" if shared else ""))
    return prepared


def _approved(args, passage):
    """(ApprovedRules, prepared lines) when --approved-rules is given,
    else (None, None). The prepared lines carry the ear gate's
    decision for every line."""
    if not getattr(args, "approved_rules", None):
        return None, None
    from .vyakaran import ApprovedRules, prepare_passage

    rules = ApprovedRules.load(args.approved_rules)
    prepared = prepare_passage([l.text for l in passage.lines], rules,
                               phonetics=getattr(args, "phonetics",
                                                 "traditional"))
    return rules, _draft_passage_gate(args, prepared)


def cmd_prepare(args) -> int:
    _cfg, _c, passage, _ir, _r = _passage_and_ir(args)
    if not args.approved_rules:
        print("--approved-rules is required for prepare", file=sys.stderr)
        return 2
    rules, prepared = _approved(args, passage)
    print(f"# approved rules: {rules.status}")
    spec = PASSAGES[_passage_name(args)]
    if spec["ear_status"] != "APPROVED":
        print(f"# passage {_passage_name(args)}: pronunciation "
              f"{spec['ear_status']} — every line held silent by the "
              "passage-level ear gate")
    for i, p in enumerate(prepared, 1):
        print(f"L{i}  display: {p.display_text}")
        print(f"    tts:     {p.tts_text}")
        print(f"    gate:    {'APPROVED' if p.ear_approved else 'SILENT'}"
              f" — {p.gate_reason}")
    return 0


def cmd_speak(args) -> int:
    cfg, _c, passage, ir, _r = _passage_and_ir(args)
    rules, prepared = _approved(args, passage)
    try:
        if prepared is not None:
            from .vyakaran import synthesise_prepared

            backend = get_backend(args.backend, config=cfg)
            records = synthesise_prepared(prepared, backend,
                                           Path(args.out_dir), rules)
            for r in records:
                print(f"{r['file']}  [{r['mode']}]")
            return 0
        files = _speak(args, cfg, ir, Path(args.out_dir))
    except MissingCredentialError as e:
        print(str(e), file=sys.stderr)
        return 2
    for f in files:
        print(f)
    return 0


def cmd_build(args) -> int:
    from .render import render

    cfg, corpus, passage, ir, rules = _passage_and_ir(args)
    if not args.out_dir:
        args.out_dir = f"build/{_passage_name(args)}"
    out_dir = Path(args.out_dir)
    approved, prepared = _approved(args, passage)
    gate_records = None
    try:
        if prepared is not None:
            from .vyakaran import synthesise_prepared

            backend = get_backend(args.backend, config=cfg)
            gate_records = synthesise_prepared(prepared, backend,
                                                out_dir / "audio", approved)
            audio = [Path(r["file"]) for r in gate_records]
            ir = [p.to_ir(approved) for p in prepared]
        else:
            audio = _speak(args, cfg, ir, out_dir / "audio")
    except MissingCredentialError as e:
        print(str(e), file=sys.stderr)
        return 2
    result = render(passage, ir, audio, Path(args.background),
                    out_dir / f"{_passage_name(args)}-vertical.mp4", out_dir / "work",
                    backend_name=args.backend)
    record = {
        "passage_sha256": passage.sha256,
        "source_sha256": corpus.source_sha256(),
        "backend": args.backend,
        "rule_set": rules.status,
        "video": str(result.video),
        "duration_s": result.duration,
        "width": result.width,
        "height": result.height,
        "segments": result.segments,
        "standard_met": {
            "duration_36s": abs(result.duration - 36.0) < 0.1,
            "vertical_1080x1920": (result.width, result.height) == (1080, 1920),
            "all_segments_fit": all(s["fits"] for s in result.segments),
        },
    }
    spec = PASSAGES[_passage_name(args)]
    if spec["ear_status"] != "APPROVED":
        record["passage"] = _passage_name(args)
        record["passage_pronunciation_status"] = spec["ear_status"]
        record["draft_rules"] = spec["draft_rules"]
    if approved is not None:
        record["approved_rules"] = approved.status
        record["ear_gate"] = [
            {"line": r["line"], "mode": r["mode"],
             "ear_approved": r["ear_approved"],
             "tts_input": r["tts_input"]}
            for r in gate_records
        ]
    rec_path = out_dir / "build-record.json"
    rec_path.write_text(json.dumps(record, ensure_ascii=False, indent=1),
                        encoding="utf-8")
    print(json.dumps(record["standard_met"], indent=1))
    print(f"video: {result.video}  ({result.duration:.2f}s, "
          f"{result.width}x{result.height})")
    print(f"record: {rec_path}")
    return 0


def cmd_verify(args) -> int:
    from .verify import ear_checklist, verify_audio

    _cfg, _c, _p, ir, _r = _passage_and_ir(args)
    print(ear_checklist(ir))
    if args.audio:
        res = verify_audio(args.audio, ir)
        print(f"ASR (pa) transcript: {res.transcript}")
        print(f"word match vs corpus speech text: {res.match:.2f}")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="gurmukhi-engine")
    ap.add_argument("--config", default=None)
    ap.add_argument("--corpus-dir",
                    default="../guru-granth-sahib-full-text")
    ap.add_argument("--table", default=None,
                    help="handmade pronunciation table (JSON)")
    ap.add_argument("--phoneme-table", default=None,
                    help="phoneme rule overrides (JSON, draft-marked)")
    ap.add_argument("--phonetics", default="traditional",
                    choices=["traditional", "hindi"],
                    help="phonetics a render is read through (default: "
                         "traditional). 'hindi' makes every sunai line "
                         "(Japji Pauris 9-12) fail the ear gate — DRAFT "
                         "rule, 19 Dec 2026 — so it is rendered silent")
    ap.add_argument("--passage", default="pauri12",
                    choices=sorted(PASSAGES),
                    help="reference passage (default: pauri12, the "
                         "ear-approved v1 passage; pauri13 is DRAFT "
                         "and is held silent by the ear gate)")
    ap.add_argument("--approved-rules", default=None,
                    help="ear-approved pronunciation rules (JSON, "
                         "APPROVED status only) — enables the Vyakaran "
                         "pre-processor and the ear gate in speak/build")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("extract")
    p.add_argument("--out", default=None,
                   help="default: data/<passage>.json")
    p.set_defaults(fn=cmd_extract)

    p = sub.add_parser("pronounce")
    p.set_defaults(fn=cmd_pronounce)

    p = sub.add_parser("prepare")
    p.set_defaults(fn=cmd_prepare)

    p = sub.add_parser("speak")
    p.add_argument("--backend", default="azure",
                   choices=["azure", "indic", "espeak", "silent", "mms"])
    p.add_argument("--out-dir", default="build/audio")
    p.set_defaults(fn=cmd_speak)

    p = sub.add_parser("build")
    p.add_argument("--backend", default="azure",
                   choices=["azure", "indic", "espeak", "silent", "mms"])
    p.add_argument("--background", required=True)
    p.add_argument("--out-dir", default=None,
                   help="default: build/<passage>")
    p.set_defaults(fn=cmd_build)

    p = sub.add_parser("verify")
    p.add_argument("--audio", default=None)
    p.set_defaults(fn=cmd_verify)

    args = ap.parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    raise SystemExit(main())
