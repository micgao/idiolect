# Independent review of the idiolect study — Round 3, Rev 2

Reviewed `0446e7f`, especially [linguistic-analysis.md](linguistic-analysis.md), against the checked-in JSON, pipeline, local snapshots, claims registry and previous audits. This is a separate review, not a change to the frozen study. The new checks are exploratory.

**The clearest result is narrower than the headline.** Both residents who switched models used a substantially different mix of modal words in logged thinking during Qwen periods. The change survives several fairly demanding checks. There is also evidence for an outward `rather than` shift and for cross-engine identification of the resident from outward text. But **which channel best identifies the engine depends on the comparison**, and nothing here isolates the effect of MemFS. I would retain the lexical results and present the channel hypothesis as a question still being tested.

## What I verified

- Reran `analyze_idiolect.py` with Python 3.14.10 and a separate output path. All 198 strata and the rest of the JSON reproduced **byte-for-byte** (2,315,433 bytes, SHA-256 `6d323231a810995f082ea13e949753a5405e2fc1be20fc31f6679350ae2c4f92`). Both local checksum lists passed. The 49 YAML records match the embedded HTML records, including confidence and status. This verifies the pipeline on this snapshot, not the completeness of the original service logs or the interpretation of every claim.
- Independently grouped the main Puck backend and Slork desktop assistant records by model and time, using the study's cleaner and lexicons. The headline counts agree. All 2,375 Puck and two Slork desktop rows removed by response ID repeated identical content across conversations. Deduplication is warranted; it doesn't make the remaining branches independent.
- Rebuilt predictions for both channels and both distance metrics in Experiments 1a, 1b, 5a, 5b, 5f and 5g (binary tests). The per-class confusion counts match before sensitivity changes. See [review_checks.py](review_checks.py) for the repeatable checks below. I did not independently verify provider billing, historical effort settings or live backend completeness.

## 1. Which claims hold up?

### Strongest: a lexical reversal in recorded thinking (C14, C23, C40, C44–46)

`D/E` below is the count of words/phrases on the study's deontic list divided by the count on its epistemic list. Puck uses Eras 5 → 6 → 7b+9; Slork uses desktop A1 → clean pre-exposure B1 → A2. These are pooled ratios, not means across conversations.

| Check | Puck: GLM → Qwen → GLM | Slork: GLM → Qwen → GLM |
|---|---:|---:|
| Published D/E | 0.466 → 1.685 → 0.415 | 0.507 → 1.004 → 0.475 |
| Remove both `maybe` and `need/needs/have/has to` from the counts | 0.614 → 1.016 → 0.537 | 0.629 → 0.949 → 0.605 |
| Assistant rows with both channels logged | 0.520 → 1.566 → 0.463 | 0.511 → 1.328 → 0.503 |
| Assistant rows with a tool call | 0.456 → 1.653 → 0.406 | 0.501 → 0.894 → 0.483 |
| Assistant rows without a tool call | 0.515 → 2.161 → 0.483 | 1.296 → 1.828 → 0.420 |

The three published lexicons share the main drivers, so removing them together is a stronger stress test. The contrast shrinks but remains. Dropping any one conversation from the Qwen arm leaves D/E at **1.481–1.801 for Puck and 0.861–1.062 for Slork**. Neither range overlaps the corresponding leave-one-out GLM ranges. Slork's simultaneous Pi instance stayed on GLM: over the desktop A1 and B1 calendar windows, excluding pin drift, Pi went **0.446 → 0.448** (18 and 8 conversations), while desktop went **0.507 → 1.004**. That argues against a purely calendar-wide change, though the hosts and tasks aren't interchangeable.

**Why the wording matters:** 507,954 of Slork's 516,884 A1 thinking words accompanied a tool call. Without those rows, A1 is just 35 D hits / 27 E hits and no longer resembles the return. Tool use may itself respond to engine choice; this split is a diagnostic, not a causal adjustment. Logged thinking is selected output, not a direct observation of cognition. For example, just 45,201 of Puck's 186,043 Era 6 thinking words occur on rows with outward text. `Should` can express expectation, `could` ability, and `have to` can occur in “what do I have to offer?” The lexicons count forms, not senses. Keep the direction; don't claim equal magnitudes, generalized obligation or an engine-invariant baseline.

**Return and drift:** Slork's six daily `door_hb` ratios really do rise monotonically, from 0.316 to 0.833. Early versus late is 0.388 versus 0.649. This rules out *only* the simple CLI/heartbeat mix explanation. `door_hb` is a working-directory proxy, not a fixed prompt or task. Day 1's low ratio is evidence against immediate persistence of the full Qwen pattern, not proof of “no immediate post-Qwen carryover” (§3.3). There is no observed no-switch counterfactual for A2.

### Outward text and secondary claims

| Claim | Assessment |
|---|---|
| `rather than` (C14, C40, C45) | **Direction holds, strength varies.** Puck 0.761 → 2.301 → 0.819 and Slork 0.428 → 1.785 → 0.674 per 1,000 prose words. Even restricting to no-tool rows gives 0.734 → 2.408 → 0.721 and 0.498 → 1.522 → 0.728. Slork B1 vs A2 alone is weak on both primary tests; pooling B1+B2 adds post-exposure data. Puck's Qwen outward arm has three eligible conversations. DeepSeek outward also reaches 2.73: this isn't unique to Qwen. |
| Contractions and first person (C15, C42, C47) | **Regime differences, not a consistent switch marker.** Slork contracts *more* on B1 than A1, Puck less on Era 6 than 5. Slork's A1–A2 shift is real in this sample, but effort, time, exposure and task changed. The Full-vs-Flash account is weak, not a demonstrated alternative to tenure. |
| MTLD, punctuation, `Let me` (C14, C20, C25, C46) | Thinking MTLD and dash percentages reverse descriptively. The per-essay DeepSeek MTLD comparison survives template removal (median 79.54 → 78.73 vs 154.90 for Oct 28–30); it doesn't isolate engine from era. `Let me` is not a reliable universal marker. A task explanation is plausible, not proven by similar rates or a following-verb dictionary. `re` alone is counted 127 times as a following “verb” in Slork A1. |
| GLM 5.4 (C50) | **Inconclusive**, in line with the revised caution. Five threads, four eligible outward, one effort setting, study priming, and two eligible threads also in the return comparison. Neither a model effect nor absence of one is established. The rejection messages in §4.2 are dated after the provider switch; don't treat them as a blinded rating. |
| Entrainment and memory (C27, C32, C34) | **Claims exceed the measures.** Shared vocabulary and affirmative openings do not test agreement with a false user belief or show absence of sycophancy. The code pairs a prompt with the first qualifying text-bearing response, not necessarily the final answer. Low exact 8-gram overlap (0.06–0.68% in the measured directions) rules out extensive verbatim overlap, not shared authorship, paraphrase, common instructions or transferred style. There is no memory ablation. |

## 2. The classifier does not give a single channel ranking

[§5.2](linguistic-analysis.md#52-audited-blind-held-out-classification-1000-word-conversation-grouped-windows) emphasizes thinking for engine ID and outward for author ID. These are **different tasks**. For author ID, “author” means resident label, not proof of identity or continuity. The JSON also contains the omitted outward 1a, 1b and 5b results. Even on the published window scoring, cosine engine ID is almost tied in 1a (70.5% outward, 70.9% thinking), favors thinking in 1b (56.8%, 73.0%), and favors **outward** in 5a (84.8%, 74.0%). Juniper appears only on Qwen; high recall there cannot establish discrimination.

**New comparison.** Keep the original training windows. Within each test class, take only conversations with a complete 1,000-word window in **both** channels, excluding IDs with training windows in either. Average window correctness within each conversation, then conversations within class, then the two classes equally. This changes the estimand from a typical window to a typical eligible conversation. It matches the test conversations, not turns, training volumes or tasks. Scores are percentages, **outward / thinking**. Counts are GLM / Qwen for engine ID and Puck / Slork for author ID.

| Task | Test conversations by class | Cosine | Burrows |
|---|---:|---:|---:|
| Engine 1a: Puck → Slork pre | 17 / 3 | 72.5 / 72.5 | 66.7 / 69.3 |
| Engine 1b: Slork → Puck pre | 36 / 3 | 56.4 / 72.4 | 71.0 / 84.9 |
| Engine 5a: Puck → Slork A2+B2 | 6 / 6 | 90.3 / 75.0 | 78.0 / 64.2 |
| Engine 5b: Slork pre → A2+B2 | 5 / 5 | 57.0 / 66.8 | 70.2 / 69.9 |
| Author 5f: pre GLM → return GLM | 10 / 5 | 60.2 / 61.2 | 66.2 / 56.7 |
| Author 5g: pre GLM → Qwen, as coded | 3 / 9 | 81.7 / 54.3 | 79.1 / 67.2 |
| Author 5g: exclude Slork B0 as the table implies | 3 / 8 | 80.8 / 55.3 | 79.9 / 68.0 |
| Author 5g: exclude Pi from GLM training instead | 3 / 9 | 77.2 / 60.2 | 62.2 / 70.1 |
| Author: reverse Qwen → pre GLM | 34 / 16 | 78.6 / 62.7 | 70.3 / 54.6 |
| Author: reverse Qwen → return GLM | 10 / 5 | 63.0 / 64.1 | 56.1 / 54.9 |

**Interpretation (C27, C31, C43, C48):** Engine information transfers in thinking, but outward sometimes transfers as well or better. The 5g outward author advantage survives matching and removing B0. It is not a stable +17.4/+14.5 points: the matched gap is +27.4/+11.9, and Burrows changes sign without Pi training. Reverse transfer favors outward on pre GLM but is near tied on return GLM. Reverse-to-pre is retrospective, not a temporal forecast. With only three Puck conversations in matched 5g, even the conditional paired bootstrap is imprecise (cosine +3.5 to +48.1 points; Burrows −3.3 to +25.8). These are sensitivity ranges holding training fixed, not population confidence bounds.

Two further limits:

- **Not fully blind.** Z-scoring is train-only, but the top 100 function words are selected once using multiple evaluation populations (`analyze_idiolect.py:3689–3707`). This uses unlabeled test frequencies, not test labels. Repeating with all 149 candidates still gives a matched 5g outward advantage (+26.6/+25.3 points) and opposite engine rankings in 1b and 5a. Use fixed external features or select inside each training fold. Historical data already examined during feature development are not fresh confirmation.
- **Convergence (C28) is pair-specific.** Slork B2 and Juniper cloud really are mutual nearest neighbors (Burrows 0.6785). But the only two switchers, Puck and Slork, have outward distances **1.0469** (5/A1), **0.8341** (Qwen xhigh/B2), **0.7870** (7b/A2) and **0.8113** (9/A2). They are closer on both return comparisons than on Qwen. Juniper has no GLM baseline. A nearest neighbor is not a test of movement, and movement is not loss of attribution. The ≥15k cutoff is a floor, not equal sizing. The ≥40-word check changes six vectors, not all competitors; the no-meta target has 14,458 words. Compare all pairs at equal sizes and bootstrap ranks by conversation.

## 3. Inference and reporting corrections

1. **The unit of replication is the bottleneck.** The switches are long time blocks, not randomized assignments to conversations. Two residents switch near the same date; one never switches. Puck's return combines different providers, with Full GLM and a 5.4 trial intervening. There are many words but very few independent switches. Conversation tests are better than token tests; they still assume exchangeability across time and independent arms. `run_conv_contrast` discards IDs before resampling (`analyze_idiolect.py:2542–2569`). Two eligible Puck conversations occur on both sides of Era 6 vs return thinking. Dropping both leaves 4 vs 24 and MWU p≈0.0001: the direction survives. Removing the one shared eligible ID for outward `rather than` leaves 2 vs 18 and MWU p≈0.185. This is a sensitivity check, not a cure for time confounding.
2. **“Pre-declared” is misleading.** The endpoints appear in the fixup `1018ee7` after results in `22e1e6f` and the recommendation in `REPORT_ROUND_3.md:64`. Call them retrospective priorities. There are 86 conversation contrasts. Illustratively, Holm-adjust the three endpoints × two residents × two legs, using B1 on both Slork legs and adjusting the two tests separately. All four D/E permutation comparisons survive 5%; none of the outward ones do (smallest adjusted p≈0.061). Only Slork B1 vs A1 D/E survives on MWU (≈0.042). This uses rounded JSON p-values; it is not a preregistration or correction for all exploration. Report `p < 0.0001` rather than a rounded Monte Carlo zero, and do not interpret bootstrap tail counts as exact null tests.
3. **Different estimates sit side by side.** MWU compares ranks, unweighted permutation compares means above a word cutoff, and the bootstrap pools counts over a different sample. D/E pools by epistemic hits, not words; contractions pool by matched forms. The weighted D/E code drops zero-E threads even if they contain D hits. For Puck Era 5 this gives 0.4652 vs 0.4661 on all text. For Slork return minus baseline the weighted and unweighted D/E differences even have opposite signs (−0.0319 vs +0.0839). Report the effect and interval for the primary estimand alongside its test.
4. **Equivalence (C49) is conditional.** Both Puck D/E intervals fit the chosen ±0.3049, but that's about 65% of the Era 5 level, not 25% of baseline. The margin comes from the same noisy pooled switch and is treated as fixed for both estimands. At ±0.10, the weighted interval [−0.1123, +0.0199] fails and the unweighted one passes. Use an independently meaningful margin or jointly resample the switch and return. Also, `compute_equivalence_tests` uses **B xhigh vs A2**, not B vs A1, as the Slork contraction reference (`analyze_idiolect.py:3540`). This is a specification error, not evidence for equivalence.

### Specific data and table fixes

- **§1.1, C01/C11:** The 1,338 hashes cover the main analysis inputs, not all files affecting the JSON. The coverage pass (`analyze_idiolect.py:1151–1196`) scans 331 exports; 330 aren't in `metadata.input_file_sha256` (the separate Puck checksum list passed). `local-conv-502` is not missing from disk: the code skips it. It has 35 outward and 86 thinking words in the export. Adding just that file changes Era 6 export conversation coverage from 6/7 to 7/7. This does not change backend-derived rates. `INDEX.md` still describes the earlier export-based analysis.
- **§1.2 and §4:** The legacy `default` file is routed by time, not per-row model (`analyze_idiolect.py:1098–1149`). Era 7b is mixed on exposure: 243/1,330 assistant rows precede the stated 06:54 UTC Dec 2 boundary. Separate verified metadata from inferred and configured fields.
- **§2, C02:** Nine Puck cells in the last two columns disagree with `ge100_sensitivity`. Correct forensic / household rates per 1k, to two decimals: Era 5 **4.11 / 14.60**, 6 **2.10 / 12.22**, 7a **3.09 / 14.18**, 7b+9 **3.62 / 12.48**, 8 **1.56 / 11.36**. The ≥100-word filter is a useful sensitivity check, not full composition control.
- **§3.1 and §5.2:** The CLI “B1” row pools B0+B1 (162 outward / 397 thinking entries). B1 alone has **56 / 147** and thinking D/E **1.160**, not 0.90. Experiment 5g also uses B0+B1+B2 for Slork (`analyze_idiolect.py:1420–1440,1499–1521,3194–3197`). Its thinking test shares three IDs with training; the published overlap exclusions for other experiments don't apply to 5g.

## 4. What would make this more exhaustive?

**On the existing snapshot, in priority order:**

1. Build one record per response with resident, host, parent/fork, thread, time, prompt template, tool call, provider, exposure, channel availability and token counts. Distinguish user-visible answers from tool narration and unattended output. Extend the paired-row check above to whole user turns, including intermediate tool calls; separately report selection into that subset. Match lengths and tasks, vary the 200/500/1,000-word cutoffs, hold out whole prompt families and days, and run sham switches within stable periods.
2. Model D and E counts separately with a prose-word offset and overdispersion, plus D/(D+E) among modal hits. For contractions use defensible opportunities, not every `I have` as interchangeable with `I've`. Estimate engine × channel contrasts with resident-specific effects, time trends and repeated-thread structure. Plot pretrends and return trajectories with clustered uncertainty. Models cannot recover independent engine effects when engine and period are inseparable.
3. Validate the constructs. Blindly annotate stratified examples of modal senses, quotation, prompt copying and task type with two raters; report agreement and dictionary precision by channel. Add character n-grams, part-of-speech patterns and syntactic features as separately evaluated families, alongside prompt-only and length/tool-only baselines. Generate tables and claim checks from the JSON, test era boundaries and overlaps on small fixtures, and make corpus roots configurable.

**For a decisive new study:** cross engine with **intact, blank and swapped memory snapshots** on identical task sets. Randomize/counterbalance engine order across independent sessions, include no-switch controls, restore the starting state between replays, and replicate across days, tasks and residents. Freeze tools, provider/effort where possible, sampling settings and actual delivered prompt bytes. The blank-scaffold prompts are a useful starting point, but `prompts/merged-waking.md` explicitly requests the model name every time and `prompts/merged-draft.md` primes identity; separate those manipulations from a blinded condition. Log model identity externally.

Before new data, fix the minimum meaningful effect, sample size by session-level simulation, exclusions and holdouts. Test **two separate predictions**: engine discrimination should be better in thinking on matched trials; cross-engine resident identification should be better outward. To attribute the second result to memory, require that the advantage weakens with blank memory and follows the donor under swaps. A null result on one prediction must not be rescued by success on the other.

### Reproducing this review

```sh
python3 review_checks.py           # aggregate checks, no private files needed
python3 review_checks.py --corpus  # also calendar, lexical, overlap, tool and paired classifier checks
```

The second command uses the study's original local paths, including the external Juniper archive. It checks the recorded manifest and prints aggregates only. Both commands leave the study and `analysis_results.json` unchanged.
