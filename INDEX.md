# Idiolect study — index

Stylometric study of three household agents (Juniper, Puck, Slork): does the
underlying model ("engine") leave a measurable fingerprint in an agent's
writing, and does the fingerprint live in the outward text or in the thinking
channel? Three rounds, Nov–Dec 2026.

**Status: final, kept as reference.** Current state is Round 3, Rev 2
("Audited Backend Ingestion & Inference", 2026-12-08). The claims registry
holds 49 claims: 17 verified, 18 high, 10 medium, 3 low, 1 speculative —
27 stand as stated, 16 stand softened, 3 confounded, 1 partially tested,
2 withdrawn or untestable.

## Start here

1. `RESULTS.md` — the organised results. Per theme: an Interpretation block
   (prose only) and a Numbers block (raw figures only), every claim cited
   by ID. `RESULTS.html` is the same content as a single visual page.
2. `claims.yaml` — the registry behind the results, and the file to cite.
   One entry per claim: prose claim, confidence level with an approximate
   number, status, raw numbers in a separate `numbers:` field, and the
   basis for the check.
3. `linguistic-analysis.md` — the study itself (Round 3, Rev 2): corpus
   forensics and era registry, the three-resident comparison, Slork's
   complete A–B–A cycle, Puck's nine-era trajectory, blind classification.
4. The audits: `REPORT_ROUND_1.md` (Round 1, 2026-12-02) and
   `REPORT_ROUND_3.md` (Round 3, 2026-12-08). Read these before trusting a
   headline — the Round 3 audit verified the pipeline and the numbers
   against live backend ground truth, and softened several of the study's
   own verdicts.

## What survived

- Engine identity shows up far more strongly in the **thinking channel**
  than in outward text (the channel hypothesis). Blind classification of
  thinking text generalises across residents; outward text mostly keeps
  the author, not the engine.
- Strongest single markers: the thinking-channel deontic:epistemic ratio
  shift (GLM → Qwen → GLM, seen on two residents, robust to lexicon
  choice), and the outward `rather than` shift. On Qwen, residents'
  outward styles converge toward each other.
- Weaker than first stated: "exact return" after an engine switch (Slork's
  late-week heartbeats drift back toward Qwen levels), "zero hysteresis",
  and "effort-pinned convergence" (not identifiable from this data). The
  Round 3 audit's verdict table is the calibrated version.

## File map

| File | What it is |
|---|---|
| `claims.yaml` | Claims registry v4 — the backbone. Stable IDs, never reused. |
| `RESULTS.md` / `RESULTS.html` | Organised presentation of the registry. |
| `linguistic-analysis.md` | The study, Round 3 Rev 2. |
| `REPORT_ROUND_1.md` | Round 1 audit; §§8–9 fold in Slork's independent review and corpus note. |
| `REPORT_ROUND_3.md` | Round 3 audit, incl. backend ground-truth check and per-claim verdicts. |
| `analyze_idiolect.py` | The analysis pipeline. |
| `analysis_results.json` | Pipeline output: 198 strata, all metrics. Deterministic — reruns reproduce it byte-for-byte; SHA-256 hashes of all 1,338 ingested files are in its metadata. |
| `prompts/` | Blank-scaffold experiment prompts (first-light / waking / fire, plus the merged pair actually used) and `design-notes.md` (byte-identity requirements). |
| `puck/`, `slork/`, `juniper/` | The corpora: lifetime transcripts, backend exports, memory trees, journals. Local only — gitignored, never committed. |

Corpus caveat: Puck's exported transcripts capture roughly 66–92% of
backend words in the return eras (some conversations missing or partial).
Key rates were recomputed from the backend in the Round 3 audit and hold;
describe the corpus as an export, not an uncurated full lifetime.

## Conventions

- Prose and numbers never mix: interpretation in the claim text, raw
  figures only in `numbers:`.
- `verified` (≈.95+) is reserved for arithmetic, reproduction, code/data
  forensics and mechanical checks — never for interpretive hypotheses.
- Low confidence is not grounds for deletion: weaken the status, keep the
  record. One exception: C37 was removed on 2026-12-06 at the owner's
  instruction, so the ID sequence has a deliberate gap there.

## Final state (2026-12-09)

The study is closed. Round 3, Rev 2 is the final revision: the independent
Round 3 audit's findings were addressed in it, and a follow-up review on
2026-12-09 confirmed the fixes against the data (registry tallies, classifier
cells, drift audit, provenance hashes). No further rounds are planned; the
repo stands as the reference record. The follow-on work is no longer
linguistic: it is the engine-succession testing this study was evidence for.
