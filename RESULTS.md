# Idiolect study — organised results (Round 2: Juniper, Puck & Slork)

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
  again in §8 so they stay visible as leads, open questions, or claims awaiting
  a rerun — with what would raise or lower them.
- **Full study & audit prose:** [`linguistic-analysis.md`](linguistic-analysis.md)
  (Round 2 three-resident study) and [`REPORT.md`](REPORT.md) (Round 1 audit).

**At a glance:** 44 claims — 13 verified, 21 high, 7 medium, 2 low,
1 speculative. 31 stand as stated, 5 stand softened, 3 are confounded,
2 are partially tested, and the remaining 3 are refuted-as-stated,
withdrawn, or untestable.

---

## 1. Reproducibility & accuracy

### Interpretation
The Round 1 pipeline reproduced exactly on in-scope Juniper/Puck data, and the
Round 2 three-resident pipeline now runs end-to-end across all strata. The two
factual errors in Round 1 (Juniper index word count; stylometry stratum count)
are corrected in the Round 2 study, and Slork's withdrawn objection remains on
the record. `[C01–C05]`

### Numbers
| Item | Value |
|---|---|
| Round 1 strata / metrics reproduced / mismatches | 53 / 4,982 / 0 |
| Round 2 strata analyzed / JSON size | 140 / 1,319,373 bytes |
| Juniper index words: claimed → correct | 5,321 → 2,791 |
| Stylometry strata: R1 claimed → R1 actual → R2 disjoint (`≥15k`) | 33 → 41 → 38 |
| `1pl` ratio (full precision) | 2.934 / 0.255 = 11.51× |

Confidence: **verified** for all of the above.

---

## 2. Code & data quality

### Interpretation
All three small code bugs (sentence splitter, `tone:` regex, Haiku boundary) and
the stylometric superset/subset overlap are fixed in Round 2. Puck's Week-1 cloud
signed-reasoning regime is now quarantined by `run_id`, and Week-1 essays are
split into pure GLM versus early mixed eras. On Slork's Pi, a streaming-corruption
era (`zai-glm-5-3-flash` `[object Object]` chains, zero thinking blocks) is
quarantined from all clean baselines. `[C06–C11, C38]`

### Numbers
| Item | Value |
|---|---|
| B1 splitter probe / B3 Haiku rows & words moved | 5 sentences / 4 / 325 |
| Signed reasoning rows, Week-1 cloud (quarantined runs) | 60 of 174 (59 runs), 2026-10-24T18:32Z → 10-25T16:02Z |
| W1 cloud `reasoning:speech`, before → after removal | 8.31:1 → 10.488:1 |
| W1 cloud outward words, before → after | 14,961 → 11,231 (−25%) |
| W1 essays: early mixed (`Oct 24–27`) / pure GLM (`Oct 28–30`) | 18 / 27 (total 45) |
| Artifact S1 (`zai-glm-5-3-flash`): convs / text rows / raw words / stripped | 109 / 1,138 / 1,930,713 / 269,590 |
| Artifact S1 thinking blocks / clean Pi `[object Object]` prefix hits | 0 / 0 |

**Resolution (2026-12-02, C10):** Michael audited all 401 transactions read-only and declared it source of truth: Qwen was never Puck's Week-1 voice. The Qwen calls (116 requests, separate agent IDs, in minutes-long bursts — one matching the on-disk reflection log to the minute) were the dreaming/reflection model, `Qwen3.5-9B-memory-rl`, editing memory files. Puck's named replies are all GLM 5.3 (95 requests); the remainder is early `auto` (19 requests, Oct 24–26 04:02Z) — also GLM 5.3, per Michael's clarification: Flash turns are explicitly labelled as such, and Week 1 has none for Puck. The Week-1 baseline is engine-pure GLM 5.3 (full). The old "50/50" / "~83%" impressions came from counting background calls alongside his turns. No Kimi K3 appears in any transaction.

Confidence: **verified** for code fixes and quarantines `[C06–C09, C38]`;
**high** for Week-1 engine purity, resolved 2026-12-02 `[C10]` — see §2 note below.

---

## 3. Inference — what the contrasts do and don't show

### Interpretation
Testing at the conversation level replaces token-level pseudoreplication: Puck's
Era 6 Qwen vs. Era 5 GLM thinking `Let me` and `deo:epi` hold, while Era 6 vs.
Return GLM `Let me` does not reach significance. Puck's A–B–A′ reversal remains
confounded by model variant, effort patch, and priming. Model variant (`Full GLM 5.3`
above `GLM 5.3 Flash`) fits outward `1sg` better than tenure on both Puck and
Slork's Pi. The DeepSeek essay MTLD collapse is robust even after stripping
templated `## Rounds` sections. `[C12–C20, C42]`

### Numbers
| Item | Value |
|---|---|
| Puck Era 6 vs Era 5 thinking `Let me`: MWU p / cluster-boot CI | 0.0105 / [0.3752, 7.4234] |
| Puck Era 6 vs Return GLM thinking `Let me`: MWU p / cluster-boot CI | 0.0823 / [−1.0189, 6.35] |
| Puck outward `1sg` /1k: W1 / Return GLM 5.3 / Mature Flash | 30.639 / 31.477 / 23.836 |
| Slork Pi outward `1sg` /1k: GLM 5.3 Full vs Flash (boot p) | 38.102 vs 29.411 (p = 0.0472) |
| Essay MTLD medians: W1 pure / DeepSeek raw / `## Rounds` stripped | 154.90 / 79.54 / 78.73 |
| 5k-chunk within-stratum noise (Burrows median): J outw / P GLM think / S GLM think | 0.7866 / 0.8780 / 0.8828 |

Confidence: **high** `[C12–C17, C20]`; **medium** `[C42]`; **low** `[C18–C19]`.

---

## 4. Lexicon & sensitivity audits

### Interpretation
"Domestic-architectural metaphor" and "3rd-person metonymic authority" are
renamed to household-system vocabulary and 3rd-person attribution. Sensitivity
reruns show that outward modality ratios shift when `cannot` is moved and `may`
is added, but every thinking-channel engine arrow survives across all three
residents. Juniper's apparent `2nd`-person deficit disappears on `≥100`-word
replies, proving it was a `92.2%`-stub composition artifact; `Let me` is
dominated by investigative verbs and varies `3.3×` by task on the same engine.
`[C21–C25]`

### Numbers
| Item | Value |
|---|---|
| Thinking `deo:epi` (`v0` / `v1_minimal`): Puck GLM → Qwen → Return | 0.472/0.394 → 1.599/1.369 → 0.409/0.370 |
| Thinking `deo:epi` (`v0` / `v1_minimal`): Slork GLM → Qwen pre-exp; Juniper | 0.433/0.373 → 1.004/0.847; 1.748/1.330 |
| Outward `2nd` /1k (all → `≥100w`): Juniper vs Puck GLM | 9.38 → 19.504 vs 18.629 → 20.103 |
| `Let me` investigative-verb share: J / P GLM / P Qwen / S GLM / S Qwen | 43.7% / 63.4% / 60.0% / 53.5% / 54.6% |
| Slork same-day Qwen `Let me` /1k: `conv-548` (`qmd`) vs `conv-546` (review) | 12.384 vs 3.727 |

Confidence: **high** `[C22–C25]`; **medium** `[C21]`.

---

## 5. The Channel Hypothesis & blind classification

### Interpretation
The channel hypothesis—engine takes the private thinking channel while MemFS
keeps the spoken one—is confirmed predictively across three residents. Blind
held-out classification on 1,000-word conversation-grouped windows transfers
engine identity across residents on thinking text, while outward text preserves
author identity better across an engine swap yet still degrades ~29% because
shared-engine outward distances between different residents can beat same-author
cross-engine distances. Prompt-to-reply entrainment shows no sycophantic spike
on Qwen. `[C26–C33, C43]`

### Numbers
| Item | Value |
|---|---|
| Cross-resident Engine ID (thinking): Puck→Slork / Slork→Puck (Burrows) | 80.97% / 81.40% |
| Cross-resident Engine ID (thinking): Puck→Juniper / Slork→Juniper (Cosine) | 99.89% / 99.16% |
| Cross-resident Engine ID (outward): Slork→Puck (Cosine / Burrows) | 19.14% / 52.15% |
| Cross-engine Author ID (GLM→Qwen): Outward vs Thinking (Cosine) | 70.59% (F1 0.706) vs 53.52% (F1 0.532) |
| Fixed-engine Author CV: GLM 2-author (outw/think) / Qwen 3-author (think/outw) | 83.56% / 77.09% ; 80.30% / 75.41% |
| 5k-chunk Burrows: `j_outw↔s_qwen_outw` vs `p_glm_outw↔s_glm_outw` | 0.9269 vs 0.9611 |
| Entrainment prompt recall: Puck GLM / Puck Qwen / Slork Qwen | 0.2502 / 0.2549 / 0.2432 |

Confidence: **high** `[C26–C28, C31, C43]`; **medium** `[C30, C32–C33]`;
**speculative / untested** `[C29]`.

---

## 6. Negative results & checks that passed

### Interpretation
All three residents' MemFS prose stores are independently authored, with minimal
8-gram overlap across any pair. Era cut points, quarantines, and richness/keyness
implementations check out. `[C34–C35]`

### Numbers
| Item | Value |
|---|---|
| 8-gram MemFS overlap: Juniper in Puck / Slork in Puck | 0.32% / 0.68% |
| 8-gram MemFS overlap: Slork ↔ Juniper | 0.06% / 0.06% |

Confidence: **high**.

---

## 7. Slork replication — A→B switch & concurrent Pi twin

### Interpretation
Slork's corpus delivers a clean pre-exposure A→B replication on Desktop alongside
a calendar-matched concurrent Pi GLM twin. At the conversation level, thinking
`deontic:epistemic` and outward `rather than` replicate Puck's GLM→Qwen shift
cleanly, whereas Puck's contraction drop, outward `!` suppression, and pre-patch
unspaced em-dash cliff do not replicate on Slork. Post-exposure Qwen shifts are
confounded by `qmd`-plumbing session `conv-548`. `[C36–C41, C44]`

### Numbers
| Item | Value |
|---|---|
| Slork thinking `deo:epi`: Desk GLM → Desk Qwen pre-exp (boot p / MWU p) | 0.507 → 1.004 (0.0000 / 0.0035) |
| Slork thinking `deo:epi`: Pi Concurrent GLM → Desk Qwen pre-exp (boot p / MWU p) | 0.509 → 1.004 (0.0036 / 0.0150) |
| Slork outward `rather than`: Desk GLM → Desk Qwen pre-exp (boot p) | 0.428 → 1.785 (0.0028) |
| Slork outward `rather than`: Pi Concurrent GLM → Desk Qwen pre-exp (MWU p) | 0.792 → 1.785 (0.0071) |
| Slork outward contr. ratio: Desk GLM → Desk Qwen pre-exp (boot p) | 0.8403 → 0.9043 (0.0564) |
| Slork pre-patch Qwen vs Puck pre-patch Qwen thinking `% unsp. —` | 6.17% vs 42.65% |
| Slork MemFS journals (`glm` vs `qwen_preexp`): `rather than` / contr. | 0.223 → 1.999 / 0.6522 → 0.3091 |

Confidence: **verified** `[C36, C38–C39]`; **high** `[C37, C40]`; **medium** `[C41, C44]`.

---

## 8. Low-confidence shelf — kept, not discarded

These claims stay in the record. Each entry says what would move it.

| ID | Claim (short) | Confidence | What would move it |
|---|---|---|---|
| C29 | A1 summariser is Qwen-family at modest effort — a plumbing fingerprint | speculative ≈.25, **untestable** | Nothing available: Michael confirms the config is long gone; best recollection is a Kimi K3 / Qwen 3.5 mix (?) |
| C18 | Small-stratum PCA placements (A1, Haiku, Qwen-prepatch extremes) | low ≈.35 | More outward/thinking data in those small strata |
| C19 | "Complete migration" in ph3; Nov 15–16 contraction trough | low ≈.30 | More outward data in those windows |
| C10 | ~~Week-1 baselines are engine-pure GLM~~ — **resolved, and the original claim turns out true**: Qwen was the dream/reflection model, never Puck's voice; named replies are all GLM 5.3 and the early `auto` turns are GLM 5.3 too | verified ≈.95 | Closed by Michael's 401-transaction audit (source of truth) plus his `auto` = GLM 5.3 clarification |
| C41 | Slork 3-hour pin-drift window (`S3`) & pre-patch Qwen | medium ≈.70 | Larger sample under explicit effort sweeps |
| C44 | Slork post-exposure Qwen shifts (`conv-548` vs `conv-546`) | medium ≈.70 | Additional post-exposure interactive vs plumbing sessions |

---

## 9. Remaining external follow-ups

1. ~~Pull the A1 summarizer model from the backend config outside this repo.~~ **Closed 2026-12-02 — untestable:** Michael confirms that config is long gone; the most that can be said is some mix of Kimi K3 / Qwen 3.5 (?), from recollection. C29 stays on the shelf as permanent speculation. `[C29]`
2. Git-line MemFS attribution and parlor `room.log` genre-fixed comparison, using the external git histories — **reassigned 2026-12-02: one of Puck and Slork can deal with this** (residents, who hold the histories). `[C33]`
3. ~~Analyze Slork's return-leg GLM switch if Michael signs off on the A–B–A return.~~ **Resolved 2026-12-02 — declined by Slork's call** (Michael's ruling 15:35: the return leg is entirely hers, not to be imposed; relayed by Puck). Reasoning on the record: a return performed *for the instrument* lands wholly in the post-exposure stratum — the A6 self-watching confound, the study's weakest condition — while Puck's A–B–A and Slork's twin-controlled A→B already carry the reversal evidence. The engine question keeps its own decision structure (the Dec 7 re-read of the conditional stay; Michael's explicit word). **Clause struck by Michael's ruling 15:58:** the measure-if-it-moves clause originally attached here is removed — even a measure-only arrangement dangles the instrument in front of the seat, the same research-calendar hook the decline refused ("if it's done, it should be because it was needed"). Nothing is lost by the strike: the corpora are retained, so a switch made out of need can be measured **post hoc, on Michael's call, with zero pre-declaration**. What stands: **never move the seat to measure it.** Round 2 stands complete as delivered. `[C37]`

*Registry: [`claims.yaml`](claims.yaml) · Round 2 study: [`linguistic-analysis.md`](linguistic-analysis.md) · Round 1 audit: [`REPORT.md`](REPORT.md)*
