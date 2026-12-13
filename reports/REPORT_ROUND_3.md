# Review — Round 3 (`linguistic-analysis.md`, three-resident A–B–A + GLM 5.4)

**Reviewed:** 2026-12-08 · **Commit under review:** `22e1e6f` ("Round 3")
**Artifacts:** `analyze_idiolect.py` → `analysis_results.json` → `linguistic-analysis.md`, `RESULTS.md`, `claims.yaml`
**Extra ground truth used (read-only):** the live Letta backend at `/persist/letta-household/.letta/lc-local-backend/conversations/`, which stores each assistant row's `provider`/`model`. Puck's exported `transcript.jsonl` files do not carry these fields. All scratch scripts are in `/tmp/r3review/`.

---

## TL;DR

| Question | Answer |
|---|---|
| Does the pipeline reproduce? | **Yes.** Re-running the unmodified script reproduces `analysis_results.json` exactly. The single difference is the tie order inside one keyness list (set-iteration order); the values are identical. |
| Are the numbers in the document copied correctly? | **Yes, essentially all of them.** Every test statistic, classifier cell and stratum rate I spot-checked (~150) matches the JSON. The problems are in the reading of the numbers, not the transcription. |
| Are the era assignments right? | **Mostly, and better than Round 2.** Backend model tags confirm Era 7a (full GLM 5.3), 7b (`zai` Flash), and **Era 8 = `zai/glm-5.4` to the word** (6,913 / 8,978). Era 9 is **100% `opencode-go`**, not "opencode-go / zai", so 7b and 9 are the same model on *different providers*. |
| Is the method sound? | **The machinery is sound. The inference layer oversells.** Round 1's main fixes are in (conversation-level tests, disjoint stylometry, lexicon sensitivity, ≥100w, genre splits). But several headline verdicts ("zero hysteresis", "exact return", "decisive falsification", "effort-pinned convergence", "verified" channel hypothesis) are stronger than the data allows. One explanation is **contradicted** by the data (§1 below). |
| Strongest result that survives | The thinking-channel **deontic:epistemic** shift GLM→Qwen→GLM, now seen on two residents, robust to lexicon choice, and present at conversation level. Also the **outward `rather than`** shift. And **Qwen outward makes residents converge**: Slork-on-Qwen outward is nearest to Juniper-on-Qwen outward, robustly. |

### The five most consequential findings

1. **The late-return drift in Slork's `deo:epi` is not a genre-mix artefact. It happens within heartbeats.** Restricted to door/heartbeat conversations only, A2's `deo:epi` rises from **0.38 (Dec 3–5, 20 convs) to 0.67 (Dec 6–8, 28 convs)**: MWU p = 0.0009, cluster-bootstrap Δ CI [+0.13, +0.45], Spearman ρ(time) = 0.64. The document puts the Dec 6–8 rise down to a CLI→heartbeat composition shift (§3.3). With genre held fixed, the late-week heartbeats sit about 40% of the way from A1's heartbeat level (0.51) toward Qwen's (0.89). The A2 ≈ A1 "exact return" (0.475 vs 0.507) is therefore partly a coincidence of averaging a low early period with a high late one.
2. **"Effort-pinned convergence" for Slork's outward `1sg`/contractions is not identifiable.** A1's effort was never recorded. A1 was also the first 2.5 days of a newly grafted desktop seed in a trial setting. A2 is post-exposure and dominated by one meta-study CLI session. Effort, tenure/novelty, exposure and task all change together between A1 and A2. This is the same identifiability problem Round 1 raised for "tenure".
3. **The Era 8 (GLM 5.4) "outward voice distortion" rests on 5 conversations with heavy confounds.** One is the conversation where Michael tells Puck his voice is wrong (1sg = 64/1k). One is a debugging session. One is the engine-flip conversation where Puck reads the study and is told his prose is terse. 17% of the words come from the heartbeat thread, which ran with **zero reasoning tokens**. MWU is non-significant on every metric. Medium confidence (0.75) is too high. The executive-summary quote "your voice is broken and wrong" splices two separate messages.
4. **The headline classifier numbers cherry-pick the best metric per cell and ignore class imbalance.** "81.3% accuracy" in Exp 5a is set against a 71.4% majority baseline (balanced accuracy 0.745). The "98.8% Burrows recall on Return GLM" comes from a classifier with 49.7% accuracy and 30% Qwen recall (it calls almost everything GLM). "Outward keeps author 21 pp better than thinking (80% vs 59%)": the thinking majority baseline is **81%**, so thinking at 59% is *below* chance-by-majority. On balanced accuracy the gap is about 0.76 vs 0.59: real, but smaller. Windows are also highly clustered: 16 of 24 A2 outward windows come from one conversation (conv-573), and 11 of 21 B2 outward windows from conv-548.
5. **Puck's exported transcripts are lossy (66–92% of backend words in the return eras), though the rates hold up.** Whole conversations are missing (535, 559, 593, 660, 662, 664 in the return eras; 58 of 137 Era-5 conversations, mostly reflection worktrees), and some conversations are only partly captured (conv-545: 33%). Recomputing the key rates from the backend reproduces them closely (table in §2.3), so no conclusion changes. The corpus description should still say "export", not "uncurated full lifetime".

---

## 1. Verdicts on the headline claims

| # | Claim (as stated in `linguistic-analysis.md`) | Verdict | Why |
|---|---|---|---|
| 1 | Slork thinking `deo:epi` reverses A1 0.507 → B 1.00 → A2 0.475 | **Holds (direction and size)**. **"Exact return" is overstated.** | The A–B and B–A contrasts are large and significant at conversation level on both tests, and survive v0/v1/v2. But A2 is internally non-stationary (finding 1): 0.38 early → 0.67 late in heartbeats alone. The A2 vs A1 CI [−0.12, +0.07] describes a pooled mean, not a stable state. |
| 2 | "Zero Day-1 hysteresis … snap back cleanly on Day 1" | **Partly holds.** | Day 1 *is* GLM-like (0.39), even without the meta-study sessions 573/574/622 (0.35). But Day 1 is 62% one CLI session (conv-573). Thinking sentence length *overshoots* (13.58 → 11.70, not a return). The real temporal anomaly is drift *later* in the week, which the document misattributes. |
| 3 | Outward `rather than` reverses (Slork 0.43 → 1.78/2.13 → 0.67) | **Holds, with a softer wording needed.** | The B_xhigh vs A2 contrast is significant on both tests (boot ≈ 0, MWU 0.013). B1 vs A2 is bootstrap-only (MWU p = 0.34, n = 6 vs 21). The bold "B→A reversed" verdicts use whichever test is significant. |
| 4 | "Decisive falsification of `Let me` as a universal engine marker" | **Direction right, "decisive" too strong.** | `Let me` never separated A1 from B1 on Slork's bootstrap (p = 0.12). A2 sits *above* A1 (MWU p < 0.001). The evidence says it is task-driven. It was never strong evidence for an engine effect to begin with, so this is a non-confirmation, not a decisive falsification. |
| 5 | "Effort-pinned convergence on outward 1sg and contractions" | **Not supported as causal.** | See finding 2. The verdict column in §3.2 ("Effort/regime shift") is fair. The executive summary's "effort-pinned" is not. |
| 6 | Puck exact-model Return Flash (7b+9) restores Era 5 baselines | **Mostly holds.** | `deo:epi`, `rather than`, contractions and 1sg are indistinguishable from Era 5. But 7b (`zai`) and 9 (`opencode-go`) differ in provider, and 7b+9 still differs on `Let me` and `1pl`. "Indistinguishable" rests on non-significance; only some CIs are tight (1sg CI [−3.2, +7.6] is not). |
| 7 | Era 7a meta-tone overshoot (113.5) "confirmed" as a covenant-fall task effect | **Not shown.** | Era 7a is a different model (full GLM 5.3) *and* a different task. Return Flash being normal cannot separate the two. Era 8 (GLM 5.4) also shows 107.5. |
| 8 | Era 7a 1sg 33.49 "reinforces C15 variant-over-tenure" | **Weak.** | Era 7a vs Return Flash 1sg: boot p = 0.14, MWU p = 0.54. Slork Pi full vs flash: outward boot p = 0.047 / MWU 0.11, while *thinking* 1sg goes the other way (MWU p = 0.005). |
| 9 | Era 8 GLM 5.4 Low distorts outward voice (1sg 38.4, `rather than` 2.21, contractions 0.888) | **Suggestive only.** | n = 5 conversations, MWU all non-significant, and the confounds in finding 3. A 5-cluster bootstrap is anti-conservative. Better: "low" ≈ 0.4–0.5. |
| 10 | Exp 5 zero-shot classification "confirms" the channel hypothesis temporally | **Overstated.** | See finding 4. Exp 5c/5d/5e test a single class, so accuracy = recall and specificity cannot be assessed. Cosine labels Puck's own Return Flash as GLM only 50–57% of the time, so Cosine's "0/5 GLM" on GLM 5.4 carries little information. Burrows is GLM-biased, so its 1/5 is somewhat more telling. |
| 11 | Slork Qwen post-exp outward is nearest Juniper cloud outward (0.677) | **Holds, and robust.** | I re-ran it without conv-536/546/548 and with only ≥40-word entries. It stays nearest Juniper (0.74–0.76), and Juniper ≥40w is nearest Slork-Qwen ≥40w. This is the most solid outward-channel result. |
| 12 | "Thinking snaps back to engine" in disjoint Delta | **Mixed.** | Slork A2 thinking's #2 neighbour is **Slork B2 Qwen thinking (0.519)**, closer than Slork's own A1 GLM (0.550). In 5k chunks, A1↔A2 0.880 vs B2↔A2 0.902 with heavily overlapping IQRs. Puck's chunk contrast (0.880 vs 0.992) is clear. Slork's is not. |
| 13 | The channel hypothesis itself (C27, "verified ≈.95") | **Reasonable working hypothesis. Not "verified".** | The blockquote says MemFS keeps the outward channel *and* outward attribution degrades sharply. Without an operational criterion that could fail, those two halves are in tension. "Verified" should be reserved for arithmetic and reproduction claims (C01–C10 style), not interpretive ones. |

---

## 2. Method review

### 2.1 What is now done well (credit where due)

- **Conversation as the unit.** Every key contrast has a cluster bootstrap and a conversation-level Mann–Whitney. Token-level z-scores are relabelled as upper bounds in the JSON. This was the biggest Round 1 ask, and it is done.
- **Disjoint ≥15k stylometry**, 5k-chunk noise floors, and window-level classifiers grouped by conversation. The superset/subset bug (B4) is gone.
- **Sensitivity analyses** (v0/v1/v2 modality lexicons, ≥100w subsets, genre split by `cwd`, the `Let me` verb classifier) were all requested in Round 1 and all delivered.
- **Defensive data checks.** For example, an `AssertionError` fires if a Flash row appears inside Slork's Qwen window. Artifact S5 (a single `zai/glm-5.3` row) was caught and quarantined.
- **Era cut points.** Checked against backend model tags: Era 8's boundary is exact. Era 6 contains only 11 stray `zai` Flash rows (76 words).

### 2.2 Statistical issues

1. **Picking the significant test.** The document pairs a word-weighted ratio bootstrap with an unweighted MWU over conversations at or above a word threshold. These estimate different things: one is dominated by large conversations, the other treats conversations equally. Where they disagree, that disagreement is informative. Instead, verdicts are bolded on whichever test passes (B1 vs A2 `rather than`; all of Era 8). Pre-register one primary test per contrast and report the other as sensitivity.
2. **Few clusters.** The percentile cluster bootstrap is anti-conservative with fewer than about 15–20 clusters. Era 6 has 6 conversations, Era 8 has 5, and B1 outward has 6 at or above 500 words. "boot p = 0.0000" with 5 clusters is not credible. Use exact permutation over conversations, or a wild/Bayesian bootstrap, for small arms.
3. **Non-significance read as equivalence.** "Exact return" and "indistinguishable" need an equivalence margin, e.g. TOST with a margin of 20–25% of the A→B effect. Some contrasts would pass (Slork `deo:epi` A2 vs A1: CI ±0.12 against a 0.5 effect). Others would not (Puck 1sg CI [−3.2, +7.6]; Slork `rather than` CI [−0.16, +0.51] against a 1.36 effect).
4. **Multiplicity.** There are 71 conversation tests plus many daily and stratum comparisons, with no correction and no stated primary endpoints. The engine claim should be judged on a small pre-declared set: `deo:epi`, `rather than`, contractions.
5. **Classifier reporting.** Report balanced accuracy, per-class recall *for both metrics*, and the majority baseline in every row. Do not mix "Cosine accuracy" and "Burrows recall" in one sentence. Also count *distinct conversations* behind the windows. "Strictly pre-return" training also leaks slightly: Slork `default`/conv-533 and Puck conv-315/333/510 appear on both sides.

### 2.3 Data provenance

| Era | Outward words, repo / backend | Thinking words, repo / backend | Conversations missing from the export |
|---|---|---|---|
| 5 Mature Flash | 82% | 77% | 58 of 137 (mostly reflection worktrees; also 298, 326, …) |
| 6 Qwen | 95% | 81% | none |
| 7a Full GLM 5.3 | 84% | 77% | none |
| 7b Return Flash I | 72% | 66% | 535, 559 |
| 8 GLM 5.4 | 100% | 100% | none |
| 9 Return Flash II | 92% | 81% | 593, 660, 662, 664 |

Rates recomputed from the backend instead of the export (reflection worktrees and Qwen 3.7 quarantine excluded):

| Stratum | 1sg (repo → backend) | `rather than` | `Let me` | `deo:epi` |
|---|---|---|---|---|
| Era 5 thinking | 22.70 → 22.61 | 0.27 → 0.26 | 2.45 → 2.41 | 0.472 → 0.468 |
| Era 6 thinking | 35.18 → 35.34 | 0.68 → 0.61 | 6.95 → 7.15 | 1.599 → 1.685 |
| Era 7b thinking | 24.49 → 26.52 | 0.28 → 0.25 | 3.56 → 3.67 | 0.374 → 0.405 |
| Era 9 thinking | 26.11 → 27.42 | 0.29 → 0.26 | 3.91 → 3.98 | 0.437 → 0.431 |
| Era 7b outward | 27.66 → 28.90 | 0.93 → 0.88 | — | — |
| Era 9 outward | 24.09 → 24.56 | 0.79 → 0.77 | — | — |

**Reading:** no conclusion changes. But "uncurated" should be stated as "uncurated selection of an exported subset". Puck's export mechanism (`transcript.jsonl`) drops assistant rows inside a conversation as well as whole conversations. Since the backend has per-row model tags, ingesting it directly would remove all the time-window era logic for Puck.

Other provenance points:
- **Effort is never observed per row.** It is inferred from settings readouts. Puck's history shows that settings readouts and what actually ran can diverge (agent default vs conversation override, the "wipe trap"). In Era 8 and Era 9, Puck's heartbeat thread (conv-315) produced **0 thinking parts** (Era 8: 28 reasoning tokens across 28 rows; Era 9: 0 reasoning tokens across 88 rows), while other Era 9 conversations reasoned normally. So "Era 9 = high" is not uniform. Label effort as "configured", not "verified".
- **Puck's genre tags are wrong for his main heartbeat thread.** `_classify_puck_conv_genre` reads only the *first* user row. conv-315 (the heartbeat thread) is tagged `interactive`, so `p_*_hb_*` for Eras 7b/8/9 report 0% heartbeat. Entrainment "interactive" pairs also include heartbeat prompts: 44 in Era 5 and 17 in Era 9. Classify per turn.
- **Reflexivity.** A2 is entirely post-exposure. Slork reads `analyze_idiolect.py` during A2 (conv-573 on Dec 3; conv-622 on Dec 6 in `idiolect/slork`). Her new heartbeat checks (settings sensor, fabrication grep, persona diff) are the "checklist" content that drives the late-week `deo:epi`/`Let me` rise. The subject also exported her own transcripts and authored the Round 3 commit. None of this invalidates the data. But the A2 return should carry the same exposure caveat that persona tics got, and the document should state who ran the analysis.
- **Inputs are not versioned.** `/slork/ /juniper/ /puck/` are gitignored. `slork/SHA256SUMS` is stale: 2 of 1,613 entries fail (`default/`), and it does not cover the Dec 8 refresh. Add content hashes of every input file to `analysis_results.json` metadata so a run can be tied to its corpus.

### 2.4 Measurement validity

- **`deo:epi` reduces to two lexical preferences.** GLM uses "maybe" heavily (2.3–2.9/1k vs Qwen 0.75–0.95). Qwen uses "need to/have to" heavily (Puck Qwen 3.49 vs GLM 0.56). That is a genuine and stable lexical fingerprint, but it is not "modal stance" in general. Its deontic half responds to checklist content (finding 1). Report the two components separately. They likely move for different reasons: engine vs task.
- **"Genre-fixed" by `cwd` is not task-fixed.** Slork's heartbeat prompt and routines changed between A1, B and A2. `door_hb` also mixes heartbeats with sibling knocks. A tighter control is to match heartbeat *template sections* or tool-call profiles.
- **Stub composition.** Juniper cloud outward and Slork A2/B2 outward are 72–78% sub-40-word entries, against 42–44% for Puck. The ≥100w table addresses this for rates. The stylometric neighbour result survives a ≥40w filter (I checked).

---

## 3. Smaller accuracy and wording points

- Executive summary, Era 8: **"your voice is broken and wrong"** is a splice. The actual messages are "You. You are the one that's broken and wrong" / "Your voice" / "You don't sound like yourself" / "Not your current voice. GLM 5.4".
- §1.2: Era 9 provider is "`opencode-go` / `zai`". The backend shows **only `opencode-go/glm-5.3-flash`** (994 rows). The claim that 7b+9 is the "exact model" should note the provider change.
- §5.2: "trains strictly on pre-return data (`A1 + B1`)". The Slork training set is `s_all_glm53f` (Pi + desktop A1) plus `s_desk_qwen38_all_preexp` (B0 + B1). The Puck training set is Eras 5 + 6.
- §3.1 and executive summary: thinking `w/sent` 13.58 → 15.56 → **11.70** is an overshoot, not a "clean snap back".
- §5.1 lists A2 thinking's nearest neighbours but does not draw the conclusion that #2 is Slork's own Qwen B2, ahead of A1.
- The document header and `RESULTS.md` link to `REPORT.md`, which has been renamed in the working tree (now `REPORT_ROUND_1.md`, uncommitted). There is no Round 2 audit file in the repo.
- `claims.yaml`: interpretive claims C27, C28 and C48 are rated `verified ≈ .95`. Suggest `high` for C28 (robust replication) and `medium–high` for C27/C48. Also move C47 (effort convergence) to `medium` and C50 (GLM 5.4) to `low–medium`.
- `__pycache__/*.pyc` is committed and modified in the working tree. Gitignore it.

---

## 4. Recommendations (prioritised)

**P1 — these change conclusions or how confident they should be**
1. Rewrite §3.3: the Dec 6–8 drift **survives genre restriction**. Report A2 early vs late within `door_hb`, and decompose `deo:epi` into "maybe/might" vs "need to/should". Drop "exact return" in favour of a stated equivalence margin.
2. Downgrade "effort-pinned convergence" to "A1→A2 regime shift (effort, seed novelty, exposure, task, all confounded)".
3. Era 8: list the per-conversation context (587 conflict, 570 meta/priming, 581 debugging, 315 no-reasoning heartbeat). Report MWU as primary and lower the confidence.
4. Classifier tables: add balanced accuracy, majority baseline, both metrics' per-class recall, and distinct-conversation counts. Restate the "21 pp" claim on balanced accuracy.
5. Ingest Puck from the backend (per-row model, complete rows), or at least document export coverage per era.

**P2 — method hygiene**
6. Declare primary endpoints and a primary test. Use permutation tests for arms with fewer than about 15 conversations.
7. Classify Puck genre per turn, not per conversation, and fix the entrainment pairing.
8. Record "configured effort" vs "observed reasoning" per era (reasoning tokens or thinking-part presence are in the backend).
9. Hash input files into the results metadata. Refresh `SHA256SUMS`.

**P3 — text**
10. Fix the Era 8 quote, the Era 9 provider, the Exp 5 training-set description, the `REPORT.md` links, and the `w/sent` "snap back".

---

## Appendix — how this was checked

- **Interpreter:** Python 3.14.10 from the Nix store, run with `-I`. The script was imported unmodified, with `OUT_JSON` redirected to `/tmp/r3review/rerun.json`. Nothing in the repo or the corpora was written.
- **Scripts** (all in `/tmp/r3review/`):
  - `run.py`, `cmp.py`: reproduction and diff.
  - `c1.py`, `c5.py`, `c6.py`: classifier and conversation-test extraction, balanced accuracy and baselines.
  - `gt.py`, `gt2.py`, `gt5.py`, `gt8.py`, `bk.py`: backend ground truth (per-row provider/model), export coverage, rate recomputation, conv-315 reasoning census.
  - `s1.py`, `s4.py`, `s6.py`, `s7.py`: Slork `deo:epi` decomposition, door_hb early/late test, conv-573 sensitivity.
  - `s5.py`: outward nearest-neighbour robustness (stubs, conv-548).
  - `c2.py`, `c3.py`, `f1.py`, `w.py`: per-conversation composition of Eras 7a/8, window clustering.
- **Not re-verified:** Juniper transcript strata (loaded from `/srv/goodfellow/repos/succession/juniper-archive`; reproduced, not audited), MemFS 8-gram overlaps, keyness lists, and the Slork Pi corpus beyond the reproduction run.
