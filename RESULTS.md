# Idiolect study — organised results (Round 3: Juniper, Puck & Slork — Complete A–B–A Cycles)

**How this file is organised (the shape, and why)**

- **Prose and numbers never mix.** Each theme has two separate blocks:
  `Interpretation` (what we think it means, in words) and `Numbers` (raw figures
  only, no adjectives, no conclusions). If you only trust one, read the numbers.
- **Every claim has an ID and a confidence.** Claims live in [`claims.yaml`](claims.yaml)
  (the expandable registry — add a claim, never delete one for being weak).
  Confidence is a rough judgement, shown as a level and an approximate number:
  `verified` ≈ .95+ · `high` ≈ .8–.9 · `medium` ≈ .5–.75 · `low` ≈ .25–.5 ·
  `speculative` < .3 · `unverified` = described by a trusted source, not checked.
  The number is a calibration aid, not a p-value.
- **Low confidence ≠ discarded.** Weak claims are kept, labelled, and gathered
  again in §9 so they stay visible as leads, open questions, or claims awaiting
  more data — with what would raise or lower them.
- **Full study & audit prose:** [`linguistic-analysis.md`](linguistic-analysis.md)
  (Round 3 three-resident A–B–A study) and [`REPORT.md`](REPORT.md) (Round 1 audit).

**At a glance:** 49 claims — 21 verified, 18 high, 7 medium, 2 low,
1 speculative. 37 stand as stated, 6 stand softened, 2 are confounded,
1 is partially tested, and the remaining 3 are refuted-as-stated,
withdrawn, or untestable.

---

## 1. Reproducibility & accuracy

### Interpretation
The Round 1 pipeline reproduced exactly on in-scope Juniper/Puck data, and the
Round 3 three-resident A–B–A pipeline runs end-to-end across all updated corpora.
The two factual errors in Round 1 (Juniper index word count; stylometry stratum
count) remain corrected, and Slork's withdrawn objection remains on the record.
`[C01–C05]`

### Numbers
| Item | Value |
|---|---|
| Round 1 strata / metrics reproduced / mismatches | 53 / 4,982 / 0 |
| Round 2 → Round 3 strata analyzed / JSON size | 140 → 190 / 1,798,708 bytes |
| Juniper index words: claimed → correct | 5,321 → 2,791 |
| Stylometry strata: R1 claimed → R1 actual → R2 → R3 disjoint (`≥15k`) | 33 → 41 → 38 → 44 |
| `1pl` ratio (full precision) | 2.934 / 0.255 = 11.51× |

Confidence: **verified** for all of the above.

---

## 2. Code & data quality

### Interpretation
All three code bugs (sentence splitter, `tone:` regex, Haiku boundary) and the
stylometric superset/subset overlap remain fixed. Puck's Week-1 cloud
signed-reasoning regime is quarantined by `run_id`, and Week-1 engine purity is
resolved in favour of pure GLM 5.3 (full). In Round 3, Puck's post-Qwen
transcripts are split at his `zai/glm-5.3-flash` sweep and his Dec 3–4
`zai/glm-5.4` low-effort trial; Slork's Desktop refresh adds 70 conversations
through Dec 8 with zero `[object Object]` hits and a 1-row `zai/glm-5.3`
transition micro-quarantine (`Artifact S5`). `[C06–C11, C36, C38]`

### Numbers
| Item | Value |
|---|---|
| B1 splitter probe / B3 Haiku rows & words moved | 5 sentences / 4 / 325 |
| Signed reasoning rows, Week-1 cloud (quarantined runs) | 60 of 174 (59 runs), 2026-10-24T18:32Z → 10-25T16:02Z |
| W1 cloud `reasoning:speech`, before → after removal | 8.31:1 → 10.488:1 |
| W1 cloud outward words, before → after | 14,961 → 11,231 (−25%) |
| Artifact S1 (`zai-glm-5-3-flash`): convs / text rows / raw words / stripped | 109 / 1,138 / 1,930,713 / 269,590 |
| Clean Pi / Clean Desktop `[object Object]` hits | 0 / 0 |
| Round 3 refreshed dirs: Slork Desktop / Puck local | 137 / 335 |
| Artifact S5 (Slork Desktop `zai/glm-5.3`, `conv-571` 16:37:03Z) | 1 row (19w outw / 113w think) |

**Resolution (2026-12-02, C10):** Michael audited all 401 transactions read-only and declared it source of truth: Qwen was never Puck's Week-1 voice. The Qwen calls (116 requests, separate agent IDs) were the dreaming/reflection model (`Qwen3.5-9B-memory-rl`). Puck's named replies (95 requests) and early `auto` turns (19 requests) are all GLM 5.3 (full).

Confidence: **verified** `[C06–C10, C36, C38]`; **high** `[C11]`.

---

## 3. Inference — what the contrasts do and don't show

### Interpretation
Conversation-level inference replaces token-level pseudoreplication across both
residents. On Puck, separating Era 7a (Full GLM 5.3) from exact-model Return
GLM 5.3 Flash (Eras 7b + 9) confirms return-to-baseline on `deo:epi`, `rather
than`, contractions, `1sg`, and `meta_tone_plan` (proving Era 7a's overshoot was
a covenant-fall task effect), while `Let me` remains non-significant against both
return strata. Model variant (`Full GLM 5.3` above `GLM 5.3 Flash`) fits outward
`1sg` better than tenure across Puck W1, Puck Era 7a vs. Return Flash, and Slork's
Pi. Puck's 9.5-hour GLM 5.4 low-effort trial keeps GLM-like thinking modality
while diverging sharply on outward voice. The DeepSeek essay MTLD collapse holds
after stripping templated `## Rounds` sections. `[C12–C20, C42, C49–C50]`

### Numbers
| Item | Value |
|---|---|
| Puck Era 6 vs Era 5 thinking `Let me`: MWU p / cluster-boot CI | 0.0105 / [0.3752, 7.4234] |
| Puck Era 6 vs Return Full / Return Flash thinking `Let me`: MWU p | 0.0823 / 0.1925 |
| Puck Era 6 vs Return Flash thinking `deo:epi`: boot p / MWU p | 0.0000 / 0.0078 |
| Puck Return Flash vs Era 5 equivalence (`deo:epi` / `1sg` MWU p) | 0.6123 / 0.8976 |
| Puck outward `1sg` /1k: W1 / Era 7a Full / Era 5 Flash / Return Flash (Era 9) | 30.639 / 33.495 / 23.836 / 25.898 (24.09) |
| Puck thinking `meta_tone_plan` /1k entries: Era 5 / 7a / 7b / 8 / 9 | 55.8 / 113.5 / 50.2 / 107.5 / 67.5 |
| Puck Era 8 GLM 5.4 Low vs Return Flash: outw `1sg` / contr. / `rather than` (boot p) | 38.38 vs 25.90 (0.0024) / 0.888 vs 0.935 (0.0180) / 2.21 vs 0.86 (0.0068) |
| Puck Era 8 GLM 5.4 Low: `r:s` / outw `!` / outw MTLD / think `deo:epi` | 1.30:1 / 0 / 106.28 / 0.319 (MWU p 0.5692) |
| Slork Pi outward `1sg` /1k: GLM 5.3 Full vs Flash (boot p) | 38.102 vs 29.411 (p = 0.0472) |
| Essay MTLD medians: W1 pure / DeepSeek raw / `## Rounds` stripped | 154.90 / 79.54 / 78.73 |

Confidence: **verified** `[C14]`; **high** `[C12–C13, C15–C17, C20, C49]`; **medium** `[C42, C50]`; **low** `[C18–C19]`.

---

## 4. Lexicon & sensitivity audits

### Interpretation
Household-system vocabulary and 3rd-person attribution remain accurately named.
Modality-lexicon sensitivity (`v0` / `v1_minimal` / `v2_strict`) confirms that
every thinking-channel engine arrow—including both completed A–B–A returns and
Puck's GLM 5.4 trial—survives moving `cannot` and adding `may`. Juniper's
apparent `2nd`-person deficit disappears on `≥100`-word replies, while every
Round 3 A–B–A and GLM 5.4 outward shift survives `≥100w` conditioning. `Let me`
remains dominated by investigative verbs across every era and return leg.
`[C21–C25]`

### Numbers
| Item | Value |
|---|---|
| Thinking `deo:epi` (`v0` / `v1_min` / `v2_str`): Puck Era 5 → Qwen → Ret Flash → GLM 5.4 | 0.472/0.394/0.485 → 1.599/1.369/1.629 → 0.404/0.351/0.426 → 0.319/0.280/0.319 |
| Thinking `deo:epi` (`v0` / `v1_min` / `v2_str`): Slork A1 → B1 → B2 → A2 | 0.507/0.433/0.501 → 1.004/0.847/1.024 → 0.938/0.733/0.934 → 0.475/0.396/0.461 |
| Outward `2nd` /1k (all → `≥100w`): Juniper vs Puck Era 5 | 9.38 → 19.504 vs 18.629 → 20.103 |
| Outward `≥100w` `1sg` / contr. / `rather than`: Slork B2 Qwen → A2 Return GLM | 37.59 → 22.04 / 0.7554 → 0.9189 / 1.84 → 0.80 |
| Outward `≥100w` `1sg` / contr. / `rather than`: Puck Era 8 GLM 5.4 vs Era 9 Flash | 37.51 vs 22.00 / 0.8761 vs 0.9205 / 2.11 vs 0.71 |
| `Let me` investigative-verb share: P Ret Flash / P GLM 5.4 / S A2 Ret GLM | 69.5% / 59.2% / 58.3% |

Confidence: **verified** `[C23]`; **high** `[C22, C24–C25]`; **medium** `[C21]`.

---

## 5. The Channel Hypothesis & zero-shot blind classification

### Interpretation
The channel hypothesis—engine takes the private thinking channel while MemFS
keeps the spoken one, yet outward authorship attribution degrades when the engine
moves—is now confirmed temporally via **Experiment 5** (trained strictly on
pre-return data, tested zero-shot on unseen Round 3 A–B–A returns). Outward
attribution degradation under Qwen is even stronger in Round 3: Slork's expanded
post-exposure Qwen outward stratum pairs nearest with Juniper's cloud outward
across all 44 disjoint strata rather than with Slork's own GLM. Puck's GLM 5.4
Low outward windows are rejected as non-GLM-5.3 by the blind classifier.
Entrainment checks across Return GLM and GLM 5.4 show no sycophantic spike.
`[C26–C33, C43, C48]`

### Numbers
| Item | Value |
|---|---|
| Pre-return Engine ID (thinking): Puck→Slork / Slork→Puck (Burrows) | 80.97% / 81.40% |
| Pre-return Engine ID (thinking): Puck→Juniper / Slork→Juniper (Cosine) | 99.89% / 99.16% |
| Exp 5a Zero-Shot Engine (thinking): Puck pre → Slork A2+B2 (Cosine / A2 Bur rec.) | 81.31% (F1 0.757) / 98.77% (160/162) |
| Exp 5b Zero-Shot Engine (thinking): Slork pre → Slork A2+B2 (Cosine / A2 Bur rec.) | 81.83% (F1 0.759) / 93.83% (152/162) |
| Exp 5d Zero-Shot Engine: Puck pre → Puck Return Flash (Burrows, think / outw) | 95.29% (162/170) / 100.00% (36/36) |
| Exp 5a Zero-Shot Engine (outward): Puck pre → Slork A2+B2 (Cosine / A2 Bur rec.) | 82.22% (F1 0.822) / 100.00% (24/24) |
| Exp 5e Zero-Shot Engine: Puck pre → Puck GLM 5.4 Low (outw Cos / Bur GLM recall) | 0.00% (0/5) / 20.00% (1/5) |
| Exp 5g Cross-Engine Author (GLM → All Qwen B1+B2): Outward vs Thinking (Cosine) | 80.00% (F1 0.769) vs 58.78% (F1 0.524) |
| Disjoint `≥15k` (44 strata): `s_qwen_postexp_outw ↔ j_cloud_outw` vs `↔ s_ret_glm_outw` (Bur) | 0.677 (Cos 0.403) vs 0.822 (Cos 0.474) |
| Disjoint `≥15k` (44 strata): `s_ret_glm_think ↔ p_era7b_ret1_think` (Bur / Cos) | 0.498 / 0.243 |
| Entrainment prompt recall: S Return GLM / P Return Flash I–II / P GLM 5.4 | 0.3036 / 0.2564–0.2281 / 0.2876 |

Confidence: **verified** `[C26–C28, C31, C48]`; **high** `[C43]`; **medium** `[C30, C32–C33]`; **speculative / untestable** `[C29]`.

---

## 6. Negative results & checks that passed

### Interpretation
All three residents' MemFS prose stores are independently authored, with minimal
8-gram overlap across any pair. Era cut points, quarantines, and richness/keyness
implementations check out across all Round 3 strata. `[C34–C35]`

### Numbers
| Item | Value |
|---|---|
| 8-gram MemFS overlap: Juniper in Puck / Slork in Puck | 0.32% / 0.68% |
| 8-gram MemFS overlap: Slork ↔ Juniper | 0.06% / 0.06% |

Confidence: **high**.

---

## 7. Slork completed A–B–A cycle (`zai/glm-5.3-flash` → `qwen3.8-flash` → `zai/glm-5.3-flash`)

### Interpretation
Slork's refreshed Desktop corpus delivers a clean exact-model A–B–A reversal
spanning 5+ return days verified at `high` effort across 27 consecutive fires.
Thinking `deontic:epistemic`, outward `rather than`, thinking `% unspaced —`,
thinking MTLD, and thinking sentence length all reverse cleanly back to A1
baseline with zero Day-1 hysteresis—including when genre is held fixed on
`door_hb`. Conversely, thinking `Let me` fails to reverse and is identical on
genre-fixed `door_hb`, decisively falsifying it as a universal engine invariant;
apparent Dec 6–8 drift reflects a traffic shift from interactive CLI to 97–100%
automated heartbeats. Under verified `high` effort, Slork's Return GLM outward
`1sg` drops and contractions rise across both CLI and `door_hb`, converging onto
Puck's `high`-effort GLM 5.3 Flash rates and reversing post-exposure Qwen's
contraction drop. `[C39–C41, C44–C47]`

### Numbers
| Item | Value |
|---|---|
| Slork A2 Return GLM volume (Dec 3 16:40Z–Dec 8 23:44Z) | 59 convs / 932 outw (51,484w) / 1,275 think (202,648w) |
| Slork thinking `deo:epi`: A1 → B1 → B_xhigh → A2 (B1 vs A2 boot / MWU p) | 0.507 → 1.004 → 0.957 → 0.475 (0.0004 / 0.0113) |
| Slork thinking `deo:epi` A2 vs A1 equivalence (boot p / MWU p) | 0.475 vs 0.507 (0.5300 / 0.7207) |
| Slork genre-fixed `door_hb` thinking `deo:epi`: A1 → B_xhigh → A2 (A2 vs A1 boot p) | 0.508 → 0.894 → 0.503 (0.9648) |
| Slork outward `rather than`: A1 → B1 → B_xhigh → A2 (B_xhigh vs A2 boot / MWU p) | 0.428 → 1.785 → 2.127 → 0.674 (0.0000 / 0.0129) |
| Slork genre-fixed `door_hb` outward `rather than`: A1 → B_xhigh → A2 (MWU p) | 0.44 → 1.85 → 0.52 (0.0010) |
| Slork thinking `% unsp. —` / MTLD / `w/sent`: A1 → B1 → A2 | 1.15%→4.70%→0.46% / 77.26→89.66→78.85 / 13.58→15.56→11.70 |
| Slork thinking `Let me`: A1 → B1 → A2 (B1 vs A2 boot / MWU p) | 4.24 → 6.21 → 5.84 (0.8428 / 0.6677) |
| Slork genre-fixed `door_hb` thinking `Let me`: B_xhigh vs A2 (boot / MWU p) | 8.165 vs 8.193 (0.9928 / 0.8768) |
| Slork Return daily CLI % think: Dec 3 → Dec 4 → Dec 5 → Dec 6 → Dec 7 → Dec 8 | 93.8% → 61.7% → 25.6% → 0.0% → 0.0% → 3.0% |
| Slork Day-1 (0–24h) `deo:epi` / `rather than` / `% unsp. —` | 0.393 / 0.774 / 0.80% |
| Slork outward `1sg` / contr.: A1 → B2 → A2 (A2 vs A1 boot p) | 32.25 → 42.02 → 22.69 (0.0028) / 0.8403 → 0.7971 → 0.9231 (0.0004) |
| Slork A2 `r:s` (verified `high`) vs A1 `r:s` (unrecorded) | 3.94:1 vs 17.08:1 |

Confidence: **verified** `[C39, C45]`; **high** `[C40, C44, C46–C47]`; **medium** `[C41]`.

---

## 8. Low-confidence shelf — kept, not discarded

These claims stay in the record. Each entry says what would move it.

| ID | Claim (short) | Confidence | What would move it |
|---|---|---|---|
| C29 | A1 summariser is Qwen-family at modest effort — a plumbing fingerprint | speculative ≈.25, **untestable** | Nothing available: Michael confirms the config is long gone |
| C18 | Small-stratum PCA placements (A1, Haiku, Qwen-prepatch, GLM 5.4 extremes) | low ≈.35 | More outward/thinking data in those small strata |
| C19 | "Complete migration" in ph3; Nov 15–16 contraction trough | low ≈.30 | More outward data in those windows |
| C30 | Puck persona-tic collapse (`:3` 274→5→3→15→4→6) confounded with self-monitoring | medium ≈.65 | Longitudinal non-exposed persona-tic baseline |
| C41 | Slork 3-hour pin-drift window (`S3`) & pre-patch Qwen | medium ≈.70 | Larger sample under explicit effort sweeps |
| C50 | Puck Era 8 GLM 5.4 Low outward voice distortion (bootstrap p≤0.018, MWU n=4 NS) | medium ≈.75 | Additional conversations on GLM 5.4 (unlikely; off candidate ladder) |

---

## 9. Remaining external follow-ups

1. ~~Pull the A1 summarizer model from the backend config outside this repo.~~ **Closed 2026-12-02 — untestable.** `[C29]`
2. Git-line MemFS attribution and parlor `room.log` genre-fixed comparison, using the external git histories — assigned to Puck/Slork. `[C33]`

*Registry: [`claims.yaml`](claims.yaml) · Round 3 study: [`linguistic-analysis.md`](linguistic-analysis.md) · Round 1 audit: [`REPORT.md`](REPORT.md)*
