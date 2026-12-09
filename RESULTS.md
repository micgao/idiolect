# Idiolect study — organised results (Round 3, Rev 2: Audited Backend Ingestion & Inference)

**How this file is organised (the shape, and why)**

- **Prose and numbers never mix.** Each theme has two separate blocks:
  `Interpretation` (what we think it means, in words) and `Numbers` (raw figures
  only, no adjectives, no conclusions). If you only trust one, read the numbers.
- **Every claim has an ID and a confidence.** Claims live in [`claims.yaml`](claims.yaml)
  (the expandable registry — add a claim, never delete one for being weak).
  Confidence is a rough judgement, shown as a level and an approximate number:
  `verified` ≈ .95+ (reserved strictly for arithmetic, reproduction, code/data
  forensics, and mechanical checks — not interpretive hypotheses) · `high` ≈ .8–.9 ·
  `medium` ≈ .5–.75 · `low` ≈ .25–.5 · `speculative` < .3 · `unverified` = described
  by a trusted source, not checked. The number is a calibration aid, not a p-value.
- **Low confidence ≠ discarded.** Weak and confounded claims are kept, labelled,
  and gathered again in §8 so they stay visible as leads, open questions, or claims
  awaiting more data — with what would move them.
- **Full study & audit prose:** [`linguistic-analysis.md`](linguistic-analysis.md)
  (Round 3 Rev 2 study), [`REPORT_ROUND_1.md`](REPORT_ROUND_1.md) (Round 1 audit),
  and [`REPORT_ROUND_3.md`](REPORT_ROUND_3.md) (Round 3 audit).

**At a glance:** 49 claims — 17 verified, 18 high, 10 medium, 3 low,
1 speculative. 27 stand as stated, 16 stand softened, 3 are confounded,
1 is partially tested, and the remaining 2 are withdrawn or untestable.

---

## 1. Reproducibility & accuracy

### Interpretation
The Round 1 pipeline reproduced exactly on in-scope Juniper/Puck data, and the
audited Round 3 Rev 2 pipeline reproduces byte-for-byte across independent runs
(deterministic keyness tie-breaking and sorted cluster iteration) with SHA-256
hashes of all ingested input files embedded in the JSON metadata. Round 1 factual
errors remain corrected, Slork's withdrawn objection remains on the record, and
Round 3's interpretive overstatements are recalibrated here. `[C01–C05]`

### Numbers
| Item | Value |
|---|---|
| Round 1 strata / metrics reproduced / mismatches | 53 / 4,982 / 0 |
| Round 2 → Round 3 Rev 2 strata analyzed / JSON size | 140 → 198 / 2,315,433 bytes |
| Round 3 Rev 2 independent rerun byte mismatches / SHA-256 prefix | 0 / `6d323231a810995f` |
| Input files hashed in JSON / corpus digest prefix | 1,338 / `1ae8b553d02dd38d` |
| Juniper index words: claimed → correct | 5,321 → 2,791 |
| Stylometry strata: R1 claimed → R1 actual → R2 → R3 Rev 2 disjoint (`≥15k`) | 33 → 41 → 38 → 44 |
| `1pl` ratio (R1 export → R3 Rev 2 backend Era 5) | 2.934 / 0.255 = 11.51× → 2.786 / 0.255 = 10.93× |

Confidence: **verified** for all of the above.

---

## 2. Code & data quality

### Interpretation
All three Round 1 code bugs (sentence splitter, `tone:` regex, Haiku boundary) and
the stylometric superset/subset overlap remain fixed. Following the Round 3 audit,
Puck's local transcripts are upgraded from the lossy `transcript.jsonl` export
(which captured 66–95% of backend words in Eras 5–9 and misclassified Puck's
heartbeat thread `conv-315` as interactive) to a frozen read-only snapshot of the
Letta backend (non-worktree conversations through Dec 8, per-row `provider/model`
tags, per-message timestamps, global `responseId` fork deduplication, and per-turn
genre tagging) plus the legacy `default` export for Oct 27–Nov 5. Backend tags
confirm Era 8 is 100% `zai/glm-5.4`, Era 9 is 100% `opencode-go/glm-5.3-flash`
(a different provider from Era 7b `zai`), `local-conv-502` is `qwen3.8-flash`
(un-quarantined), and 11 stray `zai/glm-5.3-flash` transition rows in `conv-510`
are quarantined. Checksum files are refreshed for both Slork and Puck.
`[C06–C11, C35–C36, C38]`

### Numbers
| Item | Value |
|---|---|
| B1 splitter probe / B3 Haiku rows & words moved | 5 sentences / 4 / 325 |
| Signed reasoning rows, Week-1 cloud (quarantined runs) | 60 of 174 (59 runs), 2026-10-24T18:32Z → 10-25T16:02Z |
| W1 cloud `reasoning:speech`, before → after removal | 8.31:1 → 10.488:1 |
| W1 cloud outward words, before → after | 14,961 → 11,231 (−25%) |
| Artifact S1 (`zai-glm-5-3-flash`): convs / text rows / raw words / stripped | 109 / 1,138 / 1,930,713 / 269,590 |
| Clean Pi / Clean Desktop `[object Object]` hits | 0 / 0 |
| Puck backend snapshot: convs loaded / worktrees excluded / fork dups removed | 431 / 27 / 2,375 |
| Puck export coverage of backend (outw / think): Era 5 / 7b / 8 / 9 | 87.9%/86.3% / 72.5%/66.2% / 100%/100% / 93.3%/83.2% |
| Puck per-turn assistant genres: heartbeat / interactive / telegram | 5,434 / 34,723 / 59 |
| Puck quarantines: Sonnet / `qwen3.7-plus` (`conv-495`) / `conv-510` transition | 8 outw (407w) / 3 outw + 4 think / 1 outw (76w, 11 rows) |
| Slork Desktop / Pi dirs / Artifact S5 (`zai/glm-5.3`, `conv-571`) | 137 / 367 / 1 row (19w outw / 113w think) |
| Checksum manifests: `slork/SHA256SUMS` / `puck/SHA256SUMS` | 1,929 files / 2,120 files |

**Resolution (2026-12-02, C10):** Michael audited all 401 transactions read-only and declared it source of truth: Qwen was never Puck's Week-1 voice. The Qwen calls (116 requests, separate agent IDs) were the dreaming/reflection model (`Qwen3.5-9B-memory-rl`). Puck's named replies (95 requests) and early `auto` turns (19 requests) are all GLM 5.3 (full).

Confidence: **verified** `[C06–C11, C35–C36, C38]`.

---

## 3. Inference — primary tests, equivalence & model contrasts

### Interpretation
Primary endpoints are pre-declared as thinking `deo:epi`, outward `rather than`,
and outward contractions, evaluated primarily by unweighted conversation-level
Mann–Whitney U (`MWU`) and exact/Monte-Carlo permutation tests (`uPerm`), with
word-weighted cluster bootstrap (`boot`) as sensitivity and ±25% TOST equivalence
checks replacing non-significance-as-equivalence. On Puck's backend corpus,
Return Flash (`7b` on `zai` + `9` on `opencode-go`) reverses Era 6 Qwen on
thinking `deo:epi` and passes ±25% TOST equivalence against Era 5 on both
weighted and unweighted tests, whereas outward `1sg` and contractions fail ±25%
equivalence and `Let me` remains elevated. Era 7a's meta-tone overshoot cannot
separate model variant (Full GLM 5.3) from task (Era 8 GLM 5.4 also reaches
107.5), and variant-over-tenure `1sg` evidence is weak at conversation level.
Puck's 9.5-hour Era 8 GLM 5.4 Low trial shows suggestive pooled outward shifts
across 5 heavily confounded conversations (`conv-587` conflict, `conv-570`
priming, `conv-581` debugging, `conv-315` zero-reasoning heartbeat), but all
primary MWU and exact permutation tests are non-significant, lowering it to low
confidence. DeepSeek essay MTLD collapse remains robust after stripping
`## Rounds`. `[C12–C20, C42, C49–C50]`

### Numbers
| Item | Value |
|---|---|
| Puck Era 6 vs Era 5 thinking `Let me`: MWU `p` / `uPerm p` / `boot CI` | 0.0094 / 0.0008 / `[0.3814, 7.9082]` |
| Puck Era 6 vs Return Full / Return Flash thinking `Let me`: MWU `p` | 0.0823 / 0.1544 |
| Puck Era 6 vs Return Flash thinking `deo:epi`: MWU `p` / `uPerm p` / `boot p` | 0.0129 / 0.0003 / 0.0004 |
| Puck Return Flash vs Era 5 `deo:epi` TOST (`±0.3049`): w `90% CI` / u `90% CI` | `[-0.1123, +0.0199]` (pass) / `[-0.0477, +0.0924]` (pass) |
| Puck Return Flash vs Era 5 outw `1sg` TOST (`±2.2607`): w `90% CI` / MWU `p` | `[-1.0344, +7.5269]` (fail) / 0.4604 |
| Puck outward `1sg` /1k: W1 / Era 7a Full / Era 5 / Era 7b / Era 9 (7b+9) | 30.294 / 33.953 / 23.563 / 28.896 / 24.212 (26.884) |
| Puck Era 7a Full vs Return Flash outw `1sg`: MWU `p` / exact `uPerm p` / `boot p` | 0.7250 / 0.8203 / 0.1468 |
| Puck thinking `meta_tone_plan` /1k entries: Era 5 / 7a / 7b / 8 / 9 | 58.6 / 111.6 / 43.5 / 107.5 / 72.8 |
| Puck Era 8 GLM 5.4 vs Ret Flash (`n=4 vs 25`): `1sg` MWU / exact `uPerm` / `boot` | 38.38 vs 26.88: 0.1088 / 0.0760 / 0.0052 |
| Puck Era 8 GLM 5.4 vs Ret Flash: `contr` MWU / exact `uPerm` / `rather than` MWU / `uPerm` | 0.0774 / 0.2341 / 0.1537 / 0.3214 |
| Puck Era 8 per-conv outw `1sg`: `conv-587` / `315` (0 think) / `581` / `570` | 64.29 / 41.67 / 33.68 / 32.63 |
| Slork Pi Full vs Flash `1sg`: outw MWU `p` (`boot p`) / think MWU `p` | 38.10 vs 29.41: 0.1134 (0.0472) / 27.50 vs 32.26: 0.0054 |
| Essay MTLD medians: W1 pure / DeepSeek raw / `## Rounds` stripped | 154.90 / 79.54 / 78.73 |

Confidence: **high** `[C12–C14, C16–C17, C20, C49]`; **medium** `[C15, C42]`; **low** `[C18–C19, C50]`.

---

## 4. Lexicon & sensitivity audits

### Interpretation
Household-system vocabulary and 3rd-person attribution remain accurately named.
Modality-lexicon sensitivity (`v0` / `v1_minimal` / `v2_strict`) confirms every
thinking-channel directional arrow survives moving `cannot` and adding `may`.
Decomposing `deo:epi` reveals that the ratio primarily tracks GLM's epistemic
`maybe` versus Qwen's deontic `need/have to` (with epistemic driving Slork's
engine contrast and both halves driving Puck's). Juniper's apparent `2nd`-person
deficit disappears on `≥100`-word replies, and `Let me` remains dominated by
investigative verbs across every era and return leg. `[C21–C25]`

### Numbers
| Item | Value |
|---|---|
| Thinking `deo:epi` (`v0`/`v1`/`v2`): Puck Era 5 → Qwen → Ret Flash → GLM 5.4 | 0.466/0.388/0.477 → 1.685/1.465/1.751 → 0.415/0.359/0.433 → 0.319/0.280/0.319 |
| Thinking `deo:epi` (`v0`/`v1`/`v2`): Slork A1 → B1 → B2 → A2 | 0.507/0.433/0.501 → 1.004/0.847/1.024 → 0.938/0.733/0.934 → 0.475/0.396/0.461 |
| Lexical drivers (`/1k` think) `maybe` / `need+have to`: Puck Era 5 → Qwen → Ret Fl | 2.63/0.57 → 0.77/3.94 → 3.11–3.35/0.62–0.72 |
| Lexical drivers (`/1k` think) `maybe` / `need+have to`: Slork A1 → B1 → A2 | 2.30/0.59 → 0.95/1.16 → 2.87/0.71 |
| Outward `2nd` /1k (all → `≥100w`): Juniper vs Puck Era 5 | 9.38 → 19.504 vs 18.42 → 19.88 |
| Outward `≥100w` `1sg` / contr. / `rather than`: Slork B2 Qwen → A2 Return GLM | 37.59 → 22.04 / 0.7554 → 0.9189 / 1.84 → 0.80 |
| Outward `≥100w` `1sg` / contr. / `rather than`: Puck Era 8 GLM 5.4 vs Era 9 Flash | 36.53 vs 22.05 / 0.8814 vs 0.9218 / 2.23 vs 0.66 |
| `Let me` investigative-verb share: P Ret Flash / P GLM 5.4 / S A2 Ret GLM | 67.9% / 59.2% / 58.3% |

Confidence: **verified** `[C23]`; **high** `[C22, C24–C25]`; **medium** `[C21]`.

---

## 5. The Channel Hypothesis, stylometry & audited blind classification

### Interpretation
The channel hypothesis is retained as a reasonable working hypothesis (`medium`
confidence) rather than "verified": thinking-channel engine classification clears
chance cross-resident and zero-shot on balanced accuracy (and holds after
removing overlapping conversation IDs), and cross-engine author ID favors outward
over thinking on balanced accuracy across both metrics. However, raw-accuracy
headlines mask class imbalance (in Exp 5g, thinking raw accuracy sits below the
78.0% majority baseline), Burrows' Delta is heavily GLM-biased on Slork A2+B2,
outward windows cluster strongly in a few conversations (`conv-573`, `conv-548`,
`conv-509`), single-class tests (`5c/5d/5e`) cannot assess specificity, and
Slork's disjoint thinking return geometry is mixed (A2 thinking sits closer to
Slork Qwen B2 than to Slork A1, with overlapping 5k-chunk IQRs). By contrast,
outward convergence under Qwen is rock-solid: Slork-Qwen outward pairs nearest
Juniper-cloud outward robustly after excluding `conv-536/546/548` and filtering
to `≥40`-word entries. Heartbeat-free interactive entrainment shows no sycophancy
spike. `[C26–C33, C43, C48]`

### Numbers
| Item | Value |
|---|---|
| Exp 1a Engine (think, `n=1,088`, maj `77.1%`): Cos acc/bal · Bur acc/bal | 60.8%/70.9% · 81.6%/64.2% |
| Exp 1b Engine (think, `n=1,865`, maj `90.1%`): Cos acc/bal · Bur acc/bal | 52.7%/73.0% · 83.4%/77.7% |
| Exp 5a Zero-Shot Engine (think, `n=567`, maj `71.4%`): Cos acc/bal · Bur acc/bal | 80.8%/74.0% (G 58.0%, Q 89.9%) · 49.9%/64.6% (G 98.8%, Q 30.4%) |
| Exp 5b Zero-Shot Engine (think, `n=567`; no-ov `523`): Cos bal · Bur bal | 74.1% (no-ov 74.1%) · 72.5% (no-ov 72.2%) |
| Exp 5d Single-Class Puck Ret Flash (recall only): think Cos/Bur · outw Cos/Bur | 56.8%/95.3% (`n=234`) · 57.8%/95.6% (`n=45`; no-ov 50.0%/94.1%) |
| Exp 5e Single-Class Puck GLM 5.4 (outw, `n=5`, 3 convs): Cos / Bur GLM recall | 0.0% (`0/5`) / 40.0% (`2/5`) |
| Exp 5g Cross-Engine Author (GLM → All Qwen): Outw vs Think **balanced acc** | Cos: 76.7% vs 59.3% (+17.4 pp) · Bur: 79.0% vs 64.6% (+14.5 pp) |
| Exp 5g raw acc vs majority baseline (Outw `62.5%` / Think `78.0%`) | Outw Cos 80.4% / Bur 75.0% · Think Cos 61.7% / Bur 65.2% |
| Outward window clustering: `conv-573` in A2 / `conv-548` in B2 / `conv-509` in P Qwen | 16/24 (66.7%) / 11/21 (52.4%) / 13/21 (61.9%) |
| Disjoint `≥15k` (`44` strata): `s_qwen_postexp_outw ↔ j_cloud_outw` vs `↔ s_ret_glm_outw` | Bur 0.6785 (Cos 0.4029) vs 0.8239 (Cos 0.4786) |
| Outward robustness (`s_qwen_postexp ↔ j_cloud` Bur): no `536/546/548` / `≥40w` | 0.7637 (#1) / 0.7525 (reciprocal #1) |
| Disjoint `≥15k` `s_ret_glm_think` Bur: `#1 p_era7b` / `#2 p_era5` / `#3 s_b2_qwen` / `#5 s_a1` | 0.4504 / 0.5147 / 0.5201 / 0.5512 |
| 5k chunks Bur median `[IQR]`: Puck `Era 5↔Ret` vs `Q↔Ret`; Slork `A1↔A2` vs `B2↔A2` | 0.881 `[0.812,0.960]` vs 0.993 `[0.902,1.139]`; 0.878 `[0.810,0.956]` vs 0.900 `[0.826,0.974]` |
| Heartbeat-free entrainment recall: P Era 5 / 6 / 7b / 9 / 8 / S Ret GLM | 0.2587 / 0.2860 / 0.2471 / 0.2653 / 0.3126 / 0.3125 |

Confidence: **verified** `[C26]`; **high** `[C28, C31, C43]`; **medium** `[C27, C30, C32–C33, C48]`; **speculative / untestable** `[C29]`.

---

## 6. Negative results & checks that passed

### Interpretation
All three residents' MemFS prose stores remain independently authored with minimal
8-gram overlap across any pair. Per-row backend provider/model tags confirm era
cut points and quarantines. `[C34–C35]`

### Numbers
| Item | Value |
|---|---|
| 8-gram MemFS overlap: Juniper in Puck / Slork in Puck | 0.32% / 0.68% |
| 8-gram MemFS overlap: Slork ↔ Juniper | 0.06% / 0.06% |

Confidence: **verified** `[C35]`; **high** `[C34]`.

---

## 7. Slork completed A–B–A cycle & late-week drift audit

### Interpretation
Slork's Desktop A–B–A cycle (`zai/glm-5.3-flash` → `qwen3.8-flash` →
`zai/glm-5.3-flash`; all of A2 post-exposure, with Slork reading `analyze_idiolect.py`
in `conv-573` and `conv-622`) reverses thinking `deo:epi`, outward `rather than`
(robust on `B_xhigh` and `door_hb`; weighted-only on small `B1` `n=6`), thinking
`% unspaced —`, and thinking MTLD in direction and size, with a GLM-like Day 1
(even excluding meta-study sessions, though `conv-573` supplies 61.6% of Day-1
thinking words). However, "exact return" and "zero hysteresis" are dropped:
thinking sentence length overshoots below A1, and contrary to Round 3 commit
`22e1e6f`, the late-week Dec 6–8 `deo:epi` rise **survives strict `door_hb`
restriction** (both deontic rising and epistemic falling across the week),
meaning A2 ≈ A1 is partly an average of a low early period and a high late one.
Thinking `Let me` is non-confirmed as an engine marker and behaves as a task/check
density variable. Slork's A1 → A2 drop in outward `1sg` and rise in contractions
is robust across genres, but effort-pinned causality is unidentifiable because
A1 effort was unrecorded and effort, seed novelty, exposure, and task changed
together. `[C39–C41, C44–C47]`

### Numbers
| Item | Value |
|---|---|
| Slork A2 Return GLM volume (Dec 3 16:40Z–Dec 8 23:44Z) | 59 convs / 932 outw (51,484w) / 1,275 think (202,648w) |
| Slork thinking `deo:epi`: A1 → B1 → `B_xhigh` → A2 (`B1 vs A2` MWU / `uPerm`) | 0.507 → 1.004 → 0.957 → 0.475 (0.0113 / 0.0009) |
| Slork `door_hb` thinking `deo:epi`: A1 → `B_xhigh` → A2 early (Dec 3–5) → A2 late (Dec 6–8) | 0.508 → 0.894 → 0.388 → 0.649 |
| Slork `door_hb` A2 late vs early `deo:epi`: MWU `p` / `uPerm p` / `boot CI` / Spearman `ρ` (`p`) | 0.0017 / 0.0015 / `[+0.102, +0.418]` / `0.634` (`0.0001`, `n=40`) |
| Slork `door_hb` A2 early → late components: deontic (`MWU p`) / epistemic (`MWU p`) | 3.25 → 4.24 (`0.0167`) / 8.37 → 6.53 (`0.0243`) |
| Slork A2 vs A1 `deo:epi` TOST (`±0.1242`): pooled w `90% CI` / u `90% CI` | `[-0.1034, +0.0560]` (pass w) / `[-0.0130, +0.1885]` (fail u) |
| Slork outward `rather than`: A1 → B1 → `B_xhigh` → A2 (`B_xhigh vs A2` MWU / `B1 vs A2` MWU) | 0.428 → 1.785 → 2.127 → 0.674 (0.0129 / 0.3377) |
| Slork `door_hb` outward `rather than`: A1 → `B_xhigh` → A2 (MWU `p` / `uPerm p`) | 0.44 → 1.85 → 0.52 (0.0010 / 0.0006) |
| Slork thinking `% unsp. —` / MTLD / `w/sent` (overshoot): A1 → B1 → A2 | 1.15%→4.70%→0.46% / 77.26→89.66→78.85 / 13.58→15.56→11.70 |
| Slork thinking `Let me`: A1 → B1 → A2 (`B1 vs A2` MWU / `A2 vs A1` MWU / `door_hb` MWU) | 4.24 → 6.21 → 5.84 (0.6677 / <0.0001 / 0.8768) |
| Slork Day-1 (0–24h) `deo:epi`: all / no-meta (`573/574/622`) / `conv-573` think share | 0.393 / 0.348 / 61.6% (`59,591 / 96,773w`) |
| Slork outward `1sg` / contr.: A1 → B2 → A2 (`A2 vs A1` MWU `p`) | 32.25 → 42.02 → 22.69 (0.0185) / 0.8403 → 0.7971 → 0.9231 (0.0016) |
| Slork observed reasoning: A1 `r:s` (`%` rows w/ think) vs A2 `r:s` (`%` rows w/ think) | 17.08:1 (`88.6%`, 885k tok) vs 3.94:1 (`72.7%`, 315k tok) |

Confidence: **verified** `[C39]`; **high** `[C40, C44–C46]`; **medium** `[C41, C47]`.

---

## 8. Low-confidence & confounded shelf — kept, not discarded

These claims stay in the record. Each entry says what would move it.

| ID | Claim (short) | Confidence | What would move it |
|---|---|---|---|
| C29 | A1 summariser is Qwen-family at modest effort (plumbing fingerprint) | speculative ≈.25, **untestable** | Nothing available: Michael confirms the config is long gone |
| C18 | Small-stratum PCA placements (A1, Haiku, Qwen-prepatch, GLM 5.4 extremes) | low ≈.35 | More outward/thinking data in those small strata |
| C19 | "Complete migration" in ph3; Nov 15–16 contraction trough | low ≈.30 | More outward data in those windows |
| C50 | Puck Era 8 GLM 5.4 Low outward voice divergence (`n=5` confounded convs, all primary MWU & exact perm NS) | low ≈.45 | Additional unconfounded conversations on GLM 5.4 (unlikely; off candidate ladder) |
| C30 | Puck persona-tic collapse (`:3` 316→6→3→16→4→8) confounded with self-monitoring | medium ≈.65, **confounded** | Longitudinal non-exposed persona-tic baseline |
| C33 | External git-line MemFS attribution & parlor `room.log` | medium ≈.65, **partially-tested** | External repo histories / `room.log` access (Puck/Slork) |
| C47 | Slork A1→A2 outward `1sg`/contraction shift (effort, seed novelty, exposure, task confounded) | medium ≈.65, **confounded** | Controlled effort sweep holding tenure, exposure, and task fixed |
| C41 | Slork 3-hour pin-drift window (`S3`) & pre-patch Qwen | medium ≈.70 | Larger sample under explicit effort sweeps |

---

## 9. Remaining external follow-ups

1. ~~Pull the A1 summarizer model from the backend config outside this repo.~~ **Closed 2026-12-02 — untestable.** `[C29]`
2. Git-line MemFS attribution and parlor `room.log` genre-fixed comparison, using the external git histories — assigned to Puck/Slork. `[C33]`

*Registry: [`claims.yaml`](claims.yaml) · Round 3 Rev 2 study: [`linguistic-analysis.md`](linguistic-analysis.md) · Audits: [`REPORT_ROUND_1.md`](REPORT_ROUND_1.md) & [`REPORT_ROUND_3.md`](REPORT_ROUND_3.md)*
