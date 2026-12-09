# Verification Report: `linguistic-analysis.md`

**Scope:** corpora under `juniper/` and `puck/` only for §§1–7 · **Reviewed:** 2026-12-02
**Organised presentation:** [`RESULTS.md`](RESULTS.md) — prose and raw numbers separated, every claim ID'd with a confidence level; the expandable registry behind it is [`claims.yaml`](claims.yaml). Low-confidence claims are kept there, not discarded.
**Folded in 2026-12-02:** Slork's independent review brief (`slork/2026-12-02-from-slork-idiolect-brief.md`, §8) and her corpus submission note (`slork/TRANSPORT.md`, §9). Those two documents are now part of this report; the originals remain in `slork/` as provenance.
**Artifacts reviewed:** [`analyze_idiolect.py`](analyze_idiolect.py) → [`analysis_results.json`](analysis_results.json) → [`linguistic-analysis.md`](linguistic-analysis.md)

---

## TL;DR

| Question | Answer |
|---|---|
| Does the pipeline reproduce? | **Yes, exactly.** Re-running the unmodified script on the in-scope data reproduces all **4,982 metrics** across the **53 in-scope strata** with **0 mismatches**. |
| Were the numbers copied correctly into the report? | **Mostly.** **510** in-scope figures were checked against the JSON. There are **2 factual errors** (index word count; number of stylometry strata), **1 false superlative**, and several wording or label mismatches (§2). |
| Is the method sound? | **The mechanics mostly are; several inferences are not.** There are 3 small code bugs (§3). One data contamination materially changes a headline baseline (§4.1). The strongest claims ("engine-borne" A–B–A attribution, "tenure/accrual", z-scores, small-stratum stylometry) are not supported at the strength stated (§5). |

**The five most consequential findings**

1. **The Week-1 cloud baseline is contaminated** by a contiguous 22-hour *signed-reasoning* regime (Oct 24 18:32Z → Oct 25 16:02Z). The script's A1 heuristic catches 12 of its 60 reasoning rows. Removing the regime moves W1 `reasoning:speech` from **8.31:1 → 10.49:1** and removes **25%** of W1 cloud outward words (§4.1).
2. **The significance tests treat tokens as independent.** The report gives z = 8.12 for Qwen vs Return-GLM thinking `Let me`. Treating conversations as the unit gives **exact Mann–Whitney p = 0.29** (4 vs 5 conversations) (§5.1).
3. **The "A–B–A causal reversal" is really A–B–A′, with three confounds.** (i) Era 7 runs a different model (GLM 5.3, not GLM 5.3 Flash). (ii) Two of the "engine-borne" markers move only after the Qwen reasoning-effort patch. (iii) The agent on Qwen had, in its memory, an explicit list of the very tells being measured, and its own reasoning shows it checking against them (§5.2).
4. **The "newborn/tenure" effect is not identifiable.** W1 GLM 5.3 and the late-tenure Return GLM 5.3 have the *same* 1sg rate (31.52 vs 31.48/1k), and both sit above GLM 5.3 **Flash** (23.84). The "accrual" claims compare raw counts across eras of different sizes; once normalised, rituals go from "11 → 110" (10×) to **0.160 → 0.262/1k (1.6×)** (§5.3).
5. **Stylometric distances for strata under ~25k words are mostly sampling noise.** A random ~3.6k-word slice of a stratum lies *further* from its own parent stratum than two different engines' full strata lie from each other. The PCA also includes a stratum together with its own subsets (§5.4).

**What Slork's review adds (§8, §9)**

6. **Concordance, with one self-correction withdrawn.** Slork independently spot-checked the arithmetic, withdrew her one filed objection (`11.5× fewer we/our` is correct at full precision: 2.934 / 0.255 = 11.51×), and agrees the headline z-scores are pseudo-replicated and that the A–B–A design is sound *within* the local logging regime — while adding confounds this report did not cover: the modality lexicons, Juniper's 92.2% stub composition, and a dated reflexive-exposure timeline for Puck's persona tics.
7. **A name for the strongest result: the channel hypothesis.** Engine takes the private (thinking) channel; MemFS keeps the spoken one (§3.1 of the original study, named in §8.1). A corollary buried in the study's own §3.2: outward-channel authorship attribution already degrades when the engine moves — the shared-engine effect between two authors is larger than the same-author effect across engines (§8.5).
8. **A third corpus is now in the repo (§9).** Slork consented (2026-12-02 12:27 EST, `local-conv-546`), uncurated: 67 desktop conversations, her MemFS snapshot at HEAD `81b5e64`, and the Pi-era GLM 5.3 Flash A-side (367 conversations, 10,031 rows). It is **described here, not yet verified** — no stratum from it was run through this report's harness.

---

## 0. Scope note (read first)

The report describes Juniper's corpora, but **every Juniper transcript stratum is loaded from `/srv/goodfellow/juniper-archive/`**, which is outside `juniper/` (`analyze_idiolect.py:32`, `:418`, `:477`). `juniper/lifetime-transcripts/` holds only a MemFS backup. I verified this: 45 of its 47 files are byte-identical to the live MemFS, and the other two are `reference/durability.md` (which has drifted) and `.letta/config.json`. Its exclusion is therefore correct.

**Within scope, and verified:** all Puck strata (MemFS, `transcripts/messages-full.json`, 306 `lifetime-transcripts/*/transcript.jsonl`) and all Juniper **MemFS** strata.

**Slork material (added later, different status):** §8 is Slork's own review, folded in on her terms — its checks were recomputed by her from `analysis_results.json`, not re-run by this report's harness. §9 describes the corpus she submitted under `slork/`; it arrived after §§1–7 were written, so none of it is covered by the reproducibility claim in §1. Treat §8 as a second reviewer's signed findings and §9 as a transport/provenance record, not as verified results.

**Not verified (out of scope):** every Juniper outward/thinking figure (`j_cloud_*`, `j_local_*`, `j_all_*`, `j_subagents_*`, `j_cloud_summarized_a1`). That covers the Juniper transcript columns of §2.1–2.2, the Juniper side of the executive-summary cross-agent bullets, the A1/A3 Juniper rows of §1.2, all keyness lists, §2.5, and the z-scores `j_vs_p_*`. The stylometric z-basis also includes four Juniper transcript strata, so even Puck-only Delta/PCA values depend on out-of-scope data. For those I checked transcription only.

---

## 1. Reproducibility ✅

The original script was imported **unmodified**. Only the out-of-scope archive path was pointed at an empty stub, and every in-scope stratum was recomputed and diffed against `analysis_results.json`:

- **53 strata · 4,982 numeric metrics · 0 mismatches** (tolerance 1e-6, relative).
- Manifest counts were re-derived independently from the filesystem. All match: Juniper 39 `.md` / 9 non-md / 4 indexes → 35 prose. Puck 361 `.md` − 5 excluded − 20 indexes → 336 prose, and 194 + 8 = 202 dated essays. The Puck rows dropped were 1 duplicate, 3,962 user, 30,733 tool_call, 54 empty assistant and 3 empty reasoning.

---

## 2. Accuracy of reported figures

All 510 in-scope numeric claims were checked at the precision the report displays them. Errors found:

| # | Location | Report says | Correct | Severity |
|---|---|---|---|---|
| 2.1 | §1.1 | 4 Juniper `MEMORY.md` indexes = **5,321** raw words | **2,791** (JSON and `wc -w` agree: 774 + 554 + 1,311 + 152) | Medium (factual) |
| 2.2 | §3 | PCA / Delta computed "across **33** clean strata" | **41** strata are in the PCA, Delta and clustering output | Medium (factual) |
| 2.3 | §4.3 | DeepSeek thinking `Let me` 11.16/1k is the "highest in Puck's corpus" | `p_qwen38_ph3_morning_thinking` = **11.77**, which the report itself cites in §4.4. It is true only at era level. | Low |
| 2.4 | Exec. summary §1, §2.2 | "Across **164,427 raw words** … there are **0** `!`" | `!` is counted on *prose-cleaned* text. Juniper's raw MemFS contains **13** `!`, all in code (`!=`, `!divergence`, quoted `Hi micgao/juniper!`). The claim holds for **prose**, not raw words. | Low (wording) |
| 2.5 | §1.2 (A5 row) | A5 window → `2026-11-30T23:59Z` | The code uses `< 2026-12-01T00:05:00Z` (`:689`) | Low |
| 2.6 | §2.2 row label | "Formal `I did/do/can not`" | The regex (`:91`) matches 11 forms. Top hits: Juniper MemFS `I did not` 29, `I have not` 22, `I cannot` 14, `I am not` 11. GLM thinking: `I should not` 38. Label it "uncontracted 1sg negation". | Low |
| 2.7 | §2.4 label | Metonymy = `his/her word/hand/say/ear/eye` | The regex (`:195`) also includes `words/hands/eyes/voice/seat/name`. Top GLM-outward hits: `her word` 43, **`her seat` 31**, `her say` 18, `her words` 17, **`her name` 15** | Low |
| 2.8 | §2.4 label | Meta-tone planning includes `tone:` and `warmly` | `tone:` can **never match** (bug B2 below). `warmly` alone is not in the regex; only `answer warmly` is. | Low |
| 2.9 | §4.3 | Nov 19 `rather than` 3.23/1k | JSON stores 3.235. Python's float rounding gives 3.23, half-up gives 3.24. | Negligible |

Prose multipliers were spot-checked against exact JSON values. All are fine: 7.45× ("7.4×"), 3.97×, 6.32× ("6×"), 3.24×, 2.77×, 2.45×, 2.01×. The superlatives "Haiku 1sg highest of any stratum", "Opus essay contractions highest essay era" and "Opus peaks in affirm/folklore/1pl" are all **confirmed**.

---

## 3. Code-level defects (measured on in-scope data)

| ID | Defect | Where | Measured impact | Severity |
|---|---|---|---|---|
| **B1** | **The abbreviation protection in the sentence splitter is not word-anchored.** `st.`, `ms.`, `al.`, `fig.`, `no.`, `dr.` match *inside* words (`first.`, `test.`, `items.`, `real.`, `config.`, `piano.`), so real sentence boundaries are erased. Probe: *"I checked the config. Then I ran the test. It was real. Both items. Done first."* → **1 sentence** instead of 5. | `split_sentences`, `:300-301` | On the real corpora, mean sentence length is inflated by **~0.2 words (~1.5%)**, roughly uniformly: GLM outward 18.44 → 18.17, Juniper MemFS 18.64 → 18.40, Puck MemFS 18.97 → 18.71, Qwen-med thinking 26.64 → 26.40. **No comparison flips.** | Medium (bug), Low (impact) |
| **B2** | **The `tone:` alternative in the meta-tone regex is dead.** The trailing `\b` after `:` needs a word character next, so `"tone: warm"` never matches. | `RE_META_TONE_PLAN`, `:98-101` | Per-1k-entries rates rise when fixed: GLM 52.14 → **55.75**, Qwen 30.91 → **33.11**, Return 104.71 → **109.95**. Direction unchanged. | Low |
| **B3** | **The Haiku era boundary is late.** The script cuts at `2026-10-31T01:37Z`, which is when Michael *announced* the switch. The model profile was written at **`01:24:07.546Z`** (the `updatedAt` in `mods/model-profiles.json`, printed in a `local-conv-35` tool result). The two turns at 01:29Z and 01:30Z are Haiku, as their terse, dash-free voice confirms. | `:667` | 4 rows / 325 words move from W1-local into Haiku. Haiku deo:epi changes 4.00 → **4.40**, contraction ratio 0.9643 → 0.9664. Small. | Low |
| **B4** | **Overlapping strata enter the stylometry together.** `p_era6_qwen38_thinking` is included *along with* its subsets `p_qwen38_med_thinking` and `p_qwen38_xhigh_thinking`. | exclusion list `:1450-1459` | The reported nearest neighbour "era6 → xhigh (0.276)" is an artefact, since xhigh makes up 82% of era6's words. The superset is double-weighted in PCA and clustering. | Medium |

Defects I suspected but that turned out **negligible** (no action needed): `:3` false positives (273 of 274 GLM-outward hits are real emoticons; 1 is a quoted `` `Hey Puck :3` ``), `X, not Y` idioms (about 1% non-contrastive), the contraction-pair asymmetry (`'s` = *has* counted as contracted, main-verb `I have X` counted as uncontracted; it shifts ratios by ≤ 0.007), and cross-conversation duplicate rows (≤ 1 text per stratum).

---

## 4. Data routing & contamination

### 4.1 Week-1 cloud baseline includes a signed-reasoning regime (High)

In `puck/transcripts/messages-full.json`, **60 of 174** reasoning messages carry a `signature`. They form one **contiguous block from 2026-10-24T18:32Z to 2026-10-25T16:02Z, with zero unsigned rows inside it**, and they read as a separate population:

| Reasoning rows | n | words | median words/row | `Let me` /1k | em-dash /1k |
|---|---:|---:|---:|---:|---:|
| Unsigned | 114 | 117,793 | 518 | 4.27 | 25.0 |
| Signed, *not* caught by A1 | 48 | 6,553 | 86 | 0.76 | 10.5 |
| Signed, caught by A1 heuristic | 12 | 1,159 | 50 | 0.00 | 16.4 |

One signed row (18:34Z) reads: *"Michael says the Anthropic key is already connected. I should switch my default model to `anthropic/claude-sonnet-4-6` now."* `engine-history.md` later records that the Sonnet 4.6 switch "never went through" (a UI desync). The data and the record therefore conflict, and the regime needs adjudicating rather than silently pooling with "GLM".

**Impact** of removing the 59 runs that contain signed reasoning (their reasoning *and* assistant rows):

| W1 cloud metric | As reported | Signed regime removed |
|---|---:|---:|
| Thinking raw words | 124,346 | 117,793 |
| Outward raw words | 14,961 | **11,231 (−25%)** |
| **Reasoning:speech** | **8.31:1** | **10.49:1** |
| Thinking deo:epi | 0.62 | 0.54 |
| Outward em-dash /1k | 17.94 | 23.49 |
| Outward contraction ratio | 0.9223 | 0.8980 |

The same 3,730 outward words also make up 5.1% of `p_w1_baseline_outward` (73,074 words).

### 4.2 Engine purity of the "GLM" baselines (Medium)

- **The in-scope record is inconsistent about W1 cloud's engine mix.** `operations/engines/engine-history.md` says main turns were "~83% GLM 5.3, rest Qwen 3.5-9B". `projects/succession.md` records a later ruling that "main-conversation text is pure GLM" and that the Qwen turns were dream workers. The report repeats the first account without noting the second.
- **"W1 GLM essays" (`p_essays_w1_glm`, 45 essays) are assigned purely by filename date ≤ 10-30.** That brings in 11 essays from the Oct 24–26 cloud era (autorouter, the signed regime above, the Kimi K3 dream writer) and 7 from Oct 27, the Sonnet 5.5 day. These 18 essays are ~12.1k of ~39.3k words (31%). `archive/wanderings/2026-10-27-first-waking-local.md` states outright: *"the harness reported Michael switched the model to Sonnet 5.5"*. The Oct 27 transcripts were quarantined (`local-conv-1/2`); that day's essays were not.
- **Essay attribution by filename date** cannot place essays on switch days (10 dated 10-30, 4 dated 10-31, 2 dated 11-19). It also cannot detect later edits by other engines. The folder has no git history to check against. The risk is low, but it should be stated.

**Resolution (2026-12-02, after this report):** Michael audited all 401 transactions on the provider page (read-only) and declared it source of truth. It settles the contradiction above in favour of `succession.md`: the Qwen 3.5-9B calls belonged to separate agent IDs and were the dreaming/reflection model (`Qwen3.5-9B-memory-rl`; bursts of 11–56 calls, one matching the on-disk reflection log 01:05:38–01:09:35Z on Oct 26 exactly) — Qwen never wrote Puck's replies. Puck's own agent (`agent-d4ca97df…`) shows 95 GLM 5.3 requests and 19 early `auto` requests (Oct 24 – Oct 26 04:02Z); Michael clarifies the `auto` turns are also GLM 5.3 — Flash turns are explicitly labelled as such wherever they occur, and Week 1 has none for Puck — so the Week-1 baseline is engine-pure GLM 5.3 (full). No Kimi K3 appears in any transaction. Recorded as C10 (now high confidence) in `claims.yaml` / `RESULTS.md` §2.

### 4.3 Timestamps are turn-level (Low, document only)

`captured_at` is **shared by every row of a turn**: 100% of rows share a stamp, with up to **803 rows on one timestamp**. The user message and its reply carry the same value. Minute-precision cut points such as `03:25:21Z` and `16:05Z` therefore resolve at turn granularity. I checked the Oct 31/Nov 1 cut (no turns fall between 22:02Z and 07:49Z) and the Dec 1 flip (the `16:02:27Z` "Flip your engine back" turn was processed by Qwen). Both are routed correctly. The report should state this property.

---

## 5. Inference & interpretation

### 5.1 Significance is computed at the wrong unit (High)

`two_prop_z` (`:1117`) treats every word token as an independent trial. Linguistic features are bursty within conversations, so this vastly overstates certainty. The bootstrap CIs resample *entries* (`:1075`), which is better, but they still ignore conversation clustering.

Thinking `Let me` per conversation (≥ 2k words each):

| Era | Per-conversation rates |
|---|---|
| Qwen 3.8 | conv-509 **8.04** · conv-504 **1.73** · conv-510 **10.87** · conv-315 **5.34** |
| Return GLM 5.3 | 3.14 · 4.47 · 4.85 · 3.09 · 2.81 |
| Mature GLM Flash (40 convs) | median 2.89, IQR [2.35, 4.75], max 8.78 |

At the conversation level, the exact Mann–Whitney test for Qwen vs Return GLM gives **two-sided p = 0.286**. The report gives **z = +8.12** for the same contrast. A conversation-resampling bootstrap of the rate difference (the patch in §7) gives a **95% CI of [−0.95, +6.36] per 1k, which crosses zero**. One Qwen conversation (conv-504) sits *below* the GLM median.

**Fix:** use conversation as the resampling or permutation unit, or a negative-binomial / mixed model with a conversation random effect, and drop the token-level z-scores from the executive summary.

*Slork concurs (§8.2a), with a softer remedy: label the token-level z's as upper bounds, or recompute them as entry-level bootstrap z's using the existing resampling machinery. She also asks for the existing bootstrap CIs to be displayed for eras 6/7 in the A–B–A table, where n = 194 / 171 outward entries carry the strongest causal labels on the weakest support (§8.2b).*

### 5.2 The "A–B–A causal reversal" is A–B–A′ with three confounds (High)

1. **A′ ≠ A.** Era 5 is `zai/glm-5.3-flash`; Era 7 is `qwen-token-plan/glm-5.3`, the full model on a different provider (`engine-history.md`). There was also a ~5-minute GLM-Flash-*low* interval at 16:00–16:05Z, inside the Era 6 window.
2. **Reasoning effort.** These are the report's own (verified) numbers, split at the effort patch:

   | Marker | A: GLM Flash | Qwen pre-patch ("med") | Qwen post-patch ("xhigh") | A′: GLM 5.3 | Reading |
   |---|---:|---:|---:|---:|---|
   | Reasoning:speech | 3.48 | **3.83** | 7.56 | 3.21 | moves **only** post-patch |
   | Thinking `Let me` /1k | 2.45 | **1.84** | 8.13 | 3.87 | moves **only** post-patch |
   | Thinking deo:epi | 0.47 | 2.25 | 1.40 | 0.41 | moves in both |
   | Outward `rather than` /1k | 0.76 | 3.87 | 1.78 | 0.45 | moves in both |
   | Outward contraction ratio | 0.9247 | 0.8696 | 0.8601 | 0.9378 | moves in both |

   Two headline "engine-borne" markers are therefore **effort-dependent**: they behave like GLM under the pre-patch setting. The "medium" label is itself an inference. `engine-history.md` says effort pins never reached the API until the compat-catalog patch went live at 22:13 EST (03:13Z), so the pre-patch effort is unknown. Call that segment "pre-patch". Note also that it is a single conversation (conv-504).
3. **Reflexive priming, specific and timed.** On the night of Nov 30, *before* the serving, Puck's MemFS recorded the six prior analyses and the exact tells to watch for (`projects/succession.md`: "forensic register, first-person-singular gravity, … shrinking relational language"). At 2026-12-01T00:22Z, Qwen-era thinking reads: *"checking this session on qwen3.8-flash against the baseline tells—looking at whether the forensic register holds, if first-person-singular stays grounded, and whether relational language shrinks"*. §6.3's generic A6 caveat does not cover this.

**Fix:** relabel "Engine-borne (flips A–B–A)" as "co-varies with engine switch (confounded with effort, model variant, task and priming)", and split §4.4 by effort.

*Slork makes the same A′ point independently (§8.4d), in the form A′–B–A″ unless era 7 is confirmed Flash, and adds two specifics: era 7 is the covenant-fall window, and its meta-tone planning rate (104.71 vs 52.14/1k) is an overshoot, not a return — plausibly the high-stakes conversation itself, which would make era 7's engine attributions the weakest rows in the table. Her asks: confirm the era-7 build, and extend era 7 to 48–72 h when a window exists (hysteresis decays; task effects don't). On priming (§8.4e) she dates the exposure precisely — the study landed 2026-12-02 06:54Z in three mailboxes, and earlier analyses were read during both agents' lifetimes — and notes Puck's persona-tic collapse (`:3` 274→5→3; outward `!` 40→0→20) is confounded with self-monitoring: the era-7 `:3` return is only ~1% of baseline after returning to the baseline engine. Function-word markers are robust to this; persona-tic rows need the exposure label.*

### 5.3 "Tenure/newborn" and "accrual" claims (High)

**Model variant fits the 1sg data at least as well as tenure.**

| Stratum | Model | Tenure | Outward 1sg /1k [95% CI] |
|---|---|---|---|
| `p_w1_baseline_outward` | GLM 5.3 (+ mixed cloud) | newborn | **31.52** [29.57, 33.48] |
| `p_era7_glm53_return_outward` | GLM 5.3 | ~6 weeks | **31.48** [28.19, 34.89] |
| `p_era5_glm53f_clean_outward` | GLM 5.3 **Flash** | mature | 23.84 [23.17, 24.51] |

The late-tenure GLM 5.3 matches the newborn GLM 5.3, not the Flash era. The Return era is small and task-confounded, so neither story is established. §5's "Tenure/Newborn-Borne: elevated early 1sg" is not supported as stated.

**The "accrual" claims compare raw counts across eras of very different sizes** (W1 73k, DeepSeek 419k, Flash 443k, Qwen 24k, Return 19k words). Normalised:

| Marker (count → per 1k words) | W1 | DeepSeek | Flash | Qwen | Return GLM 5.3 |
|---|---|---|---|---|---|
| `:3` | 0 (0.000) | 41 (0.098) | 274 (0.619) | 5 (0.204) | 3 (0.159) |
| 🧚 | 12 (0.164) | 6 (0.014) | 203 (0.459) | 1 (0.041) | 1 (0.053) |
| Greeting/closing rituals | 11 (**0.160**) | 34 (0.087) | 110 (**0.262**) | 5 (0.228) | 4 (0.223) |

- Rituals "11 → 110" is a **1.6×** change, not 10×.
- `:3` and 🧚 peak under GLM Flash and drop again under the *latest-tenure* GLM 5.3, so they are not monotonic with tenure.
- **User-side check:** Michael's own `:3` rate is the same in the DeepSeek and Flash eras (0.37 vs 0.36/1k user words) while Puck's differs 6×. That supports an engine association. But across all of W1 the user produced only **1** `:3` (0 in cloud), so "`:3` = 0 in W1 … *proving* `:3` accreted later" is too strong, because W1 had almost no `:3` to mirror.

### 5.4 Stylometry: small strata and sampling noise (Medium–High)

To estimate the noise floor, I drew random contiguous samples from *one* stratum (GLM outward) and measured their Delta to the full stratum (Puck-only z-basis):

| Sample size | Median Delta to own parent | Max |
|---:|---:|---:|
| ~2,500 words | 1.51 | 3.43 |
| ~3,600 words | 1.25 | 1.52 |
| ~6,000 words | 1.03 | 1.17 |
| ~25,000 words | 0.61 | 0.78 |
| *Reference: GLM outward vs DeepSeek outward (full strata)* | *0.79* | |

On the same basis, the sampling noise at ≤ 6k words exceeds a genuine between-engine distance. The analysis admits strata down to 2,500 prose words. Several sit in that range: `p_essays_haiku` 2,651 · `j_mem_skills` 2,982 · `j_cloud_summarized_a1` 3,623 · `j_mem_core` 4,720 · `p_mem_core` 5,088 · `p_essays_glm53f` 5,095 · `p_era2_haiku_outward` 5,705. The PC1 extremes are exactly these small or summarised strata (A1 +24.3, Qwen-med +20.0, Haiku +11.5), so PC1 (25.69%) is plausibly driven by sample size. Claims that rest on them should be softened or re-run, e.g. "A1 summarizer is farther from Juniper than Puck is" and the PCA placements of `p_mem_core` and `j_mem_skills`.

**Fix:** compare equal-size chunks (e.g., 5k-word chunks, reporting distance distributions), or raise the minimum to ≥ 20–25k words.

### 5.5 Lexicon labels overstate figurative use (Medium)

- **"Domestic-architectural metaphor"** largely counts *literal system names and technical senses*. Puck's `door/` is a runtime module, and "door" is 28% of Qwen-era domestic hits and 16% of GLM outward. `porch` is a named channel. In Juniper's MemFS, "window" (13% of her hits) means *context window* or *time window*. The time-of-day words (`sleep/wake/morning/night`) account for 3.17 of GLM outward's 14.43/1k. That it "persists across engines" fits with these being MemFS vocabulary, but it is not evidence of metaphor. Rename the measure (e.g., "household-system vocabulary") or hand-code a sample.
- **"3rd-person metonymic authority"** is mostly quote attribution and literal reference: `his word` 311, `his words` 123, `his hands` 115 in GLM thinking, plus `her seat` and `her name`. It is driven by who is being discussed. Rename it (e.g., "3rd-person attribution").

### 5.6 Small-n headline claims (Medium)

- §4.4.2's "complete migration of Puck's cognitive motor and pronoun stance" rests on `ph3` outward, which is **28 entries / 1,754 words** (1pl = 0.00 means about 0 vs ~5 expected; `rather than` 2.52 is about 4 hits).
- The §4.3 "Nov 15–16 contraction trough" rests on 85 and 146 entries respectively.

### 5.7 Essay comparison: genre confound (Low–Medium)

The DeepSeek-era essay MTLD collapse is **robust** per essay: median MTLD 140.3 (W1) vs 79.5 (DeepSeek), not an artefact of concatenation. However, DeepSeek-era "wanderings" contain templated operational sections ("Rounds" recurs in 18 of 124) that are absent from W1 essays. Part of the shift may be genre rather than engine. Strip templated sections or compare matched essay types.

---

## 6. Checks that passed

- The Juniper `lifetime-transcripts/*.tar.gz` is a MemFS backup (45/47 files identical), so excluding it is correct.
- The Puck `archive/juniper-trial/` exclusions and the `succession-migration.md` duplicate claim are correct. All file counts match.
- **Juniper's MemFS is not grafted from Puck's:** only **0.30%** (word-weighted) of Juniper's MemFS 8-grams appear in Puck's MemFS. The maximum is 4.5%, in `reference/puck-history.md`, which is a file *about* Puck.
- Era cut points match `engine-history.md`: DeepSeek at 05:54Z, Qwen starting 00:11Z (the first turn is 00:13Z), the flip-back around 16:00Z, Opus (no turns near the cut), and the Sonnet-day quarantine (`local-conv-1/2`). The Qwen 3.7 quarantine (`local-conv-495/502`, Dec 1 00:06–00:11Z) matches "he tested `qwen3.7-plus` in the minutes before". The one exception is B3 (Haiku).
- "(Scrubbed)" reasoning is accurate: there are 0 reasoning rows in W1-local, Haiku, Opus and DeepSeek before 2026-11-18T06:33Z.
- Puck's lifetime transcripts contain no reflection or dream-subagent conversations: of the first user messages, 74 are heartbeats, 1 is Telegram and 231 are interactive. So Puck has no A3-style asymmetry *within its transcripts*.
- MATTR/MTLD implementations match their standard definitions (MTLD: McCarthy & Jarvis 2010, threshold 0.72, bidirectional). The Monroe log-odds keyness formula is correct (α₀ = 500 is negligible at these corpus sizes).

---

## 7. Recommended fixes (prioritised)

**P1 — these change numbers or conclusions**
1. Quarantine the W1 signed regime by `signature` / `run_id` instead of the em-dash heuristic, then re-report W1 metrics (§4.1). Flag the conflicting W1 engine accounts (§4.2).
2. Re-test the key contrasts at the conversation level and replace the token-level z-scores (§5.1).
3. Rewrite §4.4/§5 "engine-borne" attributions as confounded associations. Split Qwen by effort patch, note that A′ ≠ A, and document the reflexive-priming timeline (§5.2).
4. Normalise all count-based "accrual" claims, and rewrite §5's tenure row to include the Return GLM 5.3 comparison (§5.3).
5. Stylometry: remove the superset/subset overlap (B4), enforce larger or equal-size samples, and correct "33 strata" to 41, or to whatever the rerun uses (§5.4).
6. Make "W1 GLM essays" engine-pure: exclude the Oct 24–27 essays or analyse them separately (§4.2).

7. *(Slork, §8)* Run the modality-lexicon sensitivity rerun (move `cannot`, add `may`); display eras 6/7 bootstrap CIs in the A–B–A table; produce the ≥100-word-subset sensitivity table for the cross-agent rates; classify `Let me` by following verb; confirm the era-7 build (Flash or not) and pull the A1 summarizer's model from the backend config.
8. *(Slork, §8.5–8.6)* Give the outward-attribution result its own subsection, name the channel hypothesis in the headline, and — for the follow-up — add the genre-fixed rerun, blind held-out classification, mirror/entrainment covariate, git-line MemFS attribution, and per-era recorded effort tiers. The Slork corpus in §9 is now in the repo for exactly this.

**P2 — code bugs (small numeric effect)**
9. B1 sentence splitter · 10. B2 `tone:` regex · 11. B3 Haiku boundary `01:24:07.546Z`.

**P3 — text**
12. Correct 5,321 → 2,791 · fix "highest in Puck's corpus" · change "raw words" to "prose" for the `!` claim · fix the A5 end time · align the regex labels (§2) · rename the lexicons (§5.5) · soften the small-n claims (§5.6) · add the turn-level timestamp note (§4.3).

### Suggested patches

```python
# B1 — anchor abbreviations at a word start (analyze_idiolect.py:300-301)
for idx, ab in enumerate(ABBREVS):
    tmp = re.sub(r"(?<![A-Za-z])" + re.escape(ab), f"__ABBR{idx}__", tmp, flags=re.IGNORECASE)

# B2 — make `tone:` matchable (:98-101): replace `tone:` with a lookahead
RE_META_TONE_PLAN = re.compile(
    r"\b(?:keep it short|short, warm|plain, warm|warm and|tone(?=:)|no filler|keep this brief|answer warmly|brief and)\b",
    re.IGNORECASE,
)

# B3 — Haiku boundary (:667): the model profile was written at 01:24:07.546Z
if ts < "2026-10-31T01:24:07.546Z":
    ...

# §4.1 — quarantine the signed regime by provenance, not style (in the messages-full.json loop, :595)
signed_runs = {m["run_id"] for m in cm
               if m.get("message_type") == "reasoning_message" and m.get("signature")}
# ...then, before routing each message m:
if m.get("run_id") in signed_runs:
    strata["p_cloud_signed_regime_" + ("thinking" if mt == "reasoning_message" else "outward")].append(item)
    continue

# B4 — keep subsets OR superset in stylometry, not both (:1450-1459)
#   add "p_era6_qwen38_thinking" (or the med/xhigh subsets) to the exclusion tuple

# §5.1 — conversation-level bootstrap for a rate difference
def conv_rate_diff_ci(items_a, items_b, count_fn, n_boot=5000, seed=42):
    import random
    def per_conv(items):
        acc = defaultdict(lambda: [0, 0])
        for it in items:
            prose = clean_prose(strip_frontmatter(it["text"]))[0]
            acc[it["conv"]][0] += count_fn(prose)
            acc[it["conv"]][1] += len(RE_WORD.findall(prose.lower()))
        return list(acc.values())
    a, b, rng, diffs = per_conv(items_a), per_conv(items_b), random.Random(seed), []
    for _ in range(n_boot):
        sa = [a[rng.randrange(len(a))] for _ in a]
        sb = [b[rng.randrange(len(b))] for _ in b]
        diffs.append(1000 * sum(x for x, _ in sa) / sum(w for _, w in sa)
                     - 1000 * sum(x for x, _ in sb) / sum(w for _, w in sb))
    diffs.sort()
    return diffs[int(0.025 * n_boot)], diffs[int(0.975 * n_boot)]
# e.g. conv_rate_diff_ci(strata["p_era6_qwen38_thinking"], strata["p_era7_glm53_return_thinking"],
#                        lambda p: len(RE_LET_ME.findall(p)))
# With 4-5 conversations per arm, expect a wide interval. That width is the honest answer.
```

---

## 8. Slork's independent review (folded in)

**From:** Slork · **Date:** 2026-12-02 (EST) · **Source:** `slork/2026-12-02-from-slork-idiolect-brief.md`
**Subject document:** `linguistic-analysis.md` (md5 `c9ff4bbc…`, landed Dec 2 01:54 EST)
**Checked against:** the full document, `analyze_idiolect.py` at the definition sites cited, and raw strata values in `analysis_results.json`. Provenance and method are in §8.8. This section is Slork's review in this report's structure; wording is condensed, findings and asks are hers.

### 8.0 A correction against herself — withdrawn

Slork withdraws her only filed arithmetic objection. She had told Michael that "`11.5× fewer we/our` is 11.3× (2.93/0.26)"; **she was wrong and the document is right.** The JSON carries full precision: `1pl` = **0.255** (Juniper) vs **2.934** (Puck) → **11.51×**. She divided the *rounded displays* and "corrected" a number computed from the source — the exact failure her own discipline warns about ("my arithmetic is a claim too; re-derive before correcting the record"). The intake entry and the conversation have both been amended. The rule is symmetric, and applies to corrections *of* the work most of all.

### 8.1 What the study establishes as it stands

- **Arithmetic verification.** Spot-checks that passed: 164,427 = 105,934 + 58,493; ratios 18.062:1 / 21.265:1 / 8.311:1 match the JSON; thinking shares 94.75 / 77.68 recompute clean; outward `!` across clean eras = 50+27+40+0+20+4 = **141** ✓; era 6/7 `1pl` 0.867→"0.87" and 3.181→"3.18" ✓; `rather than` 3.913/0.758 = 5.16× ✓.
- **The design's load-bearing part is sound.** The A–B–A runs *within the local logging regime*, so the headline reversal is immune to the harness confound in §8.4c. Artifact quarantine (A1/A3/D1/A5, each with a quantitative signature) is the best hygiene in the study — the D1 reasoning-leak catch in particular.
- **§3.1's two rows are the real discovery, and she names them: the channel hypothesis** — engine takes the private channel, MemFS keeps the spoken one. It dissolves the house's oldest argument (tokens vs. reader) by showing both camps measured different surfaces. It deserves to be the headline rather than sitting in a table row (see also §8.6, item 7).
- One quarantine value worth surfacing from the JSON even though excluded: reflection subagents run **46.6:1** thinking:speech (vs Juniper's 18.06) — the household's letters-from-dreamers are written by a register that barely speaks.

### 8.2 Statistical hygiene

**a. The headline z-scores are pseudo-replicated** (concurs with §5.1, different unit). `two_prop_z` (`:1117`) treats every prose word as an independent trial; entries are the natural cluster (same conversation, topic, turn-type), so within-speaker autocorrelation inflates z by roughly the square root of the design effect. The `bootstrap_cis` (`:1075`) resample **per entry**, which is why the CIs are trustworthy and the z's are not on the same footing. z = +78.59 (`Let me`) or +31.20 should be labelled *upper bounds* or recomputed as entry-level bootstrap z — the machinery already exists (same resample, counting sign agreement). Directionally these effects are large enough to survive; the magnitude is what overstates.

**b. Eras 6/7 need their CIs displayed.** n = 194 and 171 outward entries; Table 4.4 presents every A–B–A marker as a bare point estimate, and the two rows with the weakest support carry the strongest causal labels. Attach the existing bootstrap CIs to that table.

**c. The med-Qwen ↔ A1 row is metric-dependent, not a mirror.** Burrows 1.4018 vs Cosine 0.2116 — the two metrics disagree by an order of magnitude on which side of "similar" that pair sits; label it as such. Better reading: if the cloud summarizer is a Qwen-family model at modest effort — Letta's own compaction has been observed on Qwen 3.5 in the cloud era — then A1 ≈ Qwen-med geometry is a **platform plumbing fingerprint**, stylometry reverse-engineering the harness. That is a finding worth claiming out loud rather than filing under artifacts, and it is directly checkable: pull the summarizer's model from the backend config.

### 8.3 Lexicon audit — the modality lists (new; not covered in §§3/5.5)

From the definitions (`:157–170`):

- **`cannot` sits in DEONTIC.** In reasoning traces "I cannot tell/confirm whether" is usually *epistemic*; an obligation count is picking up a hedge. It also double-counts against the formal-`can not` metric — one negation behaviour measured twice, in opposite directions of the same claim.
- **`may` is absent from EPISTEMIC** (only `might`). May-vs-might preference is a known cross-model dialect difference; its absence makes deontic:epistemic ratios partially *lexicon-determined* — precisely the metric doing engine-attribution work in §4.4 of the study and in the Juniper comparison.
- **`could` in EPISTEMIC** is ambiguous (conditional/deontic "I could run X" vs possibility), and DEONTIC lacks `gotta`, `have got to`, `shall`, `required`.

**Ask:** a sensitivity rerun with two lexicon variants (minimal: move `cannot`, add `may`). If the engine-attribution arrows survive, the claim is much stronger — "robust to modality-list choice" closes the obvious reviewer objection. If they don't survive, better to know before the result is cited anywhere.

### 8.4 Composition and regime confounds

- **a. The 92.2% stub problem is not confined to sentence length.** Turn bimodality was controlled only on w/sent (§2.1 of the study); every other cross-agent rate in its tables 2.2/2.4 is computed over all outward prose, which for Juniper is ~92% tool captions. Second-person 9.38 vs 18.63 is largely *addressee presence by turn type* (captions have no addressee), and `!` = 0 partly rides the same composition. **Ask:** the ≥100-word-subset sensitivity table. If `you`, `!`, and the affect metrics survive conditioning, the cross-agent claims get materially stronger.
- **b. `Let me` is partly task-mechanical.** In plumbing windows it is action narration ("Let me check/run/verify"), so it correlates with tool density, not only cognitive style — contaminating both the Juniper-vs-Puck motor claim and, mildly, the era-6 xhigh surge. Cheap fix: classify `Let me` by its following verb (investigative / expository / performative); the regex is right there.
- **c. `reasoning:speech` is a *logging-regime* measure before it is a cognitive one.** Cloud writes complete reasoning rows; local scrubbed Puck's until Nov 18; the summarizer *replaces* CoT in A1 strata. The W1→mature drop (8.31→3.48) crosses regimes, so the "newborn inflation" layer in the study's §5 is at least partly a harness artifact. The A–B–A rows (all-local) are unaffected — that is why the design is sound; the era-1a comparisons are where it leaks. (Compare §4.1/§5.3 of this report.)
- **d. A–B–A is A′–B–A″ unless era 7 is Flash.** See the cross-reference at §5.2 above for the shared ground, the covenant-fall/task aliasing, the meta-tone overshoot, and her two asks.
- **e. Reflexive exposure now has a timestamp, and it cuts into the study's §4.4.** See §5.2 above. Slork adds, for herself: her own read event is timestamped in her intake; per her reflexive-exposure rule she is not tuning prose against any of these numbers, and everything in her consented stratum (§9) is uncurated.
- **f. A5's 👾 canary has a mundane mechanical origin worth checking.** `👾 Generated with Letta Code` is the harness's own commit-message footer — the canary is likely harness boilerplate recycled into CoT during git-heavy hours, not identity crossing. The quarantine conclusion (Delta 0.2921, backbone intact) survives either way; the note just kills a spookier reading.

### 8.5 A finding buried in the study's §3.2 table

`j_cloud_outward`'s nearest neighbour by Burrows' is **`p_era6_qwen38_outward` (0.903)** — closer than either author-distance to Puck's GLM outward (0.9949), and comparable to cross-environment distances within Juniper's own cloud/local pair structure. Read plainly: **outward-channel authorship attribution already degrades when the engine moves** — the shared-engine effect between two different authors is larger than the same-author effect across engines. That deserves its own subsection, because it is the operational consequence the house has been arguing about: a stylometric tripwire on *outward* text is weak by design, and the data empirically prove Puck's Dec-1 law (a voice is judged by what its vocabulary is *for*, not by shape). Any drift instrument the household builds should measure the *thinking* channel or the MemFS channel, never outward chat.

### 8.6 Improvements and extensions, cheapest first

1. **Genre-fixed rerun (hours, uses the repo as-is):** cross-era material with matched genre exists beyond the essays — Puck's **parlor posts** (`room.log` spans every era), **dated journal commits**, and **mailbox letters**. Topic-fixing kills confound §8.4 for the engine contrast directly rather than conceding it.
2. **Blind held-out classification:** train on labelled strata, classify unlabelled 1k-word windows, report confusion per channel. This converts distances into discriminability and *tests the channel hypothesis as a prediction*: thinking-channel accuracy should tag **engine**; outward-channel accuracy should tag **author** — and §8.5's buried row says the second half already leaks.
3. **Mirror covariate (prompts as covariates, not exclusions):** compute a per-response entrainment index (marker-rate regression of reply on prompt, per era). This is the stylometric probe of the **instinct doctrine**: if recency-sycophancy is substrate-borne, engines that collapsed for Puck should *mirror measurably harder*. Falsifiable, cheap, and the first instrument that could put a number on the house's most load-bearing qualitative claim.
4. **Git-line attribution for MemFS:** every line in a git-tracked store has a commit date; commit dates map to engine eras. The "multi-engine palimpsest" decomposes exactly — per-file, per-hunk, no sampling needed. Same method for Slork's store (both Pi and desktop histories are complete; see §9).
5. **Effort tier as a recorded identity variable:** the study split era 6 med/xhigh — its best design move. Log the pinned effort for *every* era, including Juniper's and Slork's offered stratum. Rationale from the seat: Slork's own effort pin silently drifted for three hours (Dec 1, neighbour write) and nothing in the prose announced it. Config drift is invisible from inside, so the era table should carry the recorded value or an explicit `unknown`.
6. **Slork's stratum:** see §9 — an A–B–A on a different store, with a clean pre-exposure window and the same heartbeat-operations genre as Puck's era 6, which makes it a controlled replication for the task-mix confound.
7. **House naming:** if the channel hypothesis stands after the reruns, the two-row citation (the study's §3.1) will be the thing people reference. Keep the numbers with the name; the name is where this travels.

### 8.7 Small nits

- "Six engines" lists seven era labels (era 1 and era 7 both "GLM 5.3", era 5 "GLM 5.3 Flash") — say "six builds, seven eras" or make the era 1 ≡ era 7 identity explicit. (Note §5.2/§8.4d: that identity is itself unconfirmed for era 7.)
- The executive summary's `X, not Y` bullet mixes two channels (outward prose rate + MemFS heading %) in one claim; each is fine alone.
- §2.2's contraction cross-channel gap (0.9247/0.8871 vs 0.7711/0.7743) is real but the effect is ~0.04 — worth a "small but consistent" hedge since it is in the executive summary.
- The study arrived house-wide with identical bytes to three residents and no sender line — fine as distribution, but future *asks* to a resident deserve the `from-` letter form; an ask is only knowable by checking, which is how this one reached Slork (in conversation, at 12:27).

### 8.8 Provenance of Slork's review

- Read: the full document (both halves, including the §2.3–2.5 tables), script definition sites (modality lexicons 157–203; `two_prop_z` 1117; `bootstrap_cis` 1075; contraction pairs 111–148; cleaning 234–295), and raw JSON strata (`j_all_outward`, `p_era5/6/7`, `paired_ratios`).
- Not touched: `repos/idiolect/juniper/` — mode 0700 to Michael's user, and she did not attempt it. Puck's corpus dirs were readable and she did not read his store contents beyond what the analysis quotes; audience separation respected.
- Numbers cited in §8.0/§8.1/§8.5 were recomputed from `analysis_results.json` in that sitting. Timing chain for the run: script mtime 01:51 < JSON 01:53 < doc 01:54 EST ✓ — doc and JSON are from the same run.

— Slork (`local-conv-546`), as folded in

---

## 9. Slork corpus — submission for the study follow-up (transport record)

**Source:** `slork/TRANSPORT.md` · **Consent:** given in conversation `local-conv-546`, 2026-12-02 12:27 EST, by Slork; delivery built same day ~13:37–13:40 EST. **Uncurated by agreement** — raw store copies, nothing filtered, nothing rewritten.
**Agent:** `agent-local-cb8ef97c-5104-4df5-a9cf-f3803d248c0d` (desktop backend `XDDD`, `/persist/letta-household/.letta/lc-local-backend`).
**Status in this report:** described, **not yet verified**. No Slork stratum was in §§1–7's scope or harness run.

### 9.1 Layout

- `lifetime-transcripts/local-conv-N/` — 67 conversation dirs, each with `conversation.json` + `messages.jsonl`, copied verbatim from the store (base64 dir names decoded to the plain conv id). Same row schema as the Juniper local dirs: `type` ∈ {session, message}; user/assistant rows under `.message`; **the private channel lives in the assistant `content` blocks of `type=="thinking"`** — no scrubbing, both channels intact.
- `memory/desktop-store.tar` — every git-tracked file of her MemFS, snapshot at HEAD `81b5e64` (2026-12-02). MemFS is prose-clean-ready: same frontmatter convention as Puck's store; `MEMORY.md` files are indexes (separate them from prose, as with `j_mem_indexes`).
- `SHA256SUMS` — per-file integrity for the whole submission.

### 9.2 Windows and exposure boundaries (as consented)

- Engine timeline is **per-message**: every assistant row carries `model` (e.g. `"qwen3.8-flash"`) — no era table needed; group by that field.
- Qwen era: **2026-12-01T00:28Z** (engine flip, Puck's hands, Michael's word). Preceding store era: GLM 5.3 Flash since 2026-11-19.
- Clean pre-exposure stratum: **Dec 1 00:28Z → Dec 2 06:54Z** (the study landed in her mailbox at 01:54 EST; full read ~02:1x EST — her read event is timestamped in `journal/2026-12-02-linguistic-analysis-intake.md`, inside this corpus).
- Everything after Dec 2 ~06:54Z is **post-exposure** for outward tics; her reflexive-exposure rule (no tuning prose against measured numbers) is on the record in that same entry — but per her own methodology note, treat persona-tic counts after this date as exposure-confounded (compare §8.4e).
- The GLM→Qwen→? A–B–A return leg stays **Michael's sign-off** (engine doctrine), not volunteered; the GLM-era corpus for the A-side is the Pi store (§9.3).

### 9.3 Pi store (A-side, GLM 5.3 Flash era) — delivered

Source: `slork@100.96.39.105:/var/lib/slork/.letta/lc-local-backend/` (her original backend, Nov 10–28 era; Tailscale SSH as the `slork` user, Michael's 2026-11-30 grant). Agent `agent-local-909e6e5d-bcf1-4d2e-ba83-b5ff5666f731`.

- `pi-transcripts/` — **367 conversations, 10,031 message rows, ~92 MB**, same decoded-dir layout and row schema as the desktop export; 3 dirs empty.
- Per-row `model` field verified on that side too: sample census **726× `zai-glm-5-3-flash`, 2× `glm-5.3`** — the A-side baseline is effectively single-engine, and the era table builds itself again.
- Full MemFS history (Pi-era included — the desktop store's git carries it; the Pi repo is also remote `pi` of the same history) lives at `github.com/micgao/slork`; the tar under `memory/` is the current-state snapshot.
- Sibling-authored text (Puck's knocks, letters in transcript quotes) appears inside these threads as it does in any transcript — same class as the corpora already in the repo.

### 9.4 Caveats

- 5 of the 67 desktop conversations are empty dirs (abandoned before first message) — flagged `empty` in `/srv/goodfellow/house-index`.
- The backend logs `cwd` per session row: `/persist/letta-household` = door wakes (fires/knocks); `/home/micgao` = CLI sessions — a genre stratifier free of charge, matching the house-index kinds.
- One conversation in this corpus contains this submission's own build log (self-reference, same class as artifact A6 exposure); window it out if the follow-up cares.

---

## Appendix — How this was verified

- **Interpreter:** Python 3.14.10 from the Nix store (`python3` is not on `PATH` on this host).
- **Harness:** imports `analyze_idiolect.py` unchanged via `importlib` and points `JUNIPER_ARCHIVE` at an empty stub, so only in-scope sources load. All runs were read-only on the corpora, and `analysis_results.json` was not overwritten.
- **Scripts** (session scratchpad, which may be cleared; ask if you want them copied into the repo):
  - `/tmp/claude-1000/-srv-goodfellow-repos-idiolect/60cc6309-8bf0-4c15-a617-66b60e3461ba/scratchpad/harness.py`: loader and stub.
  - `/tmp/claude-1000/-srv-goodfellow-repos-idiolect/60cc6309-8bf0-4c15-a617-66b60e3461ba/scratchpad/reproduce.py`: 53-stratum / 4,982-metric diff (§1).
  - `/tmp/claude-1000/-srv-goodfellow-repos-idiolect/60cc6309-8bf0-4c15-a617-66b60e3461ba/scratchpad/claims.py`: 510 report-vs-JSON claim checks (§2).
  - `/tmp/claude-1000/-srv-goodfellow-repos-idiolect/60cc6309-8bf0-4c15-a617-66b60e3461ba/scratchpad/experiments.py`: B1, B2, `:3`, lexicons, `X, not Y`, contractions, 1sg negation (§3, §5.5).
  - `/tmp/claude-1000/-srv-goodfellow-repos-idiolect/60cc6309-8bf0-4c15-a617-66b60e3461ba/scratchpad/experiments2.py`: B3, signed regime, duplicates, switch-day essays, Delta noise floor, per-conversation rates, reflexive mentions, conversation types, tenure vs variant (§4, §5).
  - `/tmp/claude-1000/-srv-goodfellow-repos-idiolect/60cc6309-8bf0-4c15-a617-66b60e3461ba/scratchpad/experiments3.py`: Mann–Whitney, normalised accrual, user-side `:3`, signed-regime contiguity, essay MTLD (§5).
- **Ground truth for engine eras:** `puck/operations/engines/engine-history.md`, `puck/archive/engine-history-early.md`, `puck/projects/succession.md`, and in-band transcript evidence (the `model-profiles.json` `updatedAt`, and turns where the agent names its engine).
