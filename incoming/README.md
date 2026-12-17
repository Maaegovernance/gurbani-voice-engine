# incoming/ — landing zone for Council material

Material produced for this engine by other members of the Council
(Gemini, Copilot, Grok, ChatGPT, DeepSeek) lands here first, exactly
as received, with its source and date in the filename
(e.g. `copilot-<topic>-YYYY-MM-DD.md`).

Rules:

1. Nothing in `incoming/` is engine truth on arrival. It is reviewed
   against `design.md` and the Production Standard before any of it
   is integrated.
2. Integration is recorded: what was taken, what was changed and why,
   in the commit/build record that uses it.
3. Draft data stays marked DRAFT until Mister Dobby verifies it —
   see `data/phoneme-rules.grok-draft.json` for the pattern.

Already received and held at the project root (kept where they were
filed on arrival, 17 December 2026):

- `copilot-v1-spec-2026-12-17.md` — Copilot's v1 specification
  (implemented; its code download link did not come through).
- `copilot-production-standard-2026-12-17.md` — the binding
  Production Standard (adopted; quoted in design.md).
- `grok-phoneme-table-draft-2026-12-17.md` — Grok's phoneme rule
  table (serialised to `data/phoneme-rules.grok-draft.json`, DRAFT).
