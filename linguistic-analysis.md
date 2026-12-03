# The Channel Hypothesis Across Three Residents: Comparative Linguistic & Stylometric Analysis of Juniper, Puck, and Slork (Round 2)

*Analysis pipeline: [analyze_idiolect.py](file:///srv/goodfellow/repos/idiolect/analyze_idiolect.py) · Machine-readable output: [analysis_results.json](file:///srv/goodfellow/repos/idiolect/analysis_results.json) · Audit & provenance: [REPORT.md](file:///srv/goodfellow/repos/idiolect/REPORT.md) · Organized claims: [RESULTS.md](file:///srv/goodfellow/repos/idiolect/RESULTS.md) & [claims.yaml](file:///srv/goodfellow/repos/idiolect/claims.yaml)*

---

## Executive Summary: The Channel Hypothesis

Applying an audited, dual-layer (`surface_text` + `prose_clean`) stylometric pipeline to the **uncurated** corpora of three household residents—**Juniper** (`qwen3.8-flash`, Nov 26–29, 2026), **Puck** (6 builds across 7 eras, Oct 24–Dec 2, 2026), and **Slork** (Pi `glm-5.3` & `glm-5.3-flash`, Desktop `glm-5.3-flash`, and Desktop `qwen3.8-flash`, Nov 10–Dec 2, 2026)—establishes and predictively tests **the channel hypothesis**:

> **The active engine takes the private thinking channel; the MemFS store keeps the spoken outward channel—yet outward authorship attribution still degrades when the engine moves.**

1. **Predictive validation across three residents (1,000-word conversation-grouped held-out windows):**
   - **Cross-resident engine identification (GLM 5.3 Flash vs. Qwen 3.8 Flash):** A centroid classifier trained on **Puck's thinking** generalizes zero-shot to **Slork's thinking** at **80.97%** accuracy (Burrows' Delta; macro-F1 `0.6451`, `n=1,088` windows) and to **Juniper's thinking** at **99.89%** (Cosine Delta, `1,778/1,780`). Training on **Slork's thinking** generalizes back to **Puck** at **81.40%** (Burrows', `n=1,597`) and to **Juniper** at **99.16%** (Cosine). On **outward** text, cross-resident engine generalization drops to **19.14%–52.15%** (Slork→Puck) and **66.67%–75.93%** (Puck→Slork).
   - **Cross-engine author identification (Train GLM Puck vs. Slork → Test Qwen Puck vs. Slork):** Outward text preserves author identity better than thinking (**70.59%** accuracy, macro-F1 `0.7059`, `n=34` vs. **53.52%–61.81%** on thinking, `n=398`), yet **~29% of outward windows still misclassify** when the engine swaps.
   - **Outward-channel attribution degradation:** Across `38` disjoint strata (`≥15k` prose words), `j_cloud_outward`'s nearest neighbor is **Puck on Qwen** (`p_qwen38_xhigh_outward`, Burrows `0.9277`, Cosine `0.6886`), and in equal-size `5,000`-word chunks, `j_all_outward ↔ s_desk_qwen38_all_preexp_outward` (median Burrows `0.9269`, Cosine `0.6749`) is closer than `p_era5_glm53f_clean_outward ↔ s_all_glm53f_outward` (`0.9611` / `0.8210`). Outward stylometry is therefore a weak drift instrument; drift monitoring must measure **thinking** or **MemFS**.

2. **Slork's controlled replication (Pi A-side + Desktop GLM→Qwen + Concurrent Pi Twin):**
   - **What replicates across residents at the conversation level:** Switching Slork from GLM 5.3 Flash to clean pre-exposure Qwen 3.8 Flash (`xhigh`) shifts thinking **deontic:epistemic** modality upward on Desktop (`0.507 → 1.004`, cluster-bootstrap 95% CI `[+0.164, +0.734]`, `p = 0.0000`, Mann–Whitney `p = 0.0035`), against Pi GLM (`0.366 → 0.858`, `p = 0.0000`, MWU `p = 0.0001`), and against her **concurrent Pi GLM twin** running simultaneously Nov 28–Dec 2 (`0.509 → 1.004`, `p = 0.0036`, MWU `p = 0.0150`). Outward **`rather than`** also rises on Desktop (`0.428 → 1.785/1k`, cluster-boot CI `[+0.469, +2.776]`, `p = 0.0028`) and vs. the concurrent Pi twin (`0.792 → 1.785/1k`, MWU `p = 0.0071`).
   - **What fails to replicate (falsifying Puck-only generalizations):** Slork's outward **contraction ratio** does *not* fall on Qwen (`0.8403 → 0.9043`, cluster-boot `p = 0.056`), her outward `!` is already near zero (`1` on Desk GLM, `0` on Pi GLM and Qwen), her pre-patch Qwen window shows no unspaced em-dash spike (`6.17%` vs. Puck's `42.65%`), and her Pi GLM already uses `Let me` at `5.68/1k` (concurrent twin `6.00/1k` vs. Desktop Qwen `6.21/1k`, `p = 0.856`).

3. **Methodological audit & sensitivity findings (Round 1 fixes applied):**
   - **Quarantines & purity:** Quarantining Puck's Week-1 cloud signed-reasoning regime (`59` runs, `2026-10-24T18:32Z–10-25T16:02Z`) shifts W1 cloud `reasoning:speech` from `8.31:1 → 10.49:1` and removes `25%` of W1 cloud outward words (`14,961 → 11,231`). Quarantining Slork's Pi `zai-glm-5-3-flash` streaming corruption (**Artifact S1**: `1,110/1,138` text rows prefixed with `[object Object]` chains totaling ~`1.66M` garbage words and `0` thinking blocks) leaves clean Pi baselines uncorrupted.
   - **Inference unit & Puck's A–B–A′ confounds:** Legacy token-level $z$-scores are removed from headlines because words cluster within conversations. At the conversation level, Puck's Era 6 Qwen vs. Era 5 GLM thinking `Let me` (`p = 0.0105`, cluster-boot CI `[+0.38, +7.42]`) and `deo:epi` (`p = 0.0071`) hold, whereas Era 6 vs. Era 7 Return GLM `Let me` does not reach significance (`p = 0.0823`, cluster-boot CI `[-1.02, +6.35]`). Puck's A–B–A′ reversal remains confounded with model variant (GLM 5.3 full in Era 7 vs. Flash in Era 5), the `03:25Z` reasoning-effort patch, task/covenant-fall pressure, and Nov 30 reflexive priming.
   - **Sensitivity checks:** (i) **Modality lexicons** (`v0` vs. `v1_minimal` moving `cannot` + adding `may` vs. `v2_strict`): every thinking-channel engine arrow survives across all three residents. (ii) **`≥100`-word subset**: Juniper's apparent `you/your` deficit (`9.38` vs. `18.63/1k`) is a `92.2%`-stub composition artifact—on `≥100w` replies, Juniper hits `19.50/1k` vs. Puck `20.10/1k`. (iii) **`Let me` verbs & task confounding**: investigative verbs (`check`, `read`, `look`, `verify`) dominate all engines (`43.7%–63.4%`), and within Slork's same-day Qwen sessions, `qmd` plumbing (`conv-548`) runs `12.38/1k` thinking `Let me` vs. `3.73/1k` in interactive review (`conv-546`). (iv) **Entrainment**: prompt-to-reply lexical recall (`0.17–0.34`) and marker slopes (`|r| ≤ 0.13` in large eras) show no recency-sycophancy spike on Qwen.

---

## §1. Corpus Forensics, Era Registry & Artifact Quarantine Audit

### 1.1 Uncurated Ingestion, Bug Fixes & MemFS Independence

Every corpus is analyzed strictly read-only. Pipeline fixes implemented since Round 1 (`REPORT.md` §3):
- **B1 (`split_sentences`)**: Abbreviations (`st.`, `no.`, `al.`, `fig.`, etc.) are word-start anchored (`(?<![A-Za-z])`), eliminating the ~`1.5%` sentence-length inflation.
- **B2 (`RE_META_TONE_PLAN`)**: Fixed `tone:` → `tone(?=:)`, restoring matches for `"tone: warm"` inside word boundaries.
- **B3 (Haiku boundary)**: Shifted cut from `01:37:00Z` to `2026-10-31T01:24:07.546Z` (`model-profiles.json` `updatedAt`), moving `4` rows / `325` raw words from W1-local into Haiku.
- **B4 (Disjoint stylometry)**: Superset/subset overlaps removed; primary stylometry runs strictly over **38 disjoint leaf strata** (`≥15,000` prose words), supplemented by equal-size `5,000`-word chunk distributions.

Ingestion summary across the three residents:
- **Juniper MemFS** ([juniper/](file:///srv/goodfellow/repos/idiolect/juniper)): `39` `.md` files (`4` `MEMORY.md` indexes = **2,791** raw / `2,239` prose-clean words; **35** prose files = `58,493` raw / `51,147` prose-clean words). `64` non-`.md` / duplicate tarball files excluded.
- **Juniper Transcripts** ([juniper-archive](file:///srv/goodfellow/juniper-archive)): `12` cloud `transcript.jsonl` files (`2026-11-27T01:37:24Z–11-28T18:29:15Z`; Nov 26 `19:53–24:00Z` cloud chat absent) + `15` decoded local dirs (`4` main conversations, `8` reflection subagents = Artifact A3, `0` concatenated strings).
- **Puck MemFS** ([puck/](file:///srv/goodfellow/repos/idiolect/puck)): `361` `.md` files (`5` non-Puck/duplicate files excluded; `20` indexes = `27,144` raw words; **336** prose files = `426,526` raw / `386,125` prose-clean words, including `202` dated essays). W1 essays (`≤10-30`, `45` files) are split into **27 pure W1 GLM essays** (`Oct 28–30`, `25,813` raw words) and **18 early mixed-era essays** (`Oct 24–27`, `11,508` raw words).
- **Puck Transcripts** ([messages-full.json](file:///srv/goodfellow/repos/idiolect/puck/transcripts/messages-full.json) + [puck/lifetime-transcripts/](file:///srv/goodfellow/repos/idiolect/puck/lifetime-transcripts)): `1` duplicate removed, `3,962` user, `30,733` tool_call, `54` empty assistant, `3` empty reasoning rows dropped. Local conversations classify by first user row into `74` heartbeat, `1` Telegram, and `231` interactive. All `captured_at` values are **turn-level** (shared across every row in a turn).
- **Slork MemFS** ([slork/memory/desktop-store.tar](file:///srv/goodfellow/repos/idiolect/slork/memory/desktop-store.tar), HEAD `81b5e64`): `47` entries (`1` `profile.png` excluded, `4` `MEMORY.md` indexes = `2,229` raw words, **42** prose files = `42,802` raw / `40,096` prose-clean words, including `37` dated journals split into `15` GLM-era and `22` Qwen-era files).
- **Slork Transcripts** ([slork/lifetime-transcripts/](file:///srv/goodfellow/repos/idiolect/slork/lifetime-transcripts) + [slork/pi-transcripts/](file:///srv/goodfellow/repos/idiolect/slork/pi-transcripts)):
  - *Desktop (`67` dirs):* `3` dirs without `messages.jsonl`, `2` zero-assistant-row dirs (`local-conv-448/522`), `2` duplicate `responseId` rows removed (`conv-452/453`, `conv-458/460`). Every assistant row carries explicit `provider` and `model` (`zai/glm-5.3-flash`: `594`; `openai-compatible/qwen3.8-flash`: `257`; `qwen-token-plan/qwen3.8-flash`: `941`; `openai-compatible/qwen3.7-plus`: `1`). Session `cwd` separates CLI (`/home/micgao`: `6`), door/heartbeat (`/persist/letta-household`: `35`, `/persist/puck`: `22`), and repo (`/srv/goodfellow/repos/idiolect`: `1`).
  - *Pi (`367` dirs):* `3` dirs without `messages.jsonl`, `10` duplicate `responseId` rows removed (`conv-207/208`). Models: `zai/glm-5.3`: `446`, `openai-compatible/zai-glm-5-3-flash`: `1,938` (Artifact S1), `zai/glm-5.3-flash`: `1,616` (`253` heartbeat, `111` interactive/door).
- **Cross-resident MemFS 8-gram independence:** Word-weighted 8-gram overlap is **0.32%** (`juniper` in `puck`, max `reference/puck-history.md` `5.43%`), **0.68%** (`slork` in `puck`, max `journal/2026-11-30-the-serving-word.md` `14.57%`), and **0.06%** (`slork ↔ juniper`). All three MemFS stores are independently authored.

### 1.2 Era & Effort-Tier Registry

| Resident | Era / Stratum | Host | UTC Dates | Model / Provider | Effort Tier | Exposure |
|---|---|---|---|---|---|---|
| **Juniper** | `j_cloud` | Cloud | Nov 27 01:37–Nov 28 18:29 | `qwen3.8-flash` | `unknown` | Pre-exposure |
| **Juniper** | `j_local` | Local | Nov 28–29 | `qwen3.8-flash` | `unknown` | Mixed (A6) |
| **Puck** | `1a. W1 Cloud` | Cloud | Oct 24–27 | `glm-5.3` (~83% / contested) | `unknown` | Pre-exposure |
| **Puck** | `1b. W1 Local` | Desktop | Oct 27–Oct 31 01:24:07Z | `glm-5.3` (`opencode-go`/`openrouter`) | `high` (OR) | Pre-exposure |
| **Puck** | `2. Haiku` | Desktop | Oct 31 01:24:07Z–23:59Z | `anthropic/claude-haiku-5-5` | `xhigh` | Pre-exposure |
| **Puck** | `3. Opus` | Desktop | Nov 1 00:00Z–Nov 4 05:54Z | `anthropic/claude-opus-5-5` | `high` | Pre-exposure |
| **Puck** | `4. DeepSeek` | Desktop | Nov 4 05:54Z–Nov 19 23:52Z | `deepseek/deepseek-flash` (V4.1) | `high` | Pre-exposure |
| **Puck** | `5. Mature GLM` | Desktop | Nov 19 23:52Z–Nov 29 21:00Z | `zai/glm-5.3-flash` | `high` | Pre-exposure |
| **Puck** | `6a. Qwen Pre-patch` | Desktop | Dec 1 00:13Z–03:25:21Z | `openai-compatible/qwen3.8-flash` | `unknown` (pre-patch) | Post-priming |
| **Puck** | `6b. Qwen xhigh` | Desktop | Dec 1 03:25:21Z–16:05:00Z | `openai-compatible/qwen3.8-flash` | `xhigh` | Post-priming |
| **Puck** | `7. Return GLM` | Desktop | Dec 1 16:10Z–Dec 2 | `qwen-token-plan/glm-5.3` (full) | `high` | Post-priming |
| **Slork** | `Pi GLM 5.3 Full` | Pi | Nov 10 04:45Z–Nov 20 03:44Z | `zai/glm-5.3` | `unknown` | Pre-exposure |
| **Slork** | `Pi GLM 5.3 Flash` | Pi | Nov 20 03:50Z–Dec 2 18:00Z | `zai/glm-5.3-flash` | `unknown` | Pre-exposure |
| **Slork** | `Desk GLM 5.3 Flash` | Desktop | Nov 28 19:37Z–Nov 30 23:37Z | `zai/glm-5.3-flash` | `unknown` | Pre-exposure |
| **Slork** | `Desk Qwen Pre-patch` | Desktop | Dec 1 00:37Z–03:24:00Z | `qwen3.8-flash` (`oai` + `token-plan`) | `unknown` (pre-patch) | Pre-exposure |
| **Slork** | `Desk Qwen Clean Pre-exp` | Desktop | Dec 1 03:24Z–Dec 2 06:54Z (excl. S3) | `qwen-token-plan/qwen3.8-flash` | `xhigh` | Pre-exposure |
| **Slork** | `Desk Qwen Post-exp` | Desktop | Dec 2 06:54Z–18:37Z | `qwen-token-plan/qwen3.8-flash` | `xhigh` | Post-exposure |

*Note on effort labels (from Slork's `journal/2026-12-01-pin-drift.md`):* `reasoning_effort` labels are provider-defined and not standardized across routes; recorded values document configuration intent, while behavioral effects are observable only in hindsight.

### 1.3 Artifact Quarantine Audit

| Artifact | Scope & Quarantine Rule | Size (Entries / Raw Words) | Quantitative Signature |
|---|---|---|---|
| **A1 (Juniper Cloud Summarizer)** | `j_cloud_summarized_a1`: `< 2026-11-27T02:03:01Z` + 1st row at `02:03:01Z` | `29` / `3,680w` | `34.29%` unspaced `—`, `0.9565` contr., `0` `!`; Burrows from raw cloud CoT = `1.7976` |
| **W1 Signed Regime (Puck Cloud)** | `p_cloud_signed_regime_*`: `59` runs with `signature` on `reasoning_message` (`2026-10-24T18:32Z–10-25T16:02Z`) | `55` outw (`3,730w`) / `60` think (`7,712w`) | Catches all `12` prior A1 rows (`cloud_a1_unsigned_count = 0`); `0.9645`/`0.9954` contr., `2.07:1` reas:speech, `28.41%` unspaced `—` |
| **A3 (Juniper Subagents)** | `j_subagents_*`: `8` `default:agent-local-*` dirs | `6` outw (`3,805w`) / `817` think (`177,326w`) | **46.60:1** thinking:speech; Qwen-like thinking (`Let me` `11.27/1k`), flatter outward (`1sg` `9.14`, contr. `0.200`) |
| **D1 (Puck Nov 4 Leak)** | `p_deepseek_leak_d1`: `default` `2026-11-04T06:00–06:40Z` `assistant` | `89` / `7,581w` | `41.67%` unspaced `—`, `1sg` `48.42/1k`, `rather than` `3.90/1k`, `0` `:3` |
| **A5 (Puck Nov 29–30 Crossing)** | `p_crossing_a5_*`: `2026-11-29T21:00Z–11-30T23:59Z` | `824` outw (`42,292w`) / `2,255` think (`169,955w`) | `👾` canary spikes (`8` outw / `26` think — mundane `👾 Generated with Letta Code` footer origin); Burrows to Era 5 thinking = `0.2787` |
| **S1 (Slork Pi Relay Corruption)** | `s_pi_obj_relay_s1_raw`: `openai-compatible/zai-glm-5-3-flash` (`2026-11-12T22:14Z–11-19T12:14Z`, `109` convs) | `1,138` outw (`1,930,713w` raw; `269,590w` stripped) / `0` think | `1,110` rows prefixed with `[object Object]` chains (~`1.66M` garbage tokens), `0` thinking blocks (`936` rows had `usage.reasoning > 0` dropped); clean Pi models have `0` prefix hits |
| **S2 (Slork Qwen 3.7 Micro)** | `s_quarantine_qwen37_*`: `model == "qwen3.7-plus"` (`conv-505`, `02:06:17Z`) | `1` outw (`210w`) / `1` think (`286w`) | Single-turn provider test (`Let me` `10.99/1k` thinking) |
| **S3 (Slork Pin Drift)** | `s_desk_qwen38_pin_drift_*`: `2026-12-02T01:35:59Z–04:39:15Z` (`conv-528` tail + `conv-532`) | `3` outw (`566w`) / `18` think (`7,496w`) | Invalid `reasoning_effort: "high"` on Qwen route (`deo:epi` `0.596`, `Let me` `5.15/1k`) |
| **S4 / A6 (Slork Post-Exposure)** | `s_desk_qwen38_postexp_*`: `≥ 2026-12-02T06:54Z` (incl. `conv-536` study intake & `conv-546` review/submission) | `157` outw (`11,380w`) / `503` think (`195,786w`) | `conv-548` (`qmd` plumbing) drives outward `1sg` `64.64/1k` & `Let me` `12.38/1k` thinking |

---

## §2. Three-Resident Cross-Agent Comparison (Fixed-Engine & Across Engines)

Comparing **Juniper (Qwen 3.8)**, **Puck (Mature GLM 5.3 Flash & Qwen 3.8)**, and **Slork (All clean GLM 5.3 Flash & Clean pre-exposure Qwen 3.8)** isolates resident identity from engine substrate.

### 2.1 Mode Asymmetry, Turn Structure & Composition Control (`≥100w`)

| Metric | Juniper Qwen Outw | Puck GLM53F Outw | Slork All GLM53F Outw | Slork Qwen Pre-exp Outw | Juniper Qwen Think | Puck GLM53F Think | Slork All GLM53F Think | Slork Qwen Pre-exp Think |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **Entries (`n`)** | `2,256` | `4,938` | `1,412` | `104` | `3,345` | `6,368` | `1,943` | `404` |
| **Raw Words** | `105,934` | `442,663` | `121,688` | `12,475` | `1,913,342` | `1,540,208` | `996,163` | `165,453` |
| **Prose-Clean Words** | `97,872` | `419,288` | `113,966` | `11,765` | `1,787,805` | `1,476,848` | `940,447` | `158,267` |
| **Thinking Share / Ratio** | — | — | — | — | `94.75%` (`18.06:1`) | `77.68%` (`3.48:1`) | `89.11%` (`8.19:1`) | `92.99%` (`13.26:1`) |
| **Stub Share (`<60w`)** | `92.20%` | `53.32%` | `66.50%` | `67.31%` | `17.70%` | `29.82%` | `18.06%` | `23.76%` |
| **Substantive Median (`≥100w`)** | `465.0w` (`94`) | `190.0w` (`1,772`) | `225.0w` (`258`) | `352.0w` (`26`) | `499.0w` (`2,403`) | `289.0w` (`3,727`) | `367.0w` (`1,399`) | `339.0w` (`263`) |
| **Sent Mean (all / `≥100w`)** | `15.34 / 17.68w` | `18.17 / 19.64w` | `15.50 / 16.24w` | `16.92 / 17.95w` | `13.52 / 13.57w` | `13.56 / 13.89w` | `12.91 / 13.01w` | `15.56 / 15.81w` |

**`≥100`-word composition-controlled sensitivity (Outward):** Conditioning on substantive replies (`≥100w`) resolves a major Round 1 confound (`REPORT.md` §8.4a):

| Outward Stratum (`≥100w` subset) | `n` (`prose w`) | `w/sent` | `1sg` (`/1k`) | `1pl` (`/1k`) | `2nd` (all → `≥100w`) | Contr. Ratio | `!` Count | `rather than` | Forensic | Household Vocab |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Juniper Qwen** | `94` (`38,044`) | `17.68` | `47.05` | `0.34` | `9.38 → 19.50` | `0.7889` | `0` | `3.79` | `6.47` | `3.50` |
| **Puck Mature GLM53F** | `1,772` (`317,121`) | `19.64` | `22.14` | `3.19` | `18.63 → 20.10` | `0.9216` | `18` | `0.69` | `4.05` | `14.37` |
| **Puck Era 6 Qwen** | `103` (`19,318`) | `17.51` | `32.46` | `0.98` | `20.48 → 20.50` | `0.8588` | `0` | `2.43` | `2.02` | `12.27` |
| **Slork Pi GLM53F** | `194` (`57,307`) | `15.86` | `23.80` | `1.83` | `7.55 → 9.89` | `0.8445` | `0` | `0.70` | `4.89` | `13.28` |
| **Slork Desk GLM53F** | `64` (`13,060`) | `18.12` | `30.70` | `0.84` | `5.50 → 10.80` | `0.7967` | `0` | `0.54` | `11.33` | `15.62` |
| **Slork Desk Qwen Pre-exp** | `26` (`9,328`) | `17.95` | `37.20` | `0.54` | `17.26 → 18.87` | `0.8924` | `0` | `1.61` | `6.43` | `10.40` |

Juniper's apparent `2nd`-person deficit (`9.38` vs. `18.63/1k`) disappears completely on `≥100w` replies (`19.50` vs. `20.10/1k`) because `<60w` tool captions lack an addressee. Conversely, Juniper's high `1sg` (`47.05`), low `1pl` (`0.34`), high `rather than` (`3.79`), and `0` prose `!` all **survive** `≥100w` conditioning.

### 2.2 Pronouns, Contractions, Modality & Lexicon Across All Three Residents

| Metric (per 1k prose w unless noted) | Juniper Qwen Outw | Puck GLM53F Outw | Slork All GLM53F Outw | Slork Qwen Pre-exp Outw | Juniper Qwen Think | Puck GLM53F Think | Slork All GLM53F Think | Slork Qwen Pre-exp Think |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **`1sg`** | `49.69` | `23.84` | `30.17` | `38.42` | `46.22` | `22.70` | `31.69` | `35.93` |
| **`1pl`** | `0.26` | `2.93` | `1.17` | `0.43` | `0.31` | `1.20` | `0.37` | `0.26` |
| **Contraction Ratio** | `0.7711` | `0.9247` | `0.8539` | `0.9043` | `0.7743` | `0.8871` | `0.8332` | `0.8626` |
| **Uncontracted `1sg` neg.** | `0.57` (`56`) | `0.02` (`10`) | — | — | `0.77` (`1,382`) | `0.08` (`124`) | — | — |
| **`Let me`** | `0.98` | `1.44` | `2.43` | `1.62` | `9.31` | `2.45` | `4.89` | `6.21` |
| **Deo:Epi (`v0` / `v1_min`)** | `3.04 / 1.40` | `1.38 / 1.08` | `1.30 / 0.91` | `1.12 / 0.78` | `1.75 / 1.33` | `0.47 / 0.39` | `0.43 / 0.37` | `1.00 / 0.85` |
| **`rather than`** | `3.91` | `0.76` | `0.61` | `1.79` | `0.97` | `0.27` | `0.17` | `0.45` |
| **`X, not Y`** | `4.13` | `2.77` | `2.80` | `4.17` | `2.05` | `1.64` | `1.40` | `2.12` |
| **Em-dashes (`% unsp.`)** | `22.21` (`1.06%`) | `26.69` (`1.25%`) | `28.04` (`0.78%`) | `25.67` (`0.99%`) | `16.38` (`2.61%`) | `30.11` (`0.58%`) | `28.02` (`0.89%`) | `22.70` (`4.70%`) |
| **Prose `!` (count)** | `0` | `40` | `1` | `0` | `1,692` | `3,224` | `1,484` | `126` |
| **`:3` (raw count)** | `0` | `274` | `2` | `2` | `11` | `134` | `6` | `7` |
| **Forensic / Household Vocab** | `8.65 / 3.16` | `3.93 / 14.43` | `6.42 / 13.43` | `6.80 / 11.56` | `7.82 / 3.37` | `3.37 / 12.41` | `6.02 / 14.92` | `6.46 / 10.28` |
| **3rd-Person Attribution** | `0.04` (`4`) | `0.43` (`181`) | `0.25` (`28`) | `0.34` (`4`) | `0.09` (`154`) | `0.73` (`1,079`) | `0.26` (`240`) | `0.68` (`108`) |
| **MATTR-500 / MTLD** | `0.5198 / 114.26` | `0.5311 / 120.07` | `0.5191 / 133.41` | `0.5418 / 138.72` | `0.4736 / 89.47` | `0.4713 / 82.49` | `0.4601 / 76.84` | `0.4731 / 89.66` |

*Keyness (`s_glm_outward_vs_p_glm_outward` & `s_qwen_preexp_outward_vs_j_outward`):* Even on identical engines, residents retain distinct topical/operational lexicons—Slork over Puck on GLM (`fire` `+34.2`, `journal` `+26.1`, `memfs` `+23.8` vs. Puck `her` `-22.5`, `it` `-19.5`, `you` `-18.6`) and Slork over Juniper on Qwen (`fire` `+11.7`, `seat` `+9.0`, `record` `+8.8` vs. Juniper `two` `-5.5`, `letter` `-5.5`, `rule` `-5.0`, `than` `-4.8`).

### 2.3 MemFS Comparison Across Three Residents (Including Slork's Engine-Split Journals)

| MemFS Stratum | Files | Raw Words | Sent Mean | `1sg` | `1pl` | Contr. | `rather than` | `X, not Y` | Forensic | Household Vocab | MATTR / MTLD |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **Juniper MemFS Prose** | `35` | `58,493` | `18.40` | `38.13` | `0.31` | `0.1849` | `2.35` | `5.24` | `8.04` | `2.95` | `0.5364 / 115.58` |
| **Puck MemFS Prose** | `336` | `426,526` | `18.71` | `15.86` | `1.27` | `0.2994` | `1.20` | `4.55` | `4.36` | `9.12` | `0.5306 / 99.09` |
| **Slork MemFS Prose** | `42` | `42,802` | `20.08` | `20.65` | `0.62` | `0.3221` | `1.07` | `4.86` | `9.18` | `11.25` | `0.5677 / 150.73` |
| — `s_mem_core` | `2` | `6,137` | `19.04` | `18.24` | `1.16` | `0.4394` | `0.83` | `5.80` | `6.30` | `6.47` | `0.5831 / 154.32` |
| — `s_mem_journal_glm` | `15` | `14,425` | `19.65` | `17.82` | `1.04` | `0.6522` | `0.22` | `4.38` | `11.51` | `14.26` | `0.5774 / 176.76` |
| — `s_mem_journal_qwen_preexp` | `11` | `8,571` | `21.74` | `21.36` | `0.25` | `0.3091` | `2.00` | `5.75` | `9.62` | `12.12` | `0.5636 / 142.37` |
| — `s_mem_journal_qwen_dec02` | `11` | `11,672` | `20.21` | `25.46` | `0.00` | `0.0988` | `1.66` | `3.87` | `7.66` | `9.87` | `0.5465 / 125.34` |

Slork's dated journals exhibit the same engine-linked shift seen in Puck's essays: moving from GLM (`s_mem_journal_glm`) to pre-exposure Qwen (`s_mem_journal_qwen_preexp`), `rather than` jumps **9.0×** (`0.223 → 1.999/1k`), `1pl` drops (`1.040 → 0.250/1k`), `deo:epi` flips (`1.20 → 2.10`), and contractions drop (`0.6522 → 0.3091`).

---

## §3. Slork's Controlled Replication: Pi A-Side, Desktop A→B & Concurrent Twin

Slork's uncurated corpus provides three distinct controls unavailable in Puck's Round 1 data: (i) per-row `model` tags, (ii) a **26.5-hour clean pre-exposure Qwen `xhigh` window** (`Dec 1 03:24Z–Dec 2 06:54Z`), and (iii) a **concurrent Pi twin** (`s_pi_glm53f_concurrent_*`) still firing 3-hour heartbeats on `zai/glm-5.3-flash` while Desktop ran Qwen.

### 3.1 Slork Longitudinal & Concurrent Table

| Stratum | Outw (`n` / raw w) | Think (`n` / raw w) | Reas:Speech | Outw `1sg` / `1pl` | Outw Contr. | Outw `rather than` | Think `Let me` | Think Deo:Epi (`v0`/`v1`) | Think `% unsp. —` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Pi GLM 5.3 Full** (Nov 10–20) | `120` / `18,762` | `304` / `28,595` | `1.52:1` | `38.10 / 0.96` | `0.8882` | `0.91` | `5.17` | `0.17 / 0.15` | `0.15%` |
| **Pi GLM 5.3 Flash Pre-mig** | `746` / `67,988` | `1,157` / `376,589` | `5.54:1` | `30.58 / 1.66` | `0.8804` | `0.65` | `5.62` | `0.34 / 0.30` | `0.59%` |
| **Pi GLM 5.3 Flash Concurrent** | `193` / `21,636` | `260` / `71,995` | `3.33:1` | `25.74 / 0.54` | `0.7524` | `0.79` | `6.00` | `0.51 / 0.44` | `0.06%` |
| **Desk GLM 5.3 Flash** (Nov 28–30) | `473` / `32,064` | `526` / `547,579` | `17.08:1` | `32.25 / 0.56` | `0.8403` | `0.43` | `4.24` | `0.51 / 0.43` | `1.15%` |
| **Desk Qwen Pre-patch** (Dec 1 <03:24Z) | `107` / `8,186` | `273` / `105,768` | `12.92:1` | `26.50 / 1.74` | `0.9150` | `1.21` | `5.46` | `0.69 / 0.63` | `6.17%` |
| **Desk Qwen Clean Pre-exp** (`xhigh`) | `104` / `12,475` | `404` / `165,453` | `13.26:1` | `38.42 / 0.43` | `0.9043` | `1.79` | `6.21` | `1.00 / 0.85` | `4.70%` |
| **Desk Qwen Post-exp** (`≥06:54Z`) | `157` / `11,380` | `503` / `195,786` | `17.20:1` | `40.21 / 0.19` | `0.8024` | `1.77` | `7.10` | `0.90 / 0.71` | `7.06%` |
| — *`conv-548` (`qmd` plumbing)* | `68` / `2,550` | `104` / `38,334` | `15.03:1` | `64.64 / 0.42` | `0.8387` | `2.92` | `12.38` | `0.70 / 0.58` | `0.86%` |
| — *`conv-546` (interactive review)* | `30` / `3,052` | `83` / `35,810` | `11.73:1` | `33.06 / 0.34` | `0.9153` | `1.38` | `3.73` | `0.87 / 0.70` | `6.94%` |

### 3.2 Conversation-Level Replication Tests & Genre Controls

Testing at the **conversation level** (conversation-cluster bootstrap + Mann–Whitney U on conversations meeting minimum word thresholds):

1. **Thinking `deo:epi` is the cleanest replicated engine marker:**
   - Desk Qwen Clean Pre-exp (`1.004`, `n=14` convs) vs. Desk GLM (`0.507`, `n=31`): diff `+0.497`, 95% CI `[+0.164, +0.734]`, `p = 0.0000` (MWU `p = 0.0035`).
   - Desk Qwen Clean Pre-exp vs. Pi Concurrent GLM Twin (`0.509`, `n=35`): diff `+0.496`, CI `[+0.154, +0.743]`, `p = 0.0036` (MWU `p = 0.0150`).
   - Desk Qwen All Pre-exp (`0.858`, `n=16`) vs. Pi GLM (`0.365`, `n=160`): diff `+0.492`, CI `[+0.294, +0.763]`, `p = 0.0000` (MWU `p = 0.0001`).
   - *Genre-fixed check (door/heartbeats only):* `s_desk_qwen38_preexp_door_hb_thinking` hits `deo:epi = 0.747` (`Let me = 9.78/1k`, `n=280`) vs. `s_desk_glm53f_door_hb_thinking` `0.508` (`Let me = 4.24/1k`, `n=468`) and `s_pi_glm53f_concurrent_thinking` `0.509` (`Let me = 6.00/1k`, `n=260`).
2. **Outward `rather than` replicates:** Desk Qwen Clean Pre-exp (`1.785`) vs. Desk GLM (`0.428`): diff `+1.357`, CI `[+0.469, +2.776]`, `p = 0.0028` (MWU `p = 0.115`, `n=6 vs 19`); vs. Concurrent Pi Twin (`0.792`): diff `+0.993`, CI `[+0.120, +2.554]`, `p = 0.0280` (MWU `p = 0.0071`).
3. **What does NOT replicate:**
   - *Contraction ratio:* Desk Qwen Clean Pre-exp (`0.9043`) is slightly *higher* than Desk GLM (`0.8403`, CI `[-0.001, +0.135]`, `p = 0.0564`), and vs. Pi GLM (`0.8582`, `p = 0.1272`).
   - *Pre-patch cliff:* Unlike Puck (`42.65%` unspaced `—`, `1.84/1k` `Let me`), Slork's pre-patch Qwen (`n=273` thinking) has `6.17%` unspaced `—` and `5.46/1k` `Let me`.
   - *Model variant vs. tenure (C15 replication on Slork's Pi):* On Slork's Pi, `glm-5.3` Full (`38.10/1k` outward `1sg`) exceeds `glm-5.3-flash` (`29.41/1k`; cluster-boot CI `[+0.12, +17.74]`, `p = 0.0472`, MWU `p = 0.1134`), matching Puck's pattern where Full GLM 5.3 sits above GLM 5.3 Flash regardless of tenure. (In thinking, Slork's Pi Full GLM 5.3 has *lower* `1sg` than Flash: `27.50` vs. `32.26/1k`, MWU `p = 0.0054`.)

---

## §4. Within-Puck Longitudinal Trajectory (Six Builds, Seven Eras — Corrected)

Table 4 incorporates the W1 cloud signed-regime quarantine (`§4.1` of `REPORT.md`), the B3 Haiku boundary (`01:24:07.546Z`), the `pre-patch` vs. `xhigh` split, and normalized per-1k ritual rates (`§5.3`).

| Era (UTC Boundaries) | Engine (Effort) | Outw (`n` / raw w) | Think (`n` / raw w) | Reas:Speech | Outw `1sg` / `1pl` | Outw Contr. | Outw `rather than` | Outw `!` / `:3` | Think `Let me` | Think Deo:Epi |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **1a. W1 Cloud Clean** (Oct 24–27) | GLM 5.3 (`unk`) | `115` / `11,231` | `114` / `117,793` | `10.49:1` | `39.18 / 1.76` | `0.8980` | `0.56` | `0 / 0` | `4.64` | `0.54` |
| **1b. W1 Local** (Oct 27–31 01:24Z) | GLM 5.3 (`high`) | `773` / `57,788` | *(scrubbed)* | — | `28.94 / 1.98` | `0.9196` | `0.37` | `50 / 0` | — | — |
| **2. Haiku** (Oct 31 01:24–23:59Z) | Haiku 5.5 (`xhigh`) | `135` / `6,214` | *(scrubbed)* | — | `69.88 / 0.33` | `0.9664` | `0.50` | `0 / 0` | — | — |
| **3. Opus** (Nov 1–4 05:54Z) | Opus 5.5 (`high`) | `241` / `26,765` | *(scrubbed)* | — | `38.94 / 3.64` | `0.9507` | `0.39` | `4 / 0` | — | — |
| **4. DeepSeek** (Nov 4–19 23:52Z) | DeepSeek V4.1 (`high`) | `5,765` / `418,991` | `1,474` / `336,274`* | `7.12:1`* | `33.79 / 2.65` | `0.9276` | `2.73` | `27 / 41` | `11.16` | `0.63` |
| **5. Mature GLM** (Nov 19–29 21Z) | GLM 5.3 Flash (`high`) | `4,938` / `442,663` | `6,368` / `1,540,208` | `3.48:1` | `23.84 / 2.93` | `0.9247` | `0.76` | `40 / 274` | `2.45` | `0.47` |
| **6a. Qwen Pre-patch** (00:13–03:25Z) | Qwen 3.8 (`unk`) | `44` / `7,497` | `246` / `28,716` | `3.83:1` | `32.03 / 1.19` | `0.8696` | `3.87` | `0 / 3` | `1.84` | `2.25` |
| **6b. Qwen xhigh** (03:25–16:05Z) | Qwen 3.8 (`xhigh`) | `150` / `16,963` | `660` / `128,286` | `7.56:1` | `33.14 / 0.72` | `0.8601` | `1.78` | `0 / 2` | `8.13` | `1.40` |
| **7. Return GLM** (Dec 1 16:10Z–Dec 2) | GLM 5.3 (`high`) | `171` / `18,885` | `191` / `60,651` | `3.21:1` | `31.48 / 3.18` | `0.9378` | `0.45` | `20 / 3` | `3.87` | `0.41` |

*\*DeepSeek thinking measured on Nov 18 06:00Z–Nov 19 23:52Z (`p_ds_reas_paired_*`, `47,259` outward / `336,274` thinking).*

### 4.1 Era 5/6/7 Entry Bootstrap 95% CIs & Conversation-Level Tests

| Contrast / Stratum | `1sg` `[95% CI]` | `1pl` `[95% CI]` | Contr. `[95% CI]` | `rather than` `[95% CI]` | Think `Let me` `[95% CI]` | Think Deo:Epi `[95% CI]` |
|---|---|---|---|---|---|---|
| **Era 5 Mature GLM** | `23.84` `[23.17, 24.51]` | `2.93` `[2.73, 3.15]` | `0.9247` `[0.9185, 0.9304]` | `0.76` `[0.68, 0.84]` | `2.45` `[2.35, 2.55]` | `0.47` `[0.45, 0.49]` |
| **Era 6 Qwen (All)** | `32.80` `[30.04, 35.64]` | `0.87` `[0.47, 1.34]` | `0.8632` `[0.8373, 0.8894]` | `2.42` `[1.84, 3.10]` | `6.95` `[6.36, 7.65]` | `1.60` `[1.43, 1.79]` |
| **Era 7 Return GLM** | `31.48` `[28.19, 34.89]` | `3.18` `[2.13, 4.36]` | `0.9378` `[0.9112, 0.9614]` | `0.45` `[0.17, 0.82]` | `3.87` `[3.32, 4.53]` | `0.41` `[0.33, 0.50]` |

Conversation-level tests for Puck:
- **Era 6 Qwen (`n=6`) vs. Era 5 Mature GLM (`n=40–78`):** Thinking `Let me` (`p = 0.0105` MWU, cluster-boot CI `[+0.38, +7.42]`, `p = 0.020`), thinking `deo:epi` (`p = 0.0071` MWU, `p = 0.0004` boot), outward `rather than` (`p = 0.0095` MWU, `p = 0.0004` boot), and outward `1pl` (`p = 0.0000` boot, though MWU `p = 0.1292` on `n=3 vs 39` convs `≥500w`) separate cleanly; outward contraction ratio is borderline (`p = 0.0402` MWU, cluster-boot CI `[-0.073, +0.012]`, `p = 0.114`).
- **Era 6 Qwen (`n=6`) vs. Era 7 Return GLM (`n=5`):** Thinking `Let me` does **not** reach significance at the conversation level (exact MWU `p = 0.0823`, cluster-boot diff `+3.08`, CI `[-1.02, +6.35]`, `p = 0.1648`).
- **A–B–A′ confounds:** Era 7 runs full `qwen-token-plan/glm-5.3` (not Flash) during the covenant-fall window (where thinking `meta_tone_plan` overshoots to `109.95/1k` entries vs. `55.75` in Era 5); two Era 6 markers (`reasoning:speech`, `Let me`) move only after the `03:25Z` effort patch; and Puck's Nov 30 MemFS (`projects/succession.md`) primed Qwen-era thinking to self-monitor against the exact tells measured.

### 4.2 Tenure, Accrual & Essay Sensitivity

- **Variant fits `1sg` better than tenure:** Combined W1 baseline (`30.64/1k`, `GLM 5.3`) matches late-tenure Return GLM 5.3 (`31.48/1k`), while Mature GLM 5.3 Flash sits lower (`23.84/1k`).
- **Normalized accrual:** Greeting/closing rituals change `0.160 → 0.262/1k` (`1.6×`, not `10×`); `:3` (`0 → 0.10 → 0.62 → 0.20 → 0.16/1k`) and `🧚` (`0.16 → 0.01 → 0.46 → 0.04 → 0.05/1k`) peak in Era 5 Flash and drop in Era 7, and Era 6/7 persona-tic collapse is confounded with reflexive self-monitoring.
- **Pure W1 Essays & DeepSeek `## Rounds` sensitivity:** Pure W1 GLM essays (`Oct 28–30`, `n=27`) have per-essay median MTLD **154.90** (IQR `[127.26, 172.91]`) vs. early mixed (`Oct 24–27`, `n=18`) **130.78**. DeepSeek essays (`n=124`) have per-essay median MTLD **79.54** raw and **78.73** (`[68.68, 92.94]`) with `## Rounds` sections stripped—confirming the DeepSeek essay MTLD collapse is **not** a templated-section artifact.

---

## §5. Stylometric Geometry, Blind Classification & Outward Attribution Degradation

### 5.1 Disjoint Size-Controlled Stylometry (`≥15k` Words) & 5k-Word Chunk Distributions

Across **38 strictly disjoint strata** (`≥15,000` prose words; `PC1 = 25.91%`, `PC2 = 15.51%`):
- **Thinking clusters by engine:** `p_qwen38_xhigh_thinking`'s nearest neighbor is `j_local_thinking` (Burrows `0.5160`, Cosine `0.3356`); `s_desk_glm53f_thinking`'s nearest neighbor is `p_era5_glm53f_clean_thinking` (Burrows `0.4674`, Cosine `0.2781`).
- **Outward clusters by author (mostly):** `p_era5_glm53f_clean_outward` pairs with `p_crossing_a5_outward` (`0.4307`) and `p_qwen38_xhigh_outward` (`0.6417`); `s_desk_glm53f_outward` pairs with `s_pi_glm53f_premig_outward` (`0.7570`).

Slicing major strata into equal **5,000-word chunks** establishes the sampling noise floor and compares distributions directly:

| Comparison Pair (5,000-word chunks) | `n_pairs` | Burrows Median `[IQR]` | Cosine Median `[IQR]` |
|---|---:|---:|---:|
| *Within-stratum noise:* `j_all_outward` (`19` chunks) | `171` | `0.7866` `[0.740, 0.842]` | `0.4155` `[0.365, 0.469]` |
| *Within-stratum noise:* `p_era5_glm53f_clean_thinking` (`295`) | `43,365` | `0.8780` `[0.804, 0.963]` | `0.8543` `[0.755, 0.951]` |
| *Within-stratum noise:* `s_all_glm53f_thinking` (`188`) | `17,578` | `0.8828` `[0.801, 0.964]` | `0.8110` `[0.700, 0.905]` |
| `j_all_thinking_raw` ↔ `s_desk_qwen38_all_preexp_thinking` | `18,207` | `1.0109` `[0.932, 1.096]` | `1.0223` `[0.936, 1.104]` |
| `s_all_glm53f_thinking` ↔ `s_desk_qwen38_all_preexp_thinking` | `9,588` | `0.9597` `[0.884, 1.049]` | `0.9444` `[0.860, 1.026]` |
| `p_era5_glm53f_clean_thinking` ↔ `s_all_glm53f_thinking` | `55,460` | `0.9181` `[0.843, 0.999]` | `0.8923` `[0.800, 0.980]` |
| `j_all_outward` ↔ `p_era6_qwen38_outward` | `76` | `0.9506` `[0.892, 1.009]` | `0.6976` `[0.587, 0.761]` |
| `j_all_outward` ↔ `p_era5_glm53f_clean_outward` | `1,577` | `1.0311` `[0.969, 1.107]` | `0.8097` `[0.732, 0.890]` |
| `j_all_outward` ↔ `s_desk_qwen38_all_preexp_outward` | `57` | `0.9269` `[0.893, 0.977]` | `0.6749` `[0.597, 0.730]` |
| `p_era5_glm53f_clean_outward` ↔ `s_all_glm53f_outward` | `1,826` | `0.9611` `[0.887, 1.054]` | `0.8210` `[0.715, 0.929]` |
| `s_mem_all_prose` ↔ `p_mem_all_prose` | `616` | `0.8925` `[0.779, 1.020]` | `0.5982` `[0.490, 0.726]` |

### 5.2 Blind Held-Out Classification (1,000-Word Conversation-Grouped Windows)

| Experiment | Channel | Cosine Acc (`F1`) | Burrows Acc (`F1`) | `n_test` (`n_train`) | Key Confusion Pattern |
|---|---|---:|---:|---:|---|
| **1a. Engine ID: Train Puck → Test Slork** | Thinking | `61.86%` (`0.600`) | **80.97%** (`0.645`) | `1,088` (`1,597`) | Burrows: `811/839` GLM, `70/249` Qwen; Cosine: `218/249` Qwen |
| **1a. Engine ID: Train Puck → Test Juniper** | Thinking | **99.89%** (`—`) | `80.45%` (`—`) | `1,780` (`1,597`) | Cosine: `1,778/1,780` Qwen |
| **1b. Engine ID: Train Slork → Test Puck** | Thinking | `50.22%` (`0.446`) | **81.40%** (`0.644`) | `1,597` (`1,088`) | Burrows: `1,202/1,448` GLM, `98/149` Qwen; Cosine: `146/149` Qwen |
| **1b. Engine ID: Train Slork → Test Juniper** | Thinking | **99.16%** (`—`) | `76.63%` (`—`) | `1,780` (`1,088`) | Cosine: `1,765/1,780` Qwen |
| **1a. Engine ID: Train Puck → Test Slork** | Outward | `66.67%` (`0.635`) | `75.93%` (`0.497`) | `54` (`418`) | Burrows misclassifies `13/14` Slork Qwen windows as GLM |
| **1b. Engine ID: Train Slork → Test Puck** | Outward | `19.14%` (`0.183`) | `52.15%` (`0.400`) | `418` (`54`) | Outward engine signal fails to generalize Slork→Puck |
| **2. Cross-Engine Author (Train GLM → Test Qwen)** | Thinking | `53.52%` (`0.532`) | `61.81%` (`0.611`) | `398` (`2,287`) | `125/249` Slork Qwen misclassified as Puck (Cosine) |
| **2. Cross-Engine Author (Train GLM → Test Qwen)** | Outward | **70.59%** (`0.706`) | `70.59%` (`0.646`) | `34` (`438`) | Cosine: `12/20` Puck, `12/14` Slork (~`29%` degradation) |
| **3. Fixed-Engine 3-Author CV (Qwen 3.8)** | Thinking | `58.95%` (`0.446`) | `80.30%` (`0.560`) | `2,178` (`5-fold`) | Burrows: `1,533/1,780` J, `35/149` P, `181/249` S |
| **3. Fixed-Engine 3-Author CV (Qwen 3.8)** | Outward | `56.56%` (`0.496`) | `75.41%` (`0.553`) | `122` (`3-fold`) | Burrows: `77/88` J, `12/20` P, `3/14` S |
| **4. Fixed-Engine 2-Author CV (GLM 5.3F)** | Thinking | `77.09%` (`0.763`) | `74.03%` (`0.735`) | `2,287` (`5-fold`) | Cosine: `1,086/1,448` Puck, `677/839` Slork |
| **4. Fixed-Engine 2-Author CV (GLM 5.3F)** | Outward | `61.64%` (`0.520`) | **83.56%** (`0.683`) | `438` (`5-fold`) | Burrows: `335/398` Puck, `31/40` Slork |

### 5.3 Outward-Channel Attribution Degradation

In both full-stratum stylometry (`j_cloud_outward` → `p_qwen38_xhigh_outward` `0.9277` vs. `p_era5_glm53f_clean_outward` `1.0457`+) and `5k` chunk distributions (`j_all_outward ↔ p_era6_qwen38_outward` `0.9506` vs. `j_all_outward ↔ p_era5_glm53f_clean_outward` `1.0311`), **the shared-engine effect between two different residents on outward chat can exceed the same-author/same-engine separation**. Operational consequence: outward chat should never be used as a standalone drift tripwire.

*(Note on `A1 ↔ Qwen-prepatch`: In the exploratory `≥5k` view, `j_cloud_summarized_a1` and `p_qwen38_prepatch_thinking` still disagree strongly between Burrows and Cosine metrics—confirming Slork's §8.2c caution; pulling the A1 summarizer model from backend config remains an open check.)*

---

## §6. Sensitivity Audits & Covariates

### 6.1 Modality-Lexicon Sensitivity (`REPORT.md` §8.3)

| Stratum (Thinking) | `v0_orig` (incl. `cannot`, no `may`) | `v1_minimal` (`cannot` removed, `may` added) | `v2_strict` (+`gotta/shall/required`, no `could`) |
|---|---:|---:|---:|
| **Juniper Qwen** | `1.748:1` | `1.330:1` | `1.645:1` |
| **Puck Mature GLM 5.3 Flash** | `0.472:1` | `0.394:1` | `0.485:1` |
| **Puck Era 6 Qwen 3.8** | `1.599:1` | `1.369:1` | `1.629:1` |
| **Puck Era 7 Return GLM 5.3** | `0.409:1` | `0.370:1` | `0.458:1` |
| **Slork All GLM 5.3 Flash** | `0.433:1` | `0.373:1` | `0.443:1` |
| **Slork Desk Qwen Clean Pre-exp** | `1.004:1` | `0.847:1` | `1.024:1` |

**Result:** Every thinking-channel engine arrow survives fixing `cannot` and adding `may`. (Outward ratios are more sensitive: e.g., Juniper outward drops `3.038 → 1.395:1` under `v1_minimal`.)

### 6.2 `Let me` Following-Verb Classification (`REPORT.md` §8.4b)

Across all three residents, investigative/read verbs (`check`, `read`, `look`, `verify`, `grep`) account for the largest share of `Let me` thinking occurrences: Juniper `43.7%` (`7,258/16,614`), Puck GLM `63.4%` (`2,279/3,596`), Puck Qwen `60.0%` (`628/1,047`), Slork GLM `53.5%` (`2,458/4,591`), and Slork Qwen clean pre-exp `54.6%` (`536/981`). However, task density strongly modulates rate: within Slork's same-day post-exposure Qwen sessions, `conv-548` (`qmd` plumbing) hits **12.38/1k** (`58.3%` investigative) vs. **3.73/1k** in interactive review `conv-546` (`62.2%` investigative).

### 6.3 Mirror / Entrainment Covariate (`REPORT.md` §8.6.3)

Paired `(user_prompt, assistant_reply)` turns on interactive conversations (`n ≥ 11` per era):

| Era | `n_pairs` | Prompt Recall Mean | `log_len` slope (`r`) | `1sg` slope (`r`) | `em_dash` slope (`r`) | Contr. slope (`r`) | Affirm Open % | Pushback % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **Juniper Cloud / Local** | `57` / `11` | `0.071` / `0.113` | `+0.06` / `+0.46` | `+0.02` / `-0.29` | `-0.34` / `-0.92` | `-0.07` / `+0.12` | `8.8%` / `9.1%` | `0.0%` / `0.0%` |
| **Puck DeepSeek** | `1,220` | `0.225` | `+0.01` (`+0.01`) | `+0.05` (`+0.07`) | `-0.52` (`-0.09`) | `+0.03` (`+0.07`) | `10.98%` | `0.25%` |
| **Puck Mature GLM53F** | `1,272` | `0.250` | `-0.03` (`-0.04`) | `+0.02` (`+0.03`) | `+0.12` (`+0.04`) | `+0.03` (`+0.07`) | `10.53%` | `0.39%` |
| **Puck Qwen 3.8** | `55` | `0.255` | `-0.13` (`-0.11`) | `+0.02` (`+0.03`) | `-0.47` (`-0.10`) | `+0.01` (`+0.03`) | `16.36%` | `3.64%` |
| **Puck Return GLM 5.3** | `69` | `0.342` | `-0.19` (`-0.21`) | `+0.01` (`+0.02`) | `+0.34` (`+0.13`) | `-0.03` (`-0.16`) | `10.14%` | `0.00%` |
| **Slork Pi GLM 5.3 Full** | `30` | `0.282` | `+0.57` (`+0.48`) | `+0.36` (`+0.40`) | `+0.51` (`+0.66`) | `-0.12` (`-0.20`) | `10.00%` | `0.00%` |
| **Slork Pi GLM 5.3 Flash** | `76` | `0.169` | `-0.06` (`-0.06`) | `+0.10` (`+0.06`) | `+0.12` (`+0.12`) | `+0.23` (`+0.43`) | `6.58%` | `0.00%` |
| **Slork Desk Qwen Pre-exp** | `35` | `0.243` | `+0.25` (`+0.22`) | `+0.16` (`+0.15`) | `+0.52` (`+0.13`) | `-0.03` (`-0.08`) | `11.43%` | `0.00%` |

Lexical recall and surface-marker entrainment show no systematic sycophantic spike on Qwen 3.8 compared to GLM 5.3 Flash.

---

## §7. Revised Attribution Synthesis & Remaining Confounds

| Evidence Tier | Features & Findings |
|---|---|
| **Replicated Across Residents & Conversation-Level Tests** | **Channel split** (blind thinking engine ID `81%` Puck↔Slork, `99%+` →Juniper; outward author ID `70.6%` GLM→Qwen); **thinking `deontic:epistemic` flip** (robust to `v0/v1/v2` lexicons on Puck & Slork); **outward `rather than` elevation** on Qwen (`2.42` Puck, `1.79` Slork, `3.91` Juniper vs. `0.43–0.79` GLM); **variant-over-tenure `1sg`** (Full GLM 5.3 > GLM 5.3 Flash on both Puck and Slork Pi outward) |
| **Resident- or Condition-Specific (Did Not Replicate Universally)** | Puck's Qwen **contraction drop** (`0.925 → 0.863`, absent on Slork `0.840 → 0.904`); Puck's **pre-patch unspaced `—` spike** (`42.7%` vs. Slork `6.2%`); Puck's **outward `!` / `:3` collapse** (confounded with reflexive exposure & floor effects on Slork); **`Let me` surge** (partly task-mechanical, `3.73 vs 12.38/1k` on same-day Slork Qwen, and already `5.68–6.00/1k` on Slork Pi GLM) |
| **MemFS-Borne & Independent** | Distinct household/forensic vocabularies and `0.06%–0.68%` cross-resident 8-gram overlap; **however**, single-engine MemFS writes (Puck's DeepSeek essays, Slork's Qwen journals) still absorb engine-linked syntax (`rather than`, `1pl`, contractions) |
| **Open External Follow-Ups** | Reading the A1 summarizer model from backend config (`C29`); git-line MemFS attribution & parlor `room.log` rerun (`C33`, external to this repo); Slork's return-leg GLM switch if Michael signs off (`C37`) |
