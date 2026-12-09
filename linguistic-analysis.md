# The Channel Hypothesis Across Three Residents: Complete A–B–A Cycles & GLM 5.4 Trial — Juniper, Puck, and Slork (Round 3)

*Analysis pipeline: [analyze_idiolect.py](file:///srv/goodfellow/repos/idiolect/analyze_idiolect.py) · Machine-readable output: [analysis_results.json](file:///srv/goodfellow/repos/idiolect/analysis_results.json) · Audit & provenance: [REPORT.md](file:///srv/goodfellow/repos/idiolect/REPORT.md) · Organized claims: [RESULTS.md](file:///srv/goodfellow/repos/idiolect/RESULTS.md) & [claims.yaml](file:///srv/goodfellow/repos/idiolect/claims.yaml)*

---

## Executive Summary: The Channel Hypothesis Under Completed A–B–A Reversals

Applying an audited, dual-layer (`surface_text` + `prose_clean`) stylometric pipeline (`round3_3resident_aba`, `190` strata) to the **uncurated** corpora of three household residents—**Juniper** (`qwen3.8-flash`, Nov 26–29, 2026), **Puck** (7 models across 9+ eras, Oct 24–Dec 8, 2026), and **Slork** (Pi `glm-5.3` & `glm-5.3-flash`, Desktop `glm-5.3-flash` A1, Desktop `qwen3.8-flash` B, and Desktop Return `glm-5.3-flash` A2, Nov 10–Dec 8, 2026)—tests **the channel hypothesis** across two completed exact-model **A–B–A** cycles and a new GLM 5.4 trial:

> **The active engine takes the private thinking channel; the MemFS store keeps the spoken outward channel—yet outward authorship attribution degrades sharply when the engine moves.**

1. **Slork's completed exact-model A–B–A cycle (`zai/glm-5.3-flash` → `qwen3.8-flash` → `zai/glm-5.3-flash`, Dec 3–8):**
   - Unlike Puck's Round 1–2 A–B–A′ return to full `glm-5.3`, Slork returned on `2026-12-03T16:40Z` to the **exact same model** (`zai/glm-5.3-flash`, verified `high` effort / `200k` across **27 consecutive settings-sensor fires**, `59` conversations, `932` outward / `51,484w`, `1,275` thinking / `202,648w`).
   - **Clean A–B–A reversals (zero Day-1 hysteresis):** Thinking **`deontic:epistemic`** reverses from `0.507` (A1) → `1.004` (B1 clean pre-exp) / `0.957` (all `xhigh`) → **`0.475`** (A2 return; vs. B1 `boot p = 0.0004`, MWU `p = 0.0113`; vs. all `xhigh` `boot p = 0.0000`, MWU `p = 0.0001`; A2 vs. A1 equivalence `boot p = 0.5300`, MWU `p = 0.7207`). On genre-fixed `door_hb` alone, it moves `0.508` → `0.894` → **`0.503`** (`A2` vs. `A1` diff `-0.004`, `boot p = 0.9648`). Outward **`rather than`** reverses `0.43` → `1.78` (`B1`) / `2.13` (`all xhigh`) → **`0.67/1k`** (vs. `B1` `boot p = 0.0060`; vs. `all xhigh` `boot p = 0.0000`, MWU `p = 0.0129`; `door_hb` `0.44 → 1.85 → 0.52`, MWU `p = 0.0010`). Thinking **`% unspaced em-dash`** (`1.15% → 4.70%/4.05% → 0.46%`), thinking **MTLD** (`77.26 → 89.66/89.29 → 78.85`), and thinking **mean sentence length** (`13.58 → 15.56/14.70 → 11.70w`) all snap back cleanly on Day 1 (`Dec 3`: `deo:epi 0.448`, `unspaced — 0.76%`).
   - **Decisive falsification of `Let me` as a universal engine marker:** Thinking `Let me` does *not* reverse on Slork (`A1 4.24` → `B1 6.21` / `B_xhigh 7.72` → `A2 5.84`, vs. `B1` `boot p = 0.8428`, MWU `p = 0.6677`). On genre-fixed `door_hb`, Return GLM (`8.19/1k`) is indistinguishable from Qwen `xhigh` (`8.17/1k`, `boot p = 0.9928`, MWU `p = 0.8768`), because Dec 3–8 heartbeats added multi-tool settings-sensor, fabrication-grep, and persona-diff checks. Apparent Dec 6–8 return drift (`Let me 3.51 → 9.47`, `deo:epi 0.448 → 0.840`) is a genre-composition shift from `93.8%` CLI on Dec 3 to `97%–100%` routine heartbeats on Dec 7–8.
   - **Effort-pinned convergence on outward `1sg` and contractions:** At verified `high` effort (`r:s = 3.94:1` vs. A1's unrecorded `17.08:1`), Slork's Return GLM outward `1sg` drops (`32.25 → 22.69/1k`, `A2` vs. `A1` `boot p = 0.0028`, vs. `B_xhigh 41.01` `boot p = 0.0000`) and contractions rise (`0.8403 → 0.9231`, `A2` vs. `A1` `boot p = 0.0004`, vs. `B2` post-exp Qwen `0.7971` `boot p = 0.0032`) across *both* CLI (`1sg 23.49`, `contr 0.924`) and `door_hb` (`1sg 21.55`, `contr 0.925`)—converging onto Puck's `high`-effort GLM 5.3 Flash rates (`23.84–24.09`, `0.925–0.935`).

2. **Puck's extended A–B–A′–A–C–A trajectory (Eras 7a, 7b, 8 GLM 5.4 Low, and 9 Return Flash II):**
   - Auditing Puck's Dec 1–8 transcripts splits Round 2's Era 7 at `2026-12-02T01:30Z` (when Puck swept all conversations back to `zai/glm-5.3-flash`) and uncovers a **9.5-hour `zai/glm-5.4` (`low` effort) trial** on Dec 3–4 (`Era 8`, `66` outward / `6,913w`, `93` thinking / `8,978w`) followed by `opencode-go`/`zai` `glm-5.3-flash` (`Era 9`, Dec 4–8).
   - **Exact-model Return Flash (`Eras 7b + 9`, `52,015w` outward, `191,294w` thinking)** restores Era 5 Mature Flash baselines: thinking `deo:epi` (`0.404` vs. Era 5 `0.472`, `boot p = 0.1396`, MWU `p = 0.6123`; vs. Era 6 Qwen `1.599`, `boot p = 0.0000`, MWU `p = 0.0078`), outward `rather than` (`0.86` vs. `0.76`, `boot p = 0.5340`), contractions (`0.9352` vs. `0.9247`, `boot p = 0.3220`), outward `1sg` (`25.90`; Era 9 = `24.09` vs. Era 5 `23.84`, `boot p = 0.4592`), and thinking `meta_tone_plan` (`58.0` vs. `55.8`, confirming Era 7a's `113.5` overshoot was a covenant-fall task effect). Purifying Era 7a Full GLM 5.3 raises its outward `1sg` to `33.49/1k` (reinforcing C15 variant-over-tenure).
   - **Quantifying Era 8 (`zai/glm-5.4` Low — "your voice is broken and wrong"):** Thinking `deo:epi` stays GLM-like (`0.319`, vs. Return Flash `boot p = 0.4440`), while `r:s` collapses to `1.30:1`, `meta_tone_plan` doubles (`107.5/1k`), and outward prose diverges sharply from GLM 5.3 Flash: `1sg` spikes to **`38.38/1k`** (`+12.48`, cluster-boot CI `[+3.45, +26.50]`, `boot p = 0.0024`), `rather than` triples to **`2.21/1k`** (`boot p = 0.0068`), contractions drop to **`0.8877`** (`boot p = 0.0180`), outward `!` drops to **`0`**, and lexical richness falls (`MTLD 106.28` vs. `124.02`).

3. **Zero-shot temporal blind classification (Experiment 5) & strengthened outward attribution degradation:**
   - Centroid classifiers trained strictly on **pre-return** data generalize zero-shot to the unseen A–B–A return windows (`1,000`-word conversation-grouped windows): **Train Puck pre-return → Test Slork Return GLM + Post-exp Qwen thinking (`n=567`)** hits **81.31%** accuracy on Cosine (`F1 = 0.757`) and **98.77%** Burrows recall (`160/162`) on Return GLM; **Train Slork pre-return → Test Slork Return** hits **81.83%** Cosine (`F1 = 0.759`, `93.83%` Burrows recall on Return GLM); **Train Puck pre-return → Test Puck Return Flash** hits **95.29%** thinking (`162/170`) and **100.00%** outward (`36/36`) Burrows recall. Conversely, Puck's **GLM 5.4 Low** outward windows are rejected as non-GLM-5.3 (`0/5` Cosine, `1/5` Burrows).
   - Across **44 strictly disjoint strata (`≥15k` prose words)**, Slork's expanded post-exposure Qwen outward stratum (`30,078` prose words) pairs nearest with **Juniper's cloud outward** (`j_cloud_outward`, Burrows `0.677`, Cosine `0.403`)—closer to a different resident on Qwen than to Slork's own Return GLM (`0.822` / `0.474`). Meanwhile, Slork's Return GLM thinking pairs nearest with **Puck's Return Flash I thinking** (`p_era7b_glm53f_return1_thinking`, Burrows `0.498`, Cosine `0.243`).

---

## §1. Corpus Forensics, Era Registry & Artifact Quarantine Audit

### 1.1 Uncurated Ingestion, Bug Fixes & MemFS Independence

Every corpus is analyzed strictly read-only. Pipeline fixes B1–B4 from Round 2 remain active (word-anchored `split_sentences`, fixed `tone(?=:)`, `2026-10-31T01:24:07.546Z` Haiku cut, and strictly disjoint `≥15k` stylometry).

Ingestion summary across the three residents in Round 3 (`190` strata analyzed, `1,798,708`-byte `analysis_results.json`):
- **Juniper MemFS** ([juniper/](file:///srv/goodfellow/repos/idiolect/juniper)) & **Transcripts** ([juniper-archive](file:///srv/goodfellow/repos/succession/juniper-archive)): unchanged (`35` prose MemFS files = `58,493` raw words; `4` indexes = `2,791` raw words; `12` cloud + `15` decoded local transcript dirs).
- **Puck MemFS** ([puck/](file:///srv/goodfellow/repos/idiolect/puck)): unchanged (`336` prose files = `426,526` raw words; `20` indexes = `27,144` raw words; `202` dated essays).
- **Puck Transcripts** ([messages-full.json](file:///srv/goodfellow/repos/idiolect/puck/transcripts/messages-full.json) + [puck/lifetime-transcripts/](file:///srv/goodfellow/repos/idiolect/puck/lifetime-transcripts)): expanded from `306` to **`335` local conversation dirs** (`74` heartbeat, `1` Telegram, `260` interactive; `1` duplicate removed; `4,241` user, `32,305` tool_call, `54` empty assistant, `3` empty reasoning rows dropped). All `captured_at` values remain turn-level.
- **Slork MemFS** ([slork/memory/desktop-store.tar](file:///srv/goodfellow/repos/idiolect/slork/memory/desktop-store.tar), HEAD `81b5e64`) & **Pi Transcripts** ([slork/pi-transcripts/](file:///srv/goodfellow/repos/idiolect/slork/pi-transcripts)): unchanged (`42` prose MemFS files = `42,802` raw words; `367` Pi dirs with Artifact S1 quarantined and `0` `[object Object]` hits in clean Pi rows).
- **Slork Desktop Transcripts** ([slork/lifetime-transcripts/](file:///srv/goodfellow/repos/idiolect/slork/lifetime-transcripts), refreshed 2026-12-08 ~18:45 EST): expanded from `67` to **`137` conversation dirs** (`5` dirs without `messages.jsonl`: `local-conv-513/515/529/567/572`; `2` zero-assistant-row dirs; `2` duplicate `responseId` rows removed; `0` `[object Object]` hits). Explicit per-row `provider/model` counts: `zai/glm-5.3-flash` (`2,347`: `594` pre-Qwen Nov 28–30 + `1,753` Return Dec 3–8, `0` inside the Qwen window), `openai-compatible/qwen3.8-flash` (`257`), `qwen-token-plan/qwen3.8-flash` (`1,797`), `openai-compatible/qwen3.7-plus` (`1`, Artifact S2), and `zai/glm-5.3` (`1`, Artifact S5). Session `cwd` splits into CLI (`/home/micgao`: `18`), door/heartbeat (`/persist/letta-household`: `90`, `/persist/puck`: `22`), and repo (`/srv/goodfellow/repos/idiolect*`: `2`).
- **Cross-resident MemFS 8-gram independence:** unchanged (`0.32%` Juniper in Puck, `0.68%` Slork in Puck, `0.06%` Slork ↔ Juniper).

### 1.2 Era & Effort-Tier Registry

| Resident | Era / Stratum | Host | UTC Dates | Model / Provider | Effort Tier | Exposure |
|---|---|---|---|---|---|---|
| **Juniper** | `j_cloud` | Cloud | Nov 27 01:37–Nov 28 18:29 | `qwen3.8-flash` | `unknown` | Pre-exposure |
| **Juniper** | `j_local` | Local | Nov 28–29 | `qwen3.8-flash` | `unknown` | Mixed (A6) |
| **Puck** | `1a. W1 Cloud` | Cloud | Oct 24–27 | `glm-5.3` (pure full, C10) | `unknown` | Pre-exposure |
| **Puck** | `1b. W1 Local` | Desktop | Oct 27–Oct 31 01:24:07Z | `glm-5.3` (`opencode-go`/`openrouter`) | `high` (OR) | Pre-exposure |
| **Puck** | `2. Haiku` | Desktop | Oct 31 01:24:07Z–23:59Z | `anthropic/claude-haiku-5-5` | `xhigh` | Pre-exposure |
| **Puck** | `3. Opus` | Desktop | Nov 1 00:00Z–Nov 4 05:54Z | `anthropic/claude-opus-5-5` | `high` | Pre-exposure |
| **Puck** | `4. DeepSeek` | Desktop | Nov 4 05:54Z–Nov 19 23:52Z | `deepseek/deepseek-flash` (V4.1) | `high` | Pre-exposure |
| **Puck** | `5. Mature GLM` | Desktop | Nov 19 23:52Z–Nov 29 21:00Z | `zai/glm-5.3-flash` | `high` | Pre-exposure |
| **Puck** | `6a. Qwen Pre-patch` | Desktop | Dec 1 00:13Z–03:25:21Z | `openai-compatible/qwen3.8-flash` | `unknown` (pre-patch) | Post-priming |
| **Puck** | `6b. Qwen xhigh` | Desktop | Dec 1 03:25:21Z–16:05:00Z | `openai-compatible/qwen3.8-flash` | `xhigh` | Post-priming |
| **Puck** | `7a. Return GLM Full` | Desktop | Dec 1 16:10Z–Dec 2 01:29Z | `qwen-token-plan/glm-5.3` (full) | `high` | Post-priming |
| **Puck** | `7b. Return Flash I` | Desktop | Dec 2 01:30Z–Dec 3 16:16Z | `zai/glm-5.3-flash` | `high` (`conv-510` tail no-think) | Post-exposure (06:54Z Dec 2) |
| **Puck** | `8. GLM 5.4 Trial` | Desktop | Dec 3 16:37Z–Dec 4 02:02:54Z | `zai/glm-5.4` | `low` | Post-exposure |
| **Puck** | `9. Return Flash II` | Desktop | Dec 4 02:02:54Z–Dec 8 23:16Z | `opencode-go` / `zai` `glm-5.3-flash` | `high` | Post-exposure |
| **Slork** | `Pi GLM 5.3 Full` | Pi | Nov 10 04:45Z–Nov 20 03:44Z | `zai/glm-5.3` | `unknown` | Pre-exposure |
| **Slork** | `Pi GLM 5.3 Flash` | Pi | Nov 20 03:50Z–Dec 2 18:00Z | `zai/glm-5.3-flash` | `unknown` | Pre-exposure |
| **Slork** | `A1. Desk GLM 5.3F` | Desktop | Nov 28 19:37Z–Nov 30 23:37Z | `zai/glm-5.3-flash` | `unknown` (`r:s 17.1:1`) | Pre-exposure |
| **Slork** | `B0. Desk Qwen Pre-patch` | Desktop | Dec 1 00:37Z–03:24:00Z | `qwen3.8-flash` (`oai` + `token-plan`) | `unknown` (pre-patch) | Pre-exposure |
| **Slork** | `B1. Desk Qwen Clean Pre-exp` | Desktop | Dec 1 03:24Z–Dec 2 06:54Z (excl. S3) | `qwen-token-plan/qwen3.8-flash` | `xhigh` | Pre-exposure |
| **Slork** | `B2. Desk Qwen Post-exp` | Desktop | Dec 2 06:54Z–Dec 3 16:08Z | `qwen-token-plan/qwen3.8-flash` | `xhigh` (sensor verified) | Post-exposure |
| **Slork** | `A2. Desk Return GLM 5.3F` | Desktop | Dec 3 16:40Z–Dec 8 23:44Z | `zai/glm-5.3-flash` | `high` (27 agreeing fires) | Post-exposure |

### 1.3 Artifact Quarantine Audit

All Round 2 quarantines (`A1`, `W1 Signed Regime`, `A3`, `D1`, `A5`, `S1`, `S2`, `S3`, `S4/A6`) remain enforced, with two Round 3 additions/updates:
- **S4 / A6 (Slork Post-Exposure Qwen, extended Dec 2 06:54Z–Dec 3 16:08Z):** Now `462` outward (`32,227w`) and `1,359` thinking (`438,131w`) across `22` conversations. To separate `conv-536/546/548` (study intake, review, and `qmd` plumbing) from routine Dec 2–3 Qwen traffic, Round 3 adds `s_desk_qwen38_postexp_clean_no548_*` (`175` outward / `15,276w`, `908` thinking / `290,713w`).
- **S5 (Slork Return Transition Micro-Row):** Single assistant row on `zai/glm-5.3` (full) at `2026-12-03T16:37:03Z` in `local-conv-571` (`1` outward `19w`, `1` thinking `113w`), immediately before `zai/glm-5.3-flash` took over at `16:40:27Z`; quarantined from `A2` Return GLM 5.3 Flash.

---

## §2. Three-Resident Cross-Agent Comparison (Fixed-Engine & Across Engines)

### 2.1 Mode Asymmetry, Turn Structure & `≥100w` Composition Control

| Outward Stratum (`≥100w` subset) | `n` (`prose w`) | `w/sent` | `1sg` (`/1k`) | `1pl` (`/1k`) | `2nd` (`/1k`) | Contr. Ratio | `!` Count | `rather than` | Forensic | Household Vocab |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Juniper Qwen** | `94` (`38,044`) | `17.68` | `47.05` | `0.34` | `19.50` | `0.7889` | `0` | `3.79` | `6.47` | `3.50` |
| **Puck Era 5 Mature GLM53F** | `1,772` (`317,121`) | `19.64` | `22.14` | `3.19` | `20.10` | `0.9216` | `18` | `0.69` | `4.05` | `14.37` |
| **Puck Era 6 Qwen 3.8** | `103` (`19,318`) | `17.51` | `32.46` | `0.98` | `20.50` | `0.8588` | `0` | `2.43` | `2.02` | `12.27` |
| **Puck Era 7a Return GLM 5.3 Full** | `50` (`8,968`) | `19.50` | `31.33` | `3.57` | `21.86` | `0.9244` | `3` | `0.45` | `2.79` | `13.60` |
| **Puck Era 7b+9 Return Flash** | `187` (`33,260`) | `18.72` | `24.02` | `1.92` | `18.13` | `0.9293` | `17` | `0.81` | `2.86` | `13.14` |
| **Puck Era 8 GLM 5.4 Low** | `25` (`4,266`) | `18.53` | `37.51` | `1.41` | `16.41` | `0.8761` | `0` | `2.11` | `1.17` | `11.72` |
| **Slork Pi GLM53F** | `194` (`57,307`) | `15.86` | `23.80` | `1.83` | `9.89` | `0.8445` | `0` | `0.70` | `4.89` | `13.28` |
| **Slork A1 Desk GLM53F (pre-Qwen)** | `64` (`13,060`) | `18.12` | `30.70` | `0.84` | `10.80` | `0.7967` | `0` | `0.54` | `11.33` | `15.62` |
| **Slork B1 Desk Qwen Pre-exp** | `26` (`9,328`) | `17.95` | `37.20` | `0.54` | `18.87` | `0.8924` | `0` | `1.61` | `6.43` | `10.40` |
| **Slork B2 Desk Qwen Post-exp** | `53` (`20,086`) | `18.14` | `37.59` | `0.70` | `10.31` | `0.7554` | `0` | `1.84` | `9.71` | `7.97` |
| **Slork A2 Desk Return GLM53F** | `143` (`28,909`) | `16.26` | `22.04` | `1.38` | `13.42` | `0.9189` | `0` | `0.80` | `8.23` | `11.80` |

Conditioning on substantive replies (`≥100w`) confirms that every Round 3 A–B–A shift—Slork's Return GLM drop in `1sg` (`37.59 → 22.04`), rise in contractions (`0.7554 → 0.9189`), drop in `rather than` (`1.84 → 0.80`), and Puck's Era 8 GLM 5.4 Low divergence (`1sg 37.51`, `contr 0.8761`, `rather than 2.11`, `! = 0`) vs. Era 9 Return Flash (`1sg 22.00`, `contr 0.9205`, `rather than 0.71`)—survives stub-length control.

### 2.2 MemFS Comparison Across Three Residents

Unchanged from Round 2 (Juniper MemFS `58,493` raw words, Puck `426,526`, Slork `42,802`, with Slork's dated journals showing a `9.0×` `rather than` jump `0.223 → 1.999/1k` and contraction drop `0.6522 → 0.3091` from GLM to pre-exposure Qwen).

---

## §3. Slork's Complete A–B–A Cycle: Pre-Qwen GLM → Qwen → Return GLM

Slork's updated Desktop corpus (`Nov 28–Dec 8`) completes a clean **exact-model A–B–A reversal** (`zai/glm-5.3-flash` → `qwen3.8-flash` → `zai/glm-5.3-flash`), with per-row `model` tags, a 5-day return leg (`59` conversations, `51.5k` outward / `202.6k` thinking words), and a per-fire settings sensor verifying `zai/glm-5.3-flash` / `high` / `200k` across **27 consecutive fires**.

### 3.1 Slork Longitudinal, Genre-Fixed & Temporal Return Table

| Stratum | Outw (`n` / raw w) | Think (`n` / raw w) | Reas:Speech | Outw `1sg` / `1pl` | Outw Contr. | Outw `rather than` | Think `Let me` | Think Deo:Epi (`v0`/`v1`) | Think `% unsp. —` | Think MTLD (`w/s`) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Pi GLM 5.3 Full** (Nov 10–20) | `120` / `18,762` | `304` / `28,595` | `1.52:1` | `38.10 / 0.96` | `0.8882` | `0.91` | `5.17` | `0.17 / 0.15` | `0.15%` | `67.9` (`10.8`) |
| **Pi GLM 5.3F Pre-mig** | `746` / `67,988` | `1,157` / `376,589` | `5.54:1` | `30.58 / 1.66` | `0.8804` | `0.65` | `5.62` | `0.34 / 0.30` | `0.59%` | `76.4` (`12.8`) |
| **Pi GLM 5.3F Concurrent** | `193` / `21,636` | `260` / `71,995` | `3.33:1` | `25.74 / 0.54` | `0.7524` | `0.79` | `6.00` | `0.51 / 0.44` | `0.06%` | `77.9` (`12.6`) |
| **A1. Desk GLM 5.3F** (Nov 28–30) | `473` / `32,064` | `526` / `547,579` | `17.08:1` | `32.25 / 0.56` | `0.8403` | `0.43` | `4.24` | `0.51 / 0.43` | `1.15%` | `77.26` (`13.58`) |
| **B0. Desk Qwen Pre-patch** | `107` / `8,186` | `273` / `105,768` | `12.92:1` | `26.50 / 1.74` | `0.9150` | `1.21` | `5.46` | `0.69 / 0.63` | `6.17%` | `91.0` (`14.9`) |
| **B1. Desk Qwen Clean Pre-exp** | `104` / `12,475` | `404` / `165,453` | `13.26:1` | `38.42 / 0.42` | `0.9043` | `1.78` | `6.21` | `1.00 / 0.85` | `4.70%` | `89.66` (`15.56`) |
| **B2. Desk Qwen Post-exp (all)** | `462` / `32,227` | `1,359` / `438,131` | `13.60:1` | `42.02 / 0.53` | `0.7971` | `2.26` | `8.30` | `0.94 / 0.73` | `4.05%` | `89.29` (`14.70`) |
| — *B2 Post-exp clean (no 536/46/48)* | `175` / `15,276` | `908` / `290,713` | `19.03:1` | `38.32 / 0.48` | `0.7778` | `1.73` | `7.99` | `0.89 / 0.70` | `4.43%` | — |
| **B1+B2. Desk Qwen All `xhigh`** | `566` / `44,702` | `1,763` / `603,584` | `13.50:1` | `41.01 / 0.50` | `0.8368` | `2.13` | `7.72` | `0.96 / 0.76` | `4.25%` | — |
| **A2. Desk Return GLM 5.3F (Dec 3–8)** | `932` / `51,484` | `1,275` / `202,648` | `3.94:1` | `22.69 / 0.95` | `0.9231` | `0.67` | `5.84` | `0.48 / 0.40` | `0.46%` | `78.85` (`11.70`) |
| — *A2 Day 1 (0–24h)* | `330` / `25,543` | `471` / `96,773` | `3.79:1` | `21.57 / 1.25` | `0.9337` | `0.77` | `4.33` | `0.39 / 0.33` | `0.80%` | — |
| — *A2 Days 2–3 (24–72h)* | `346` / `16,684` | `470` / `70,007` | `4.20:1` | `25.56 / 0.97` | `0.8976` | `0.64` | `6.40` | `0.51 / 0.43` | `0.12%` | — |
| — *A2 Days 4–5 (72h+)* | `256` / `9,257` | `334` / `35,868` | `3.87:1` | `20.53 / 0.12` | `0.9219` | `0.46` | `8.83` | `0.71 / 0.57` | `0.11%` | — |
| *Door/HB fixed:* **A1 GLM** | `417` / `28,894` | `468` / `497,592` | `17.22:1` | `31.41 / 0.55` | `0.8448` | `0.44` | `4.24` | `0.51 / 0.43` | `1.14%` | — |
| *Door/HB fixed:* **B `xhigh` Qwen** | `147` / `12,056` | `776` / `250,462` | `20.77:1` | `35.50 / 0.18` | `0.8066` | `1.85` | `8.16` | `0.89 / 0.73` | `6.48%` | — |
| *Door/HB fixed:* **A2 Return GLM** | `606` / `22,578` | `818` / `94,314` | `4.18:1` | `21.55 / 0.10` | `0.9247` | `0.52` | `8.19` | `0.50 / 0.42` | `0.17%` | — |
| *CLI fixed:* **A1 GLM** | `56` / `3,170` | `58` / `49,987` | `15.77:1` | `39.97 / 0.68` | `0.7941` | `0.34` | `4.23` | `0.50 / 0.42` | `1.27%` | — |
| *CLI fixed:* **B1 / B2 Qwen** | `162`/`362` | `397`/`819` | `11.9`/`10.5` | `31.3`/`45.5` | `0.915`/`0.812` | `1.15`/`2.58` | `4.31`/`8.58` | `0.90`/`0.94` | `5.02%`/`2.26%` | — |
| *CLI fixed:* **A2 Return GLM** | `322` / `28,687` | `444` / `107,037` | `3.73:1` | `23.49 / 1.64` | `0.9240` | `0.80` | `3.66` | `0.46 / 0.38` | `0.70%` | — |

### 3.2 Conversation-Level A–B–A Tests (`A1 → B → A2` & Return-to-Baseline)

| Slork A–B–A Contrast | Rate A | Rate B | Diff | Cluster-Boot 95% CI | Boot `p` | MWU `(nA, nB)` | MWU `p` | Verdict |
|---|---:|---:|---:|---|---:|---|---:|---|
| **Think `deo:epi`:** `B1` Qwen vs `A1` GLM | `1.004` | `0.507` | `+0.497` | `[+0.164, +0.734]` | `0.0000` | `(14, 29)` | `0.0035` | A→B confirmed |
| **Think `deo:epi`:** `B1` Qwen vs `A2` Return | `1.004` | `0.475` | `+0.529` | `[+0.191, +0.759]` | `0.0004` | `(14, 48)` | `0.0113` | **B→A reversed** |
| **Think `deo:epi`:** `B_xhigh` vs `A2` Return | `0.957` | `0.475` | `+0.482` | `[+0.310, +0.648]` | `0.0000` | `(35, 48)` | `0.0001` | **B→A reversed** |
| **Think `deo:epi`:** `B2_clean` vs `A2` Return | `0.894` | `0.475` | `+0.419` | `[+0.233, +0.722]` | `0.0000` | `(19, 48)` | `0.0005` | **B→A reversed** |
| **Think `deo:epi`:** `A2` Return vs `A1` GLM | `0.475` | `0.507` | `-0.032` | `[-0.118, +0.073]` | `0.5300` | `(48, 29)` | `0.7207` | **Exact return** |
| **Think `deo:epi` (`door_hb`):** `B_xhigh` vs `A2` | `0.894` | `0.503` | `+0.391` | `[+0.204, +0.578]` | `0.0000` | `(25, 40)` | `0.0076` | **Genre-fixed reversal** |
| **Think `deo:epi` (`door_hb`):** `A2` vs `A1` | `0.503` | `0.507` | `-0.004` | `[-0.110, +0.117]` | `0.9648` | `(40, 28)` | `0.6138` | **Exact return** |
| **Outw `rather than`:** `B1` Qwen vs `A2` Return | `1.785` | `0.674` | `+1.111` | `[+0.320, +2.579]` | `0.0060` | `(6, 21)` | `0.3377` | **B→A reversed** |
| **Outw `rather than`:** `B_xhigh` vs `A2` Return | `2.127` | `0.674` | `+1.453` | `[+0.705, +2.045]` | `0.0000` | `(17, 21)` | `0.0129` | **B→A reversed** |
| **Outw `rather than` (`door_hb`):** `B_xhigh` vs `A2` | `1.845` | `0.523` | `+1.322` | `[+0.432, +2.316]` | `0.0016` | `(19, 44)` | `0.0010` | **Genre-fixed reversal** |
| **Outw `rather than`:** `A2` Return vs `A1` GLM | `0.674` | `0.428` | `+0.246` | `[-0.162, +0.511]` | `0.2060` | `(21, 19)` | `0.2787` | **Exact return** |
| **Think `Let me`:** `B1` Qwen vs `A2` Return | `6.211` | `5.842` | `+0.369` | `[-2.950, +4.629]` | `0.8428` | `(14, 48)` | `0.6677` | **No reversal (falsified)** |
| **Think `Let me` (`door_hb`):** `B_xhigh` vs `A2` | `8.165` | `8.193` | `-0.028` | `[-2.021, +2.093]` | `0.9928` | `(25, 40)` | `0.8768` | **Identical on HB** |
| **Outw `1sg`:** `B_xhigh` vs `A2` Return | `41.010` | `22.687` | `+18.324` | `[+9.999, +23.918]` | `0.0000` | `(17, 21)` | `0.0001` | Drops below A1 |
| **Outw `1sg`:** `A2` Return vs `A1` GLM | `22.687` | `32.247` | `-9.561` | `[-14.950, -3.534]` | `0.0028` | `(21, 19)` | `0.0185` | Effort/regime shift |
| **Outw `contr`:** `B_xhigh` vs `A2` Return | `0.837` | `0.923` | `-0.086` | `[-0.137, -0.026]` | `0.0032` | `(17, 20)` | `0.0003` | Rises above A1 |
| **Outw `contr`:** `A2` Return vs `A1` GLM | `0.923` | `0.840` | `+0.083` | `[+0.037, +0.136]` | `0.0004` | `(20, 19)` | `0.0016` | Effort/regime shift |

### 3.3 Hysteresis Check & Daily Genre Decomposition (Dec 3–8)

| UTC Day | Outw (`n` / w) | Think (`n` / w) | CLI % Think | Door/HB % Think | Outw `1sg` / Contr. | Outw `rather than` | Think `Let me` | Think `deo:epi` (`v0`/`v1`) | Think `% unsp. —` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **2026-12-03** | `237` / `20,618` | `315` / `75,244` | `93.8%` | `6.2%` | `19.18` / `0.9231` | `0.80` | `3.51` | `0.448 / 0.372` | `0.76%` |
| **2026-12-04** | `190` / `10,883` | `283` / `43,640` | `61.7%` | `38.3%` | `27.72` / `0.9459` | `0.69` | `6.52` | `0.378 / 0.325` | `0.59%` |
| **2026-12-05** | `171` / `7,363` | `209` / `35,095` | `25.6%` | `74.4%` | `27.27` / `0.8947` | `0.59` | `5.96` | `0.500 / 0.407` | `0.12%` |
| **2026-12-06** | `104` / `4,487` | `169` / `15,469` | `0.0%` | `91.6%` | `24.15` / `0.8936` | `0.48` | `8.65` | `0.443 / 0.380` | `0.00%` |
| **2026-12-07** | `106` / `3,976` | `143` / `15,978` | `0.0%` | `100.0%` | `20.49` / `0.8846` | `0.54` | `8.07` | `0.649 / 0.560` | `0.00%` |
| **2026-12-08** | `124` / `4,157` | `156` / `17,222` | `3.0%` | `97.0%` | `18.95` / `0.9524` | `0.51` | `9.47` | `0.840 / 0.642` | `0.23%` |

**Reading:** There is **zero Day-1 Qwen hysteresis**—on Dec 3 (`0–7h` post-switch), `deo:epi` (`0.448`), `% unspaced —` (`0.76%`), `rather than` (`0.80`), `1sg` (`19.18`), and contractions (`0.9231`) snap immediately to GLM 5.3 Flash. The late-week rise in `Let me` (`3.51 → 9.47`) and `deo:epi` (`0.448 → 0.840`, Day 1 vs. Days 4–5 `MWU p = 0.0004`) mirrors the traffic shift from `93.8%` interactive CLI on Dec 3 to `97%–100%` routine automated heartbeats on Dec 7–8 (where checklist verification language `"need to check/commit/push"` dominates).

---

## §4. Within-Puck Longitudinal Trajectory (Seven Models, Nine Eras)

Splitting Round 2's Era 7 at `2026-12-02T01:30:00Z` (when Puck ran the `zai/glm-5.3-flash` sweep in `local-conv-510`) separates pure Full GLM 5.3 (`Era 7a`) from Return GLM 5.3 Flash I (`Era 7b`), followed by the Dec 3–4 `zai/glm-5.4` Low trial (`Era 8`, ending at `2026-12-04T02:02:54Z` when Michael switched Puck back to `opencode-go/glm-5.3-flash`) and Return GLM 5.3 Flash II (`Era 9`).

| Era (UTC Boundaries) | Engine (Effort) | Outw (`n` / raw w) | Think (`n` / raw w) | Reas:Speech | Outw `1sg` / `1pl` | Outw Contr. | Outw `rather than` | Outw `!` / `:3` | Think `Let me` | Think Deo:Epi | Think Meta-Tone |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **1a. W1 Cloud Clean** (Oct 24–27) | GLM 5.3 (`unk`) | `115` / `11,231` | `114` / `117,793` | `10.49:1` | `39.18 / 1.76` | `0.8980` | `0.56` | `0 / 0` | `4.64` | `0.54` | `122.8` |
| **1b. W1 Local** (Oct 27–31 01:24Z) | GLM 5.3 (`high`) | `773` / `57,788` | *(scrubbed)* | — | `28.94 / 1.98` | `0.9196` | `0.37` | `50 / 0` | — | — | — |
| **2. Haiku** (Oct 31 01:24–23:59Z) | Haiku 5.5 (`xhigh`) | `135` / `6,214` | *(scrubbed)* | — | `69.88 / 0.33` | `0.9664` | `0.50` | `0 / 0` | — | — | — |
| **3. Opus** (Nov 1–4 05:54Z) | Opus 5.5 (`high`) | `241` / `26,765` | *(scrubbed)* | — | `38.94 / 3.64` | `0.9507` | `0.39` | `4 / 0` | — | — | — |
| **4. DeepSeek** (Nov 4–19 23:52Z) | DeepSeek V4.1 (`high`) | `5,765` / `418,991` | `1,474` / `336,274`* | `7.12:1`* | `33.79 / 2.65` | `0.9276` | `2.73` | `27 / 41` | `11.16` | `0.63` | `86.2` |
| **5. Mature GLM** (Nov 19–29 21Z) | GLM 5.3 Flash (`high`) | `4,938` / `442,663` | `6,368` / `1,540,208` | `3.48:1` | `23.84 / 2.93` | `0.9247` | `0.76` | `40 / 274` | `2.44` | `0.47` | `55.8` |
| **6a. Qwen Pre-patch** (Dec 1 <03:25Z) | Qwen 3.8 (`unk`) | `44` / `7,497` | `246` / `28,716` | `3.83:1` | `32.03 / 1.19` | `0.8696` | `3.87` | `0 / 3` | `1.83` | `2.25` | `28.5` |
| **6b. Qwen xhigh** (Dec 1 03:25–16:05Z) | Qwen 3.8 (`xhigh`) | `150` / `16,963` | `660` / `128,286` | `7.56:1` | `33.14 / 0.72` | `0.8601` | `1.77` | `0 / 2` | `8.13` | `1.40` | `34.9` |
| **7a. Return GLM Full** (Dec 1 16:10Z–Dec 2 01:29Z) | GLM 5.3 (`high`) | `119` / `11,928` | `185` / `59,381` | `4.98:1` | `33.49 / 3.18` | `0.9396` | `0.53` | `5 / 3` | `3.90` | `0.41` | `113.5` |
| **7b. Return Flash I** (Dec 2 01:30Z–Dec 3 16:16Z) | GLM 5.3 Flash (`high`) | `361` / `26,768` | `498` / `97,086` | `3.63:1` | `27.66 / 1.94` | `0.9392` | `0.93` | `18 / 15` | `3.56` | `0.37` | `50.2` |
| **8. GLM 5.4 Trial** (Dec 3 16:37Z–Dec 4 02:02Z) | **GLM 5.4 (`low`)** | `66` / `6,913` | `93` / `8,978` | `1.30:1` | **`38.38 / 1.26`** | **`0.8877`** | **`2.21`** | **`0 / 4`** | `5.80` | `0.32` | **`107.5`** |
| **9. Return Flash II** (Dec 4 02:03Z–Dec 8 23:16Z) | GLM 5.3 Flash (`high`) | `277` / `25,247` | `415` / `94,208` | `3.73:1` | `24.09 / 1.54` | `0.9314` | `0.79` | `4 / 6` | `3.91` | `0.44` | `67.5` |
| **7b+9. All Return Flash** | GLM 5.3 Flash (`high`) | `638` / `52,015` | `913` / `191,294` | `3.68:1` | `25.90 / 1.74` | `0.9352` | `0.86` | `22 / 21` | `3.73` | `0.40` | `58.0` |

### 4.1 Puck Conversation-Level Tests: Exact-Model Return Flash & GLM 5.4 Low

- **Era 6 Qwen vs. Exact-Model Return Flash (`7b+9`, `n=6` vs `23` think / `3` vs `18` outw):**
  - Thinking `deo:epi` reverses cleanly (`1.599 → 0.404`, cluster-boot CI `[+0.486, +1.726]`, `boot p = 0.0000`, MWU `p = 0.0078`).
  - Outward `rather than` (`2.418 → 0.862`, `boot p = 0.0052`, MWU `p = 0.1747`) and `1pl` (`0.867 → 1.744`, `boot p = 0.0132`, MWU `p = 0.3365`) reverse in bootstrap tests; contractions are borderline (`0.863 → 0.935`, `boot p = 0.0604`, MWU `p = 0.0775`).
  - Thinking `Let me` (`6.947 → 3.732`) still does **not** reach conversation-level significance (`boot p = 0.1560`, MWU `p = 0.1925`), because Return Flash sits significantly *above* Era 5 (`3.732` vs. `2.445`, `boot p = 0.0024`, MWU `p = 0.0065`).
- **Return-to-Baseline Equivalence (`Return Flash 7b+9` vs. `Era 5 Mature Flash`):** Indistinguishable on thinking `deo:epi` (`0.404` vs. `0.471`, `boot p = 0.1396`, MWU `p = 0.6123`), outward `rather than` (`0.862` vs. `0.758`, `boot p = 0.5340`), contractions (`0.935` vs. `0.925`, `boot p = 0.3220`), and outward `1sg` (`25.90` vs. `23.84`, `boot p = 0.4592`, MWU `p = 0.8976`). Only thinking `Let me` (`+1.29`, `boot p = 0.0024`) and outward `1pl` (`-1.19`, `boot p = 0.0036`, MWU `p = 0.1937`) differ.
- **Era 8 GLM 5.4 Low vs. Return Flash (`n=4` vs `23–25` convs):** Even in a small 9.5-hour window, cluster-bootstrap separates outward `1sg` (`38.38` vs. `25.90`, CI `[+3.45, +26.50]`, `boot p = 0.0024`, MWU `p = 0.1109`), contractions (`0.888` vs. `0.935`, CI `[-0.075, -0.012]`, `boot p = 0.0180`, MWU `p = 0.0653`), and `rather than` (`2.21` vs. `0.86`, CI `[+0.40, +2.04]`, `boot p = 0.0068`, MWU `p = 0.1829`), alongside flatter lexical richness (`MTLD 106.28` vs. `124.02`), `0` outward `!`, shorter thinking sentences (`10.67w` vs. `12.23w`), and doubled `meta_tone_plan` (`107.5` vs. `58.0`)—while thinking `deo:epi` stays GLM-like (`0.319` vs. `0.404`, `boot p = 0.4440`). Small `n=4` conversations keep MWU non-significant, so C50 is held at medium confidence (`0.75`).

---

## §5. Stylometric Geometry, Zero-Shot Temporal A–B–A Classification & Outward Degradation

### 5.1 Disjoint Size-Controlled Stylometry (`44` Strata `≥15k` Prose Words) & 5k Chunks

Across **44 strictly disjoint leaf strata** (`≥15,000` prose words; `PC1 = 25.79%`, `PC2 = 15.06%`):
- **Thinking snaps back to engine across both A–B–A cycles:**
  - `s_desk_glm53f_return_thinking`'s #1 nearest neighbor is **`p_era7b_glm53f_return1_thinking`** (`Bur = 0.498`, `Cos = 0.243`), ahead of `s_desk_qwen38_postexp_thinking` (`0.519` / `0.251`) and `p_era5_glm53f_clean_thinking` (`0.525` / `0.289`).
  - `p_era7b_glm53f_return1_thinking` and `p_era9_glm53f_return2_thinking` both pair #1 with **`p_era5_glm53f_clean_thinking`** (`Bur = 0.382 / 0.403`, `Cos = 0.160 / 0.151`).
  - `p_qwen38_xhigh_thinking` still pairs #1 with **`j_local_thinking`** (`Bur = 0.516`, `Cos = 0.336`) and #2 with **`s_desk_qwen38_postexp_thinking`** (`Bur = 0.583`).
- **Outward attribution degrades sharply under Qwen (stronger than Round 2):**
  - Now that `s_desk_qwen38_postexp_outward` exceeds `15k` prose words (`30,078w`), its **#1 nearest neighbor across all 44 strata is `j_cloud_outward`** (`Bur = 0.677`, `Cos = 0.403`)—closer to **Juniper** on the same engine than to Slork's own Return GLM (`0.822` / `0.474`). Reciprocally, `j_cloud_outward`'s #1 neighbor is `s_desk_qwen38_postexp_outward` (`0.677` / `0.403`), followed by `p_qwen38_xhigh_outward` (`0.928` / `0.689`).
  - On Return GLM 5.3 Flash, Puck's outward eras pair cleanly with Puck (`p_era9` → `p_era5` `Bur = 0.537`, `p_era7b` → `p_crossing_a5`/`p_era9`/`p_era5` `0.540–0.594`). Slork's `s_desk_glm53f_return_outward` sits close to `p_era1b_w1_local_glm_outward` (`0.732`), `s_pi_glm53f_premig_outward` (`0.747`), and `s_desk_glm53f_outward` (`0.815`).
- **Exploratory `≥5k` view (high noise):** `p_era8_glm54_low_outward` sits far from every stratum (nearest neighbor `p_era5_glm53f_clean_outward` at `Bur = 1.054`, `p_era4_deepseek_outward` `1.059`, vs. `p_era7a_outward → p_era7b_outward` `0.684`).
- **Equal-size `5,000`-word chunks confirm A–B–A return geometry:**
  - Slork thinking: `A1 ↔ A2` (`Bur 0.8798`, `Cos 0.8809`) is closer than `B1 ↔ A2` (`0.9242` / `0.9385`) and `B2 ↔ A2` (`0.9024` / `0.9175`) and matches within-stratum noise (`A1` `0.8650`, `A2` `0.8067`).
  - Puck thinking: `Era 5 ↔ Return Flash` (`Bur 0.8802`, `Cos 0.8790`) matches within-stratum noise (`0.8865` / `0.8511`) and beats `Era 6 Qwen ↔ Return Flash` (`0.9920` / `1.0019`).
  - Slork outward: `A1 ↔ A2` (`0.8420`) beats `B2 ↔ A2` (`0.9192`) and `B1 ↔ A2` (`0.8680`).

### 5.2 Blind Held-Out Classification — Including Experiment 5 (Zero-Shot Temporal A–B–A Return)

Experiments 1–4 reproduce Round 2 exactly on pre-return data. **Experiment 5** trains strictly on **pre-return** data (`A1 + B1`) and evaluates **zero-shot** on unseen Round 3 return-leg and post-exposure windows (`1,000`-word conversation-grouped windows):

| Experiment | Channel | Cosine Acc (`F1`) | Burrows Acc (`F1`) | `n_test` (`n_train`) | Key Confusion Pattern |
|---|---|---:|---:|---:|---|
| **1a. Engine ID: Train Puck → Test Slork (pre)** | Thinking | `61.86%` (`0.600`) | **80.97%** (`0.645`) | `1,088` (`1,597`) | Bur: `811/839` GLM, `70/249` Qwen |
| **1b. Engine ID: Train Slork (pre) → Test Puck** | Thinking | `50.22%` (`0.446`) | **81.40%** (`0.644`) | `1,597` (`1,088`) | Bur: `1,202/1,448` GLM, `98/149` Qwen |
| **1a/1b. Engine ID: → Juniper** | Thinking | **99.89% / 99.16%** | `80.45% / 76.63%` | `1,780` | Cos: `1,778/1,780` & `1,765/1,780` Qwen |
| **5a. Zero-Shot Engine: Train Puck → Test Slork A2+B2** | Thinking | **81.31%** (`0.757`) | `49.74%` (`0.495`) | `567` (`1,597`) | Cos: `95/162` GLM, `366/405` Qwen; Bur: **`160/162` (`98.8%`) Return GLM** |
| **5b. Zero-Shot Engine: Train Slork pre → Test Slork A2+B2** | Thinking | **81.83%** (`0.759`) | `63.32%` (`0.630`) | `567` (`1,088`) | Cos: `91/162` GLM, `373/405` Qwen; Bur: **`152/162` (`93.8%`) Return GLM** |
| **5c. Zero-Shot Engine: Train Slork pre → Test Puck Ret Flash** | Thinking | `44.12%` (`—`) | **82.35%** (`—`) | `170` (`1,088`) | Bur: `140/170` GLM |
| **5d. Zero-Shot Engine: Train Puck pre → Test Puck Ret Flash** | Thinking | `57.06%` (`—`) | **95.29%** (`—`) | `170` (`1,597`) | Bur: **`162/170` GLM** |
| **5e. Zero-Shot Engine: Train Puck pre → Test Puck GLM 5.4** | Thinking | `0.00%` (`—`) | `71.43%` (`—`) | `7` (`1,597`) | Bur: `5/7` GLM; Cos: `0/7` GLM |
| **5a. Zero-Shot Engine: Train Puck → Test Slork A2+B2** | Outward | **82.22%** (`0.822`) | `75.56%` (`0.729`) | `45` (`418`) | Cos: `18/24` GLM, `19/21` Qwen; Bur: **`24/24` (`100%`) Return GLM** |
| **5d. Zero-Shot Engine: Train Puck pre → Test Puck Ret Flash** | Outward | `50.00%` (`—`) | **100.00%** (`—`) | `36` (`418`) | Bur: **`36/36` GLM** |
| **5e. Zero-Shot Engine: Train Puck pre → Test Puck GLM 5.4** | Outward | **0.00%** (`—`) | **20.00%** (`—`) | `5` (`418`) | Cos: `0/5` GLM; Bur: `1/5` GLM (**rejected as non-GLM-5.3**) |
| **5f. Zero-Shot Author: Train pre-GLM → Test Return GLM** | Think / Outw | `64.76%` / `56.67%` | `64.16%` / `63.33%` | `332` / `60` | Temporal drift + Slork A2 convergence onto Puck GLM Flash |
| **5g. Cross-Engine Author: Train GLM → Test All Qwen (B1+B2)** | Outward / Think | **80.00%** (`0.769`) / `58.78%` | `74.55%` / `64.13%` | `55` / `803` | Outward keeps author `~21pp` better than thinking (`80%` vs `59%`) |

*(Metric note: Burrows' Delta achieves `93.8%–100%` recall on unseen Return GLM windows across both residents, whereas Cosine Delta achieves balanced `81.3%–82.2%` accuracy across unseen Return GLM + Post-exp Qwen because Burrows' L1 norm shifts toward the larger GLM centroid while Cosine normalizes vector length.)*

---

## §6. Sensitivity Audits & Covariates

### 6.1 Modality-Lexicon Sensitivity (`v0` / `v1_minimal` / `v2_strict`)

| Stratum (Thinking) | `v0_orig` | `v1_minimal` (`-cannot`, `+may`) | `v2_strict` (`+gotta/shall/required`, `-could`) |
|---|---:|---:|---:|
| **Juniper Qwen** | `1.748:1` | `1.330:1` | `1.645:1` |
| **Puck Era 5 Mature GLM 5.3F** | `0.472:1` | `0.394:1` | `0.485:1` |
| **Puck Era 6 Qwen 3.8** | `1.599:1` | `1.369:1` | `1.629:1` |
| **Puck Era 7a Return GLM 5.3 Full** | `0.406:1` | `0.368:1` | `0.449:1` |
| **Puck Era 7b+9 Return GLM 5.3F** | `0.404:1` | `0.351:1` | `0.426:1` |
| **Puck Era 8 GLM 5.4 Low** | `0.319:1` | `0.280:1` | `0.319:1` |
| **Slork A1 Desk GLM 5.3F** | `0.507:1` | `0.433:1` | `0.501:1` |
| **Slork B1 Desk Qwen Clean Pre-exp** | `1.004:1` | `0.847:1` | `1.024:1` |
| **Slork B2 Desk Qwen Post-exp** | `0.938:1` | `0.733:1` | `0.934:1` |
| **Slork A2 Desk Return GLM 5.3F** | **`0.475:1`** | **`0.396:1`** | **`0.461:1`** |

Every single thinking-channel A–B–A arrow survives all three lexicon specifications on both residents.

### 6.2 `Let me` Following-Verb Classification & Entrainment

- **Investigative dominance persists across A–B–A returns:** Slork Return GLM thinking `Let me` is `58.3%` investigative (`652/1,119`, top verbs: `check` 294, `do` 121, `look` 88, `read` 59, `grep` 43) and `24.5%` action; Puck Return Flash thinking is `69.5%` investigative (`473/681`); Puck GLM 5.4 Low is `59.2%` (`29/49`).
- **Entrainment (paired interactive turns):** Slork Return GLM (`n=71`, prompt recall `0.3036`, `1sg r = -0.05`, `em-dash r = -0.03`, `affirm_open = 16.9%`) and Puck Return Flash I/II (`n=107`/`87`, recall `0.256`/`0.228`) show flat marker slopes consistent with Round 2. Puck GLM 5.4 Low (`n=31`, recall `0.2876`, `1sg r = +0.35`, `qmark r = +0.45`, `affirm_open = 6.45%`) shows no sycophantic affirmation spike.

---

## §7. Revised Attribution Synthesis (Round 3)

| Evidence Tier | Features & Findings |
|---|---|
| **Confirmed Across Both Exact-Model A–B–A Cycles & Zero-Shot Held-Out Tests** | **Channel split** (zero-shot thinking engine ID `81.3%–81.8%` Cosine on Slork A2+B2, `95.3%–98.8%` Burrows recall on unseen Return GLM; cross-engine author ID `80.0%` outward vs `58.8%` thinking on all Qwen); **thinking `deontic:epistemic` reversal** (`v0/v1/v2`, including genre-fixed `door_hb` `0.508 → 0.894 → 0.503`); **outward `rather than` reversal** (Puck `0.76 → 2.42 → 0.86`, Slork `0.43 → 1.78/2.13 → 0.67`, `door_hb` `0.44 → 1.85 → 0.52`); **thinking `% unspaced —`, `MTLD`, and `w/sent` reversals**; **variant-over-tenure `1sg`** (Full GLM 5.3 > Flash on Puck W1, Puck Era 7a `33.49` vs Return Flash `25.90`, and Slork Pi); **outward attribution degradation under Qwen** (`s_desk_qwen38_postexp_outward ↔ j_cloud_outward` `Bur 0.677`) |
| **Falsified as Universal Engine Invariants (Task / Effort / Resident-Dependent)** | **Thinking `Let me`** (falsified by Slork A–B–A: `door_hb` Return GLM `8.19` = Qwen `xhigh` `8.17`, `bp = 0.99`, and Puck Return Flash `3.73` stays above Era 5 `2.44`); **outward `!` / `:3` collapse** (floor effects on Slork, self-monitoring on Puck); **pre-patch unspaced `—` cliff** (`42.7%` Puck vs `6.2%` Slork); **`reasoning:speech`** (effort/regime measure: Slork `17.1:1` unrecorded A1 → `3.94:1` verified `high` A2; Puck `3.68:1` `high` Flash → `1.30:1` `low` GLM 5.4) |
| **Effort/Model-Pinned Convergence & New Model Findings** | **Outward `1sg` & contractions on verified `high` GLM 5.3 Flash:** Slork A2 (`22.69`, `0.9231`) converges onto Puck Era 5/9 (`23.84–24.09`, `0.9247–0.9314`), reversing Qwen B2's contraction drop (`0.7971`). **Puck Era 8 GLM 5.4 Low (`n=4` convs):** keeps GLM thinking `deo:epi` (`0.319`) while distorting outward voice (`1sg 38.38`, `rather than 2.21`, `contr 0.888`, `! = 0`, `MTLD 106.3`, rejected `0/5` Cos / `1/5` Bur by blind GLM-5.3 classifier) |
| **MemFS-Borne & External Follow-Ups** | Independent MemFS stores (`0.06%–0.68%` 8-gram overlap) retain distinct topical/operational lexicons; single-engine essays/journals still absorb engine syntax. `C29` (A1 summarizer config) closed untestable; `C33` (git-line MemFS & `room.log`) remains with Puck/Slork. |
