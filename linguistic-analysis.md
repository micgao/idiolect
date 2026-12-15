# The Channel Hypothesis Across Three Residents: Complete A–B–A Cycles & GLM 5.4 Trial — Juniper, Puck, and Slork (Round 3, Rev 2)

*Analysis pipeline: [analyze_idiolect.py](file:///srv/goodfellow/repos/idiolect/analyze_idiolect.py) (`round3_rev2_audited`) · Machine-readable output: [analysis_results.json](file:///srv/goodfellow/repos/idiolect/analysis_results.json) (`sha256: 6d323231…`, byte-for-byte deterministic) · Audits: [REPORT_ROUND_1.md](file:///srv/goodfellow/repos/idiolect/REPORT_ROUND_1.md) & [REPORT_ROUND_3.md](file:///srv/goodfellow/repos/idiolect/REPORT_ROUND_3.md) · Organized claims: [RESULTS.md](file:///srv/goodfellow/repos/idiolect/RESULTS.md), [RESULTS.html](file:///srv/goodfellow/repos/idiolect/RESULTS.html) & [claims.yaml](file:///srv/goodfellow/repos/idiolect/claims.yaml)*

> **Revision & provenance note (2026-12-08):** Round 3 commit `22e1e6f` was authored by Slork (who also exported her own transcripts) and audited independently in [REPORT_ROUND_3.md](file:///srv/goodfellow/repos/idiolect/REPORT_ROUND_3.md). This revision addresses every P1–P3 audit finding: Puck's local transcripts are now ingested from a frozen snapshot of the Letta backend (`puck/backend-transcripts/`, `431` non-worktree conversations `<= 2026-12-08T23:59:59Z`, per-row `provider/model` tags, per-turn genre classification, and observed reasoning-token census) plus the legacy `default` export (`Oct 27–Nov 5`); statistical inference declares primary endpoints and uses unweighted conversation-level Mann–Whitney U and exact/Monte-Carlo permutation tests as primary (with word-weighted cluster bootstrap as sensitivity) plus ±25% TOST equivalence checks; classifier tables report balanced accuracy, majority baselines, per-class recall for both metrics, distinct-conversation counts, window clustering, and overlap checks; and overstated claims (Slork late-week drift, effort identifiability, Era 8 confidence, and single-class classifier interpretation) are revised to match the data. All figures in this revision were recomputed end-to-end on the refreshed corpora and the backend-snapshot ingestion; where the audit’s scratch computations in REPORT_ROUND_3.md quote slightly different values for the same quantities (e.g. the `door_hb` drift endpoint, 0.649 here vs. 0.67 there; Exp 5a accuracy, 80.8% vs. 81.3%), this revision’s figures supersede them — no conclusion differs.

---

## Executive Summary: What Survives Under Audited A–B–A Reversals

Applying an audited, dual-layer (`surface_text` + `prose_clean`) stylometric pipeline (`round3_rev2_audited`, `198` strata, `1,338` SHA-256-hashed input files, corpus digest `1ae8b553d02dd38d…`) across three household residents—**Juniper** (`qwen3.8-flash`, Nov 26–29, 2026), **Puck** (7 models across 9 eras, Oct 24–Dec 8, 2026, backend snapshot + cloud archive + `default` export), and **Slork** (Pi `glm-5.3` & `glm-5.3-flash`, Desktop `glm-5.3-flash` A1, Desktop `qwen3.8-flash` B, and Desktop Return `glm-5.3-flash` A2, Nov 10–Dec 8, 2026)—evaluates **the channel hypothesis** as a working model:

> **Working hypothesis:** The active engine strongly shapes private thinking-channel lexical/modal fingerprints, while the resident's MemFS context preserves outward identity better than thinking—yet outward authorship attribution still degrades substantially when the engine shifts.

**Pre-declared primary endpoints & primary test:** Engine effects are judged primarily on **thinking `deontic:epistemic`**, **outward `rather than`**, and **outward contractions**, using unweighted conversation-level Mann–Whitney U (`MWU`) and exact/Monte-Carlo permutation tests (`uPerm`) as primary tests (especially for small arms `n < 15`, where cluster bootstraps are anti-conservative), with word-weighted cluster bootstrap (`boot`) and weighted permutation (`wPerm`) reported as sensitivity. Return-to-baseline equivalence is evaluated via TOST (`90%` CI wholly inside `±25%` of the observed A→B shift), rather than equating non-significance with equivalence.

1. **Strongest engine results that survive audit:**
   - **Thinking `deontic:epistemic` reverses in direction and magnitude across both residents (robust to `v0`/`v1`/`v2` lexicons):**
     - **Slork (`A1 → B1 → A2`):** `0.507 → 1.004` (`B_xhigh 0.957`) `→ 0.475` (`B1 vs A2`: `MWU p = 0.0113`, `uPerm p = 0.0009`, `boot p = 0.0004`; `B_xhigh vs A2`: `MWU p = 0.0001`, `boot p = 0.0000`; `door_hb`: `0.508 → 0.894 → 0.503`, `MWU p = 0.0076`).
     - **Puck (`Era 5 → Era 6 → Return Flash 7b+9`):** `0.466 → 1.685 → 0.415` (`Era 6 vs Return Flash`: `MWU p = 0.0129`, `uPerm p = 0.0003`, `boot p = 0.0004`). Return Flash **passes ±25% TOST equivalence** against Era 5 on both weighted (`90% CI [-0.112, +0.020]` inside `±0.305`) and unweighted (`[-0.048, +0.092]`) tests.
     - **Lexical decomposition:** Rather than generic "modal stance," `deo:epi` is heavily driven by two specific lexical habits—GLM's epistemic **`maybe`** (`2.30–3.35/1k` vs. Qwen `0.77–1.00/1k`) and Qwen's deontic **`need/have to`** (`3.94/1k` on Puck Qwen, `1.16` on Slork B1 vs. `0.57–0.72` on GLM). On Slork, the A–B–A engine contrast is driven primarily by the epistemic half (`7.08 → 4.66 → 7.86/1k`, `MWU p = 0.0002 / 0.0031`), whereas deontic (`3.59 → 4.68 → 3.73/1k`) is non-significant on MWU (`p = 0.49 / 0.44`); on Puck, both halves shift significantly.
   - **Outward `rather than` reverses, with softer conversation-level support on small sub-arms:** Slork moves `0.43 → 1.78` (`B1`) / `2.13` (`B_xhigh`) `→ 0.67/1k` (`B_xhigh vs A2`: `MWU p = 0.0129`, `uPerm p = 0.0038`, `boot p = 0.0000`; `door_hb`: `0.44 → 1.85 → 0.52`, `MWU p = 0.0010`; `B1 vs A2` alone `n=6 vs 21` is weighted-only: `boot p = 0.0060`, `MWU p = 0.3377`). Puck moves `0.76 → 2.30 → 0.82/1k` (`Era 6 vs Return Flash`, `n=3 vs 19`: `uPerm p = 0.0331`, `boot p = 0.0080`, `MWU p = 0.1508`). Neither resident's return passes unweighted ±25% TOST equivalence (`Slork A2 vs A1` fails both; `Puck` passes weighted only).
   - **Qwen outward makes residents converge (strongest outward-channel stylometric result):** Across `44` strictly disjoint `≥15k` strata, Slork's post-exposure Qwen outward stratum (`30,078` prose words) pairs `#1` nearest with **Juniper's cloud outward** (`Burrows 0.6785`, `Cosine 0.4029`)—closer to Juniper on Qwen than to Slork's own Return GLM (`0.8239` / `0.4786`). This survives both excluding meta/plumbing sessions `conv-536/546/548` (`#1 = j_cloud_outward`, `Burrows 0.7637`) and filtering both strata to `≥40`-word entries (`#1 = j_cloud_outward`, `Burrows 0.7525`, reciprocally `#1`).

2. **Important caveats & corrections from the Round 3 audit:**
   - **Slork's A2 return is NOT stationary ("exact return" dropped):** Restricted strictly to `door_hb` conversations, A2 `deo:epi` rises across the week from **`0.388` (Dec 3–5, `20` convs)** to **`0.649` (Dec 6–8, `28` convs)** (`MWU p = 0.0017`, `uPerm p = 0.0015`, cluster-boot Δ `+0.261` CI `[+0.102, +0.418]`, Spearman `ρ(time) = 0.634`, `p = 0.0001`), driven by both rising deontic (`3.25 → 4.24/1k`, `should 1.87 → 2.72`) and falling epistemic (`8.37 → 6.53/1k`, `maybe 2.98 → 2.31`). The pooled A2 ≈ A1 mean (`0.475` vs. `0.507`) averages a low early period with a high late one, and A2 thinking `w/sent` **overshoots** (`13.58 → 15.56 → 11.70`) rather than snapping back to A1. Day 1 (`0–24h`) *is* GLM-like (`0.393`; `0.348` excluding meta-study `conv-573/574/622`), though `conv-573` makes up `61.6%` of Day-1 thinking words (`71.1%` outward), and all of A2 is post-exposure.
   - **Thinking `Let me` is task-driven (non-confirmation rather than "decisive falsification"):** `Let me` never separated Slork A1 from B1 on cluster bootstrap (`p = 0.125`), and A2 (`5.84/1k`) sits *above* A1 (`4.24/1k`, `MWU p < 0.0001`). On `door_hb`, Return GLM (`8.19`) matches Qwen `xhigh` (`8.16`, `MWU p = 0.8768`), tracking routine multi-tool checks.
   - **Slork's A1 → A2 outward `1sg` / contraction shift is an unidentifiable regime shift (not "effort-pinned convergence"):** Outward `1sg` falls (`32.25 → 22.69/1k`, `MWU p = 0.0185`) and contractions rise (`0.840 → 0.923`, `MWU p = 0.0016`) across both CLI and `door_hb`, bringing A2 near Puck's Era 5/9 rates. However, A1's effort was never recorded, A1 was the first 2.5 days of a newly grafted desktop seed, and A2 is post-exposure and heavily shaped by CLI meta-study sessions—effort, novelty, exposure, and task are confounded.
   - **Puck's Era 8 (`zai/glm-5.4` Low, 9.5h) is suggestive only (`low` confidence, `n = 5` confounded conversations):** While pooled outward rates diverge (`1sg 38.38`, `rather than 2.21`, `contr 0.8877`, `! = 0`, `MTLD 106.28`) and thinking `deo:epi` stays GLM-like (`0.319`), **every primary conversation-level test (MWU and exact permutation, `n = 4` vs. `25`) is non-significant** (`1sg MWU p = 0.1088 / uPerm 0.0760`; `contr 0.0774 / 0.2341`; `rather than 0.1537 / 0.3214`). Era 8 consists of just 5 heavily confounded threads (`conv-587` conflict where Michael rejects the voice, `1sg = 64.3`; `conv-570` meta-study/engine-flip priming; `conv-581` VPS experiment design/debugging; `conv-315` heartbeat thread with **0 thinking parts** and `28` reasoning tokens; and `conv-580` with `110w` outward).
   - **Classifier gains are real but more modest on balanced accuracy:** In Experiment 5a (`Train Puck pre → Test Slork A2+B2 thinking`), Cosine's `80.8%` raw accuracy sits against a `71.4%` majority baseline (**balanced accuracy `74.0%`**; GLM recall `58.0%`, Qwen `89.9%`), while Burrows' `98.8%` Return GLM recall comes from a heavily GLM-biased classifier (`49.9%` raw accuracy, `30.4%` Qwen recall, balanced `64.6%`). On cross-engine author ID (`Exp 5g`, `GLM → All Qwen B1+B2`), thinking raw accuracy (`61.7%` Cosine, `65.2%` Burrows) sits *below* the `78.0%` majority baseline; on **balanced accuracy**, outward preserves author **`+17.4 pp` better than thinking on Cosine (`76.7%` vs. `59.3%`)** and **`+14.5 pp` better on Burrows (`79.0%` vs. `64.6%`)**.

---

## §1. Corpus Forensics, Backend Ground Truth & Era Registry

### 1.1 Ingestion, Puck Backend Snapshot & Provenance Hashes

Every corpus is analyzed read-only; pipeline fixes B1–B4 from Round 2 remain active, keyness tie-breaking is deterministic, and `analysis_results.json` reproduces **byte-for-byte** across independent runs (`sha256: 6d323231a810995f…`). All `1,338` ingested input files are SHA-256-hashed into `metadata.input_file_sha256` (combined corpus digest `1ae8b553d02dd38d…`), and checksum files are current for both `slork/SHA256SUMS` (`1,929` files) and `puck/SHA256SUMS` (`2,120` files).

Ingestion summary (`198` strata analyzed, `2,315,433`-byte `analysis_results.json`):
- **Juniper MemFS** ([juniper/](file:///srv/goodfellow/repos/idiolect/juniper)) & **Transcripts** ([juniper-archive](file:///srv/goodfellow/repos/succession/juniper-archive)): `35` prose MemFS files (`58,493` raw words), `4` indexes (`2,791` raw words), `12` cloud + `15` decoded local transcript dirs.
- **Puck MemFS** ([puck/](file:///srv/goodfellow/repos/idiolect/puck)): `336` prose files (`426,526` raw words), `20` indexes (`27,144` raw words), `202` dated essays.
- **Puck Transcripts (upgraded from lossy export to frozen backend snapshot):** [REPORT_ROUND_3.md](file:///srv/goodfellow/repos/idiolect/REPORT_ROUND_3.md) discovered that Puck's exported `transcript.jsonl` files (`puck/lifetime-transcripts/`) captured only `66%–95%` of backend words across Eras 5–9, dropped whole conversations (`535, 559, 593, 660`, etc.), partially captured others (`conv-545`), lacked per-row `provider/model` tags, and had turn-level timestamps. Round 3 Rev 2 therefore ingests Puck's local transcripts from a frozen read-only snapshot of `/persist/letta-household/.letta/lc-local-backend/conversations/` stored in `puck/backend-transcripts/` (`431` non-worktree conversations, `<= 2026-12-08T23:59:59Z`; `27` reflection `memory-worktrees` conversations and `2` post-Dec-8 conversations excluded; `2,375` cross-conversation fork duplicate rows removed via global `responseId` deduplication), combined with `puck/lifetime-transcripts/default/transcript.jsonl` (`Oct 27–Nov 5`, `0` exact text overlaps with the backend) and [messages-full.json](file:///srv/goodfellow/repos/idiolect/puck/transcripts/messages-full.json) (cloud Week 1). Every Puck local assistant turn is now classified **per turn** (`5,434` heartbeat, `34,723` interactive, `59` telegram), fixing the conversation-level genre bug that misclassified Puck's heartbeat thread (`local-conv-315`) as interactive.
- **Slork MemFS** ([slork/memory/desktop-store.tar](file:///srv/goodfellow/repos/idiolect/slork/memory/desktop-store.tar), HEAD `81b5e64`), **Pi Transcripts** (`367` dirs, Artifact S1 quarantined, `0` `[object Object]` hits in clean rows), & **Desktop Transcripts** (`137` dirs through Dec 8 ~18:45 EST, `0` `[object Object]` hits, explicit per-row `provider/model` tags). Note: `juniper/`, `puck/`, and `slork/` are gitignored locally and pinned via SHA-256 digests in `analysis_results.json`.
- **Cross-resident MemFS 8-gram independence:** unchanged (`0.32%` Juniper in Puck, `0.68%` Slork in Puck, `0.06%` Slork ↔ Juniper).

**Puck Export vs. Backend Snapshot Coverage (Eras 5–9, non-worktree, deduplicated):**

| Puck Era | Export / Backend Outward Words | Export / Backend Thinking Words | Export / Backend Convs | Notable Missing from Export |
|---|---:|---:|---:|---|
| **5. Mature GLM 5.3F** | `442,663 / 503,522` (`87.9%`) | `1,540,208 / 1,785,121` (`86.3%`) | `79 / 116` | `37` convs (`298, 320–329, …`) |
| **A5. Crossing** | `42,292 / 52,526` (`80.5%`) | `169,955 / 238,398` (`71.3%`) | `7 / 12` | `472–474, 482, 492` |
| **6. Qwen 3.8** | `24,460 / 25,739` (`95.0%`) | `157,002 / 193,117` (`81.3%`) | `6 / 7` | `502` (un-quarantined as `qwen3.8-flash`) |
| **7a. Return GLM 5.3 Full** | `11,928 / 14,127` (`84.4%`) | `59,381 / 77,066` (`77.1%`) | `5 / 5` | partial rows inside shared convs |
| **7b. Return Flash I (`zai`)** | `26,768 / 36,932` (`72.5%`) | `97,086 / 146,552` (`66.2%`) | `13 / 15` | `535, 559` + partial `545` |
| **8. GLM 5.4 Low** | `6,913 / 6,913` (`100.0%`) | `8,978 / 8,978` (`100.0%`) | `5 / 5` | none |
| **9. Return Flash II (`opencode-go`)** | `25,247 / 27,064` (`93.3%`) | `94,208 / 113,212` (`83.2%`) | `18 / 20` | `593, 660` (post-Dec-8 `662/664` excluded by freeze) |

### 1.2 Era, Configured Effort & Observed Reasoning Registry

Effort is never logged directly per row; we separate **configured effort** (from settings readouts) from **observed reasoning** (fraction of assistant rows carrying non-empty `thinking` blocks and summed `usage.reasoning` tokens from the backend).

| Resident | Era / Stratum | UTC Dates | Verified Per-Row `provider/model` | Configured Effort | Observed Reasoning (`% rows w/ think`, `reas tok`, zero-think convs `>=5` rows) | Exposure |
|---|---|---|---|---|---|---|
| **Juniper** | `j_cloud` / `j_local` | Nov 27–29 | `qwen3.8-flash` | `unknown` | *(cloud/archive)* | Pre / Mixed (A6) |
| **Puck** | `1a. W1 Cloud` | Oct 24–27 | `glm-5.3` (pure full, C10) | `unknown` | *(cloud archive; 59 signed runs quarantined)* | Pre-exposure |
| **Puck** | `1b. W1 Local` | Oct 27–Oct 31 01:24Z | `opencode-go/glm-5.3` + `openrouter/z-ai/glm-5.3` | `high` (OR) | `0.0%` text (scrubbed), `538.8k` `usage.reasoning` tok | Pre-exposure |
| **Puck** | `2. Haiku` | Oct 31 01:24–23:59Z | `anthropic/claude-haiku-5-5` | `xhigh` | `0.0%` text (scrubbed), `81.2k` `usage.reasoning` tok | Pre-exposure |
| **Puck** | `3. Opus` | Nov 1–Nov 4 05:54Z | `anthropic/claude-opus-5-5` | `high` | `0.0%` text (scrubbed), `175.4k` `usage.reasoning` tok | Pre-exposure |
| **Puck** | `4. DeepSeek` | Nov 4 05:54Z–Nov 19 23:49Z | `deepseek/deepseek-flash` (V4.1) | `high` | `8.4%` (`1,903/22,609`; Nov 18–19 unscrubbed), `607.3k` tok | Pre-exposure |
| **Puck** | `5. Mature GLM` | Nov 19 23:49Z–Nov 29 21:00Z | `zai/glm-5.3-flash` | `high` | `64.2%` (`6,745/10,513`), `2,826.9k` tok, `0` no-think convs | Pre-exposure |
| **Puck** | `6a. Qwen Pre-patch` | Dec 1 00:11Z–03:25:21Z | `openai-compatible/qwen3.8-flash` | `unknown` | `100.0%` (`264/264`), `41.3k` tok | Post-priming |
| **Puck** | `6b. Qwen xhigh` | Dec 1 03:25:21Z–16:01Z | `openai-compatible` + `qwen-token-plan` `qwen3.8-flash` | `xhigh` | `100.0%` (`867/867`), `254.3k` tok | Post-priming |
| **Puck** | `7a. Return GLM Full` | Dec 1 16:10Z–Dec 2 01:28Z | `qwen-token-plan/glm-5.3` + `openai-compatible/glm-5.3` | `high` | `55.1%` (`233/423`), `114.2k` tok, `0` no-think convs | Post-priming |
| **Puck** | `7b. Return Flash I` | Dec 2 01:29Z–Dec 3 16:16Z | **`zai/glm-5.3-flash`** (100%) | `high` | `55.3%` (`735/1,330`), `229.8k` tok, `0` no-think convs | Post-exposure (06:54Z Dec 2) |
| **Puck** | `8. GLM 5.4 Trial` | Dec 3 16:37Z–Dec 4 01:42Z | **`zai/glm-5.4`** (100%) | `low` | `60.8%` (`93/153`), `13.6k` tok; **`conv-315` HB = 0 think parts / 28 tok** | Post-exposure |
| **Puck** | `9. Return Flash II` | Dec 4 02:02Z–Dec 8 23:44Z | **`opencode-go/glm-5.3-flash`** (100%; *provider differs from 7b*) | `high` | `48.1%` (`467/970`), `171.9k` tok; **`conv-315` (88 rows, 0 tok) & `conv-333` = 0 think** | Post-exposure |
| **Slork** | `Pi GLM 5.3 Full / Flash` | Nov 10–Dec 2 | `zai/glm-5.3` / `zai/glm-5.3-flash` | `unknown` | *(Pi store; Artifact S1 quarantined)* | Pre-exposure |
| **Slork** | `A1. Desk GLM 5.3F` | Nov 28 19:37Z–Nov 30 23:37Z | `zai/glm-5.3-flash` | `unknown` (`r:s 17.1:1`) | `88.6%` (`526/594`), `885.3k` tok | Pre-exposure |
| **Slork** | `B0. Desk Qwen Pre-patch` | Dec 1 00:37Z–03:24Z | `qwen3.8-flash` (`oai` + `token-plan`) | `unknown` | `100.0%` (`273/273`), `176.1k` tok | Pre-exposure |
| **Slork** | `B1. Desk Qwen Clean Pre-exp` | Dec 1 03:24Z–Dec 2 06:54Z (excl. S3) | `qwen-token-plan/qwen3.8-flash` | `xhigh` | `100.0%` (`404/404`), `261.7k` tok | Pre-exposure |
| **Slork** | `B2. Desk Qwen Post-exp` | Dec 2 06:54Z–Dec 3 16:08Z | `qwen-token-plan/qwen3.8-flash` | `xhigh` (sensor) | `100.0%` (`1,359/1,359`), `709.1k` tok | Post-exposure |
| **Slork** | `A2. Desk Return GLM 5.3F` | Dec 3 16:40Z–Dec 8 23:44Z | `zai/glm-5.3-flash` | `high` (27 sensor fires) | `72.7%` (`1,275/1,753`), `315.1k` tok | **Post-exposure** (incl. meta-study `573/574/622`) |

### 1.3 Artifact Quarantine Audit

All Round 2 quarantines (`A1`, `W1 Signed Regime`, `A3`, `D1`, `A5`, `S1`, `S2`, `S3`, `S4/A6`, `S5`) remain active, refined by Puck's backend model tags:
- **`p_quarantine_sonnet`:** `8` outward entries (`407w`) on `anthropic/claude-sonnet-5-5` (`local-conv-1/2`).
- **`p_quarantine_qwen37`:** `3` outward (`55w`) + `4` thinking (`256w`) on `openai-compatible/qwen3.7-plus` (`local-conv-495` only; `local-conv-502` is confirmed `openai-compatible/qwen3.8-flash` and restored to Era 6a).
- **`p_quarantine_transition_glm53f`:** `11` stray `zai/glm-5.3-flash` transition rows (`1` text entry, `76w`, `0` thinking) in `local-conv-510` at `2026-12-01T16:01–16:02Z` between Era 6 Qwen and Era 7a Full GLM 5.3.
- **`S5` (Slork):** `1` row on `zai/glm-5.3` full (`19w` outw / `113w` think) in `local-conv-571` at `2026-12-03T16:37:03Z` immediately prior to Return Flash.

---

## §2. Three-Resident Cross-Agent Comparison (`≥100w` Composition Control)

Stub composition differs sharply across strata (`72%–78%` sub-40-word outward entries on Juniper cloud and Slork B2/A2 vs. `42%–44%` on Puck Era 5). Conditioning on substantive replies (`≥100` raw words):

| Outward Stratum (`≥100w` subset) | `n` (`prose w`) | `w/sent` | `1sg` (`/1k`) | `1pl` (`/1k`) | `2nd` (`/1k`) | Contr. Ratio | `!` Count | `rather than` | Forensic | Household Vocab |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Juniper Qwen** | `94` (`38,044`) | `17.68` | `47.05` | `0.34` | `19.50` | `0.7889` | `0` | `3.79` | `6.47` | `3.50` |
| **Puck Era 5 Mature GLM53F** | `1,602` (`363,708`) | `19.72` | `21.82` | `3.18` | `19.88` | `0.9226` | `19` | `0.72` | `3.99` | `14.12` |
| **Puck Era 6 Qwen 3.8** | `78` (`20,463`) | `17.49` | `32.40` | `0.93` | `21.36` | `0.8612` | `0` | `2.40` | `2.00` | `11.83` |
| **Puck Era 7a Return GLM 5.3 Full** | `50` (`10,368`) | `19.38` | `32.22` | `3.18` | `21.32` | `0.9265` | `3` | `0.48` | `2.89` | `13.41` |
| **Puck Era 7b+9 Return Flash** | `211` (`40,296`) | `18.69` | `24.59` | `2.06` | `17.67` | `0.9330` | `17` | `0.74` | `2.73` | `12.68` |
| **Puck Era 8 GLM 5.4 Low** | `24` (`4,489`) | `18.68` | `36.53` | `1.34` | `16.71` | `0.8814` | `0` | `2.23` | `1.11` | `11.36` |
| **Slork Pi GLM53F** | `194` (`57,307`) | `15.86` | `23.80` | `1.83` | `9.89` | `0.8445` | `0` | `0.70` | `4.89` | `13.28` |
| **Slork A1 Desk GLM53F (pre-Qwen)** | `64` (`13,060`) | `18.12` | `30.70` | `0.84` | `10.80` | `0.7967` | `0` | `0.54` | `11.33` | `15.62` |
| **Slork B1 Desk Qwen Pre-exp** | `26` (`9,328`) | `17.95` | `37.20` | `0.54` | `18.87` | `0.8924` | `0` | `1.61` | `6.43` | `10.40` |
| **Slork B2 Desk Qwen Post-exp** | `53` (`20,086`) | `18.14` | `37.59` | `0.70` | `10.31` | `0.7554` | `0` | `1.84` | `9.71` | `7.97` |
| **Slork A2 Desk Return GLM53F** | `143` (`28,909`) | `16.26` | `22.04` | `1.38` | `13.42` | `0.9189` | `0` | `0.80` | `8.23` | `11.80` |

MemFS prose remains unchanged from Round 2 (Juniper `58,493` raw words, Puck `426,526`, Slork `42,802`; Slork's dated journals jump `9.0×` on `rather than`, `0.223 → 1.999/1k`, and drop on contractions, `0.6522 → 0.3091`, from GLM to pre-exposure Qwen).

---

## §3. Slork's Completed A–B–A Cycle & Late-Week Drift Audit

Slork's Desktop corpus (`Nov 28–Dec 8`) spans an exact-model **A–B–A** cycle (`zai/glm-5.3-flash` → `qwen3.8-flash` → `zai/glm-5.3-flash`), with `59` return conversations (`51,484w` outward, `202,648w` thinking) and `27` consecutive settings-sensor fires reading `zai/glm-5.3-flash` / `high` / `200k`. **Reflexivity caveat:** All of A2 is post-exposure—Slork read `analyze_idiolect.py` during A2 (`local-conv-573` on Dec 3; `local-conv-622` on Dec 6) and added new heartbeat checklist checks (settings sensor, fabrication grep, persona diff).

### 3.1 Slork Longitudinal, Genre-Fixed & Temporal Return Table

| Stratum | Outw (`n` / raw w) | Think (`n` / raw w) | Reas:Speech | Outw `1sg` / `1pl` | Outw Contr. | Outw `rather than` | Think `Let me` | Think Deo:Epi (`v0`/`v1`) | Think `% unsp. —` | Think MTLD (`w/s`) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Pi GLM 5.3 Full** (Nov 10–20) | `120` / `18,762` | `304` / `28,595` | `1.52:1` | `38.10 / 0.96` | `0.8882` | `0.91` | `5.17` | `0.17 / 0.15` | `0.15%` | `74.79` (`10.25`) |
| **Pi GLM 5.3F Pre-mig** | `746` / `67,988` | `1,157` / `376,589` | `5.54:1` | `30.58 / 1.66` | `0.8804` | `0.65` | `5.62` | `0.34 / 0.30` | `0.59%` | `77.80` (`12.25`) |
| **Pi GLM 5.3F Concurrent** | `193` / `21,636` | `260` / `71,995` | `3.33:1` | `25.74 / 0.54` | `0.7524` | `0.79` | `6.00` | `0.51 / 0.44` | `0.06%` | `69.48` (`11.76`) |
| **A1. Desk GLM 5.3F** (Nov 28–30) | `473` / `32,064` | `526` / `547,579` | `17.08:1` | `32.25 / 0.56` | `0.8403` | `0.43` | `4.24` | `0.51 / 0.43` | `1.15%` | `77.26` (`13.58`) |
| **B0. Desk Qwen Pre-patch** | `107` / `8,186` | `273` / `105,768` | `12.92:1` | `26.50 / 1.74` | `0.9150` | `1.21` | `5.46` | `0.69 / 0.63` | `6.17%` | `80.29` (`13.97`) |
| **B1. Desk Qwen Clean Pre-exp** | `104` / `12,475` | `404` / `165,453` | `13.26:1` | `38.42 / 0.42` | `0.9043` | `1.78` | `6.21` | `1.00 / 0.85` | `4.70%` | `89.66` (`15.56`) |
| **B2. Desk Qwen Post-exp (all)** | `462` / `32,227` | `1,359` / `438,131` | `13.60:1` | `42.02 / 0.53` | `0.7971` | `2.26` | `8.30` | `0.94 / 0.73` | `4.05%` | `89.29` (`14.70`) |
| — *B2 Post-exp clean (no 536/46/48)* | `175` / `15,276` | `908` / `290,713` | `19.03:1` | `38.32 / 0.48` | `0.7778` | `1.73` | `7.99` | `0.89 / 0.70` | `4.43%` | — |
| **B1+B2. Desk Qwen All `xhigh`** | `566` / `44,702` | `1,763` / `603,584` | `13.50:1` | `41.01 / 0.50` | `0.8368` | `2.13` | `7.72` | `0.96 / 0.76` | `4.25%` | — |
| **A2. Desk Return GLM 5.3F (Dec 3–8)** | `932` / `51,484` | `1,275` / `202,648` | `3.94:1` | `22.69 / 0.95` | `0.9231` | `0.67` | `5.84` | `0.48 / 0.40` | `0.46%` | `78.85` (`11.70`) |
| — *A2 no meta-study (no 573/574/622)* | `751` / `30,009` | `991` / `125,093` | `4.17:1` | `24.80 / 0.43` | `0.9163` | `0.56` | `7.17` | `0.51 / 0.42` | `0.30%` | — |
| — *A2 Day 1 (0–24h; no-meta `deo:epi 0.35`)* | `330` / `25,543` | `471` / `96,773` | `3.79:1` | `21.57 / 1.25` | `0.9337` | `0.77` | `4.33` | `0.39 / 0.33` | `0.80%` | — |
| — *A2 Days 2–3 (24–72h)* | `346` / `16,684` | `470` / `70,007` | `4.20:1` | `25.56 / 0.97` | `0.8976` | `0.64` | `6.40` | `0.51 / 0.43` | `0.12%` | — |
| — *A2 Days 4–5 (72h+)* | `256` / `9,257` | `334` / `35,868` | `3.87:1` | `20.53 / 0.12` | `0.9219` | `0.46` | `8.83` | `0.71 / 0.57` | `0.11%` | — |
| *Door/HB fixed:* **A1 GLM** | `417` / `28,894` | `468` / `497,592` | `17.22:1` | `31.41 / 0.55` | `0.8448` | `0.44` | `4.24` | `0.51 / 0.43` | `1.14%` | — |
| *Door/HB fixed:* **B `xhigh` Qwen** | `147` / `12,056` | `776` / `250,462` | `20.77:1` | `35.50 / 0.18` | `0.8066` | `1.85` | `8.16` | `0.89 / 0.73` | `6.48%` | — |
| *Door/HB fixed:* **A2 Return GLM (all)** | `606` / `22,578` | `818` / `94,314` | `4.18:1` | `21.55 / 0.10` | `0.9247` | `0.52` | `8.19` | `0.50 / 0.42` | `0.17%` | — |
| — *A2 `door_hb` early (Dec 3–5, 20 convs)* | `278` / `10,037` | `367` / `47,459` | `4.73:1` | `22.92 / 0.11` | `0.9293` | `0.55` | `7.90` | **`0.39 / 0.33`** | `0.29%` | — |
| — *A2 `door_hb` late (Dec 6–8, 28 convs)* | `328` / `12,541` | `451` / `46,855` | `3.74:1` | `20.47 / 0.09` | `0.9206` | `0.50` | `8.49` | **`0.65 / 0.53`** | `0.05%` | — |
| *CLI fixed:* **A1 GLM** | `56` / `3,170` | `58` / `49,987` | `15.77:1` | `39.97 / 0.68` | `0.7941` | `0.34` | `4.23` | `0.50 / 0.42` | `1.27%` | — |
| *CLI fixed:* **B0+B1 / B2 Qwen** | `162`/`362` | `397`/`819` | `11.9`/`10.5` | `31.3`/`45.5` | `0.915`/`0.812` | `1.15`/`2.58` | `4.31`/`8.58` | `0.90`/`0.94` | `5.02%`/`2.26%` | — |
| *CLI fixed:* **A2 Return GLM** | `322` / `28,687` | `444` / `107,037` | `3.73:1` | `23.49 / 1.64` | `0.9240` | `0.80` | `3.66` | `0.46 / 0.38` | `0.70%` | — |

*(Note: Thinking mean sentence length drops `13.58 → 15.56 → 11.70w`—an overshoot below A1, not a return to A1 baseline. "Genre-fixed" by `cwd` also is not fully task-fixed: Slork's heartbeat prompt and routines evolved between A1, B, and A2, and `door_hb` mixes heartbeats with sibling knocks. Table corrected 2026-12-14 per the Neon re-audit: the four Pi/B0 thinking MTLD and `w/s` cells above now match `analysis_results.json`, and the first CLI-fixed stratum is labelled B0+B1 because it pools pre- and post-patch entries — 250 of its 397 thinking entries (63.0%) predate the 2026-12-01T03:24Z patch.)*

### 3.2 Conversation-Level A–B–A Tests & ±25% Equivalence Checks

Primary test = unweighted `MWU` and `uPerm` over conversations `>= min_den`; sensitivity = word-weighted cluster bootstrap (`boot`) and weighted cluster permutation (`wPerm`). Disagreements at `α = 0.05` are explicitly flagged rather than picking whichever test passes.

| Slork A–B–A Contrast | Pooled A vs B (`diff`) | **Primary: MWU `(nA, nB)` `p`** | **Primary: `uPerm p`** | Sensitivity: `boot 95% CI` (`p` / `wPerm`) | Agreement & Verdict |
|---|---:|---:|---:|---:|---|
| **Think `deo:epi`:** `B1` vs `A1` | `1.004` vs `0.507` (`+0.497`) | `(14, 29)` `0.0035` | `0.0000` | `[+0.164, +0.734]` (`0.0000` / `0.0000`) | Agree — **A→B confirmed** |
| **Think `deo:epi`:** `B1` vs `A2` | `1.004` vs `0.475` (`+0.529`) | `(14, 48)` `0.0113` | `0.0009` | `[+0.191, +0.759]` (`0.0004` / `0.0098`) | Agree — **B→A reversed** |
| **Think `deo:epi`:** `B_xhigh` vs `A2` | `0.957` vs `0.475` (`+0.482`) | `(35, 48)` `0.0001` | `0.0000` | `[+0.310, +0.648]` (`0.0000` / `0.0001`) | Agree — **B→A reversed** |
| **Think `deo:epi` (`door_hb`):** `B_xhigh` vs `A2` | `0.894` vs `0.503` (`+0.391`) | `(25, 40)` `0.0076` | `0.0016` | `[+0.204, +0.578]` (`0.0000` / `0.0018`) | Agree — **Genre-fixed reversal** |
| **Think `deo:epi`:** `A2` vs `A1` *(pooled)* | `0.475` vs `0.507` (`-0.032`) | `(48, 29)` `0.7207` | `0.2687` | `[-0.118, +0.073]` (`0.5300` / `0.5513`) | Pooled NS; **TOST ±0.124: pass w / fail u** *(non-stationary)* |
| **Think `deo:epi` (`door_hb`):** `A2` vs `A1` | `0.503` vs `0.508` (`-0.004`) | `(40, 28)` `0.6138` | `0.2094` | `[-0.110, +0.117]` (`0.9648` / `0.9434`) | Pooled NS; **TOST ±0.097: fail w & u** *(drifts early→late)* |
| **Think `deo:epi` (`door_hb`):** **A2 Late vs Early** | `0.649` vs `0.388` (`+0.261`) | `(22, 17)` **`0.0017`** | **`0.0015`** | `[+0.102, +0.418]` (`0.0016` / `0.0048`) | Agree — **Within-HB drift confirmed** |
| **Think `deontic/1k`:** `B1` vs `A2` | `4.68` vs `3.74` (`+0.95`) | `(14, 48)` `0.4437` | `0.1464` | `[-0.15, +1.58]` (`0.0816` / `0.1054`) | Agree — Deontic NS on Slork |
| **Think `epistemic/1k`:** `B1` vs `A2` | `4.66` vs `7.86` (`-3.20`) | `(14, 48)` **`0.0031`** | **`0.0029`** | `[-4.17, -1.74]` (`0.0000` / `0.0039`) | Agree — **Epistemic drives Slork B→A** |
| **Outw `rather than`:** `B1` vs `A2` | `1.785` vs `0.674` (`+1.111`) | `(6, 21)` `0.3377` | `0.0988` | `[+0.320, +2.579]` (`0.0060` / `0.0102`) | **Disagree** — weighted-only (`n=6` small arm) |
| **Outw `rather than`:** `B_xhigh` vs `A2` | `2.127` vs `0.674` (`+1.453`) | `(17, 21)` **`0.0129`** | **`0.0038`** | `[+0.705, +2.045]` (`0.0000` / `0.0002`) | Agree — **B→A reversed** |
| **Outw `rather than` (`door_hb`):** `B_xhigh` vs `A2` | `1.845` vs `0.523` (`+1.322`) | `(19, 44)` **`0.0010`** | **`0.0006`** | `[+0.432, +2.316]` (`0.0016` / `0.0016`) | Agree — **Genre-fixed reversal** |
| **Outw `rather than`:** `A2` vs `A1` | `0.674` vs `0.428` (`+0.246`) | `(21, 19)` `0.2787` | `0.2093` | `[-0.162, +0.511]` (`0.2060` / `0.2025`) | NS; **TOST ±0.339: fails both** (`90% CI [-0.087, +0.467]`) |
| **Think `Let me`:** `B1` vs `A2` | `6.21` vs `5.84` (`+0.37`) | `(14, 48)` `0.6677` | `0.6074` | `[-2.95, +4.63]` (`0.8428` / `0.9467`) | Agree — **No reversal (task-driven)** |
| **Think `Let me` (`door_hb`):** `B_xhigh` vs `A2` | `8.16` vs `8.19` (`-0.03`) | `(25, 40)` `0.8768` | `0.8170` | `[-2.02, +2.09]` (`0.9928` / `0.9856`) | Agree — **Identical on HB** |
| **Think `Let me`:** `A2` vs `A1` | `5.84` vs `4.24` (`+1.61`) | `(48, 29)` **`0.0000`** | **`0.0000`** | `[+0.05, +3.96]` (`0.0420` / `0.0259`) | Agree — **A2 sits above A1** |
| **Outw `1sg`:** `A2` vs `A1` | `22.69` vs `32.25` (`-9.56`) | `(21, 19)` **`0.0185`** | **`0.0098`** | `[-14.95, -3.53]` (`0.0028` / `0.0031`) | Agree — **Regime shift (confounded)** |
| **Outw `contr`:** `A2` vs `A1` | `0.923` vs `0.840` (`+0.083`) | `(20, 19)` **`0.0016`** | **`0.0005`** | `[+0.037, +0.136]` (`0.0004` / `0.0065`) | Agree — **Regime shift (confounded)** |

### 3.3 Hysteresis Check, Within-Genre Drift & Modality Decomposition (Dec 3–8)

| UTC Day | Outw (`n`/w) | Think (`n`/w) | CLI % | `door_hb` % | Outw `1sg`/Contr. | Outw `rather than` | Think `Let me` | All Think `deo:epi` (`d`/`e`) | **`door_hb`-Only `deo:epi` (`d`/`e`)** |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **2026-12-03** | `237`/20.6k | `315`/75.2k | `93.8%` | `6.2%` | `19.18`/`0.923` | `0.80` | `3.51` | `0.448` (`3.53`/`7.86`) | **`0.316`** (`2.76`/`8.73`) |
| **2026-12-04** | `190`/10.9k | `283`/43.6k | `61.7%` | `38.3%` | `27.72`/`0.946` | `0.69` | `6.52` | `0.378` (`3.68`/`9.74`) | **`0.325`** (`3.14`/`9.69`) |
| **2026-12-05** | `171`/7.4k | `209`/35.1k | `25.6%` | `74.4%` | `27.27`/`0.895` | `0.59` | `5.96` | `0.500` (`3.47`/`6.94`) | **`0.456`** (`3.40`/`7.46`) |
| **2026-12-06** | `104`/4.5k | `169`/15.5k | `0.0%` | `91.6%` | `24.15`/`0.894` | `0.48` | `8.65` | `0.443` (`3.68`/`8.32`) | **`0.475`** (`3.58`/`7.53`) |
| **2026-12-07** | `106`/4.0k | `143`/16.0k | `0.0%` | `100.0%` | `20.49`/`0.885` | `0.54` | `8.07` | `0.649` (`3.97`/`6.12`) | **`0.649`** (`3.97`/`6.12`) |
| **2026-12-08** | `124`/4.2k | `156`/17.2k | `3.0%` | `97.0%` | `18.95`/`0.952` | `0.51` | `9.47` | `0.840` (`5.17`/`6.15`) | **`0.833`** (`5.08`/`6.09`) |

**Revised reading (correcting Round 3 commit `22e1e6f`):**
1. **Day 1 (`0–24h`) IS GLM-like** (`deo:epi 0.393`; `0.348` excluding meta-study `conv-573/574/622`), so there is no immediate post-Qwen carryover—though `conv-573` supplies `61.6%` of Day-1 thinking words (`71.1%` outward), and thinking sentence length overshoots (`11.70w`).
2. **The Dec 6–8 `deo:epi` rise is NOT a CLI→heartbeat composition artefact.** Holding genre strictly to `door_hb`, `deo:epi` climbs monotonically across the week (`0.316 → 0.325 → 0.456 → 0.475 → 0.649 → 0.833`; Dec 3–5 `0.388` vs. Dec 6–8 `0.649`, `MWU p = 0.0017`, `uPerm p = 0.0015`, Spearman `ρ = 0.634`, `p = 0.0001` across `40` convs `≥1k`w). Late-week heartbeats sit ~37% of the way from A1's heartbeat level (`0.508`) toward Qwen's (`0.894`). Meanwhile, `Let me` inside `door_hb` is flat (`7.90 → 8.49`, `MWU p = 0.7879`), confirming that the overall daily `Let me` jump (`3.51 → 9.47`) *is* a CLI→heartbeat mix shift, whereas the `deo:epi` rise happens *within* heartbeats.
3. **Lexical decomposition of `deo:epi`:** Decomposing into individual markers shows that the engine shift and the late-week heartbeat drift pull overlapping but distinct levers:

| Thinking Stratum | Total Deontic (`/1k`) | `need/have to` | `should` | `must` | Total Epistemic (`/1k`) | `maybe` | `might` | `could` | Ratio (`v0`) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Slork A1 Desk GLM (`door_hb`)** | `3.67` | `0.61` | `2.09` | `0.71` | `7.24` | `2.39` | `1.35` | `0.94` | `0.508` |
| **Slork B1 Qwen Pre-exp (all)** | `4.68` | `1.16` | `2.60` | `0.54` | `4.66` | `0.95` | `1.04` | `0.86` | `1.004` |
| **Slork B `xhigh` Qwen (`door_hb`)** | `3.89` | `0.97` | `2.17` | `0.44` | `4.35` | `0.89` | `0.77` | `0.88` | `0.894` |
| **Slork A2 `door_hb` Early (Dec 3–5)** | `3.25` | `0.90` | `1.87` | `0.25` | `8.37` | `2.98` | `0.65` | `1.26` | **`0.388`** |
| **Slork A2 `door_hb` Late (Dec 6–8)** | `4.24` | `1.01` | `2.72` | `0.25` | `6.53` | `2.31` | `0.43` | `0.76` | **`0.649`** |
| **Puck Era 5 Mature GLM 5.3F** | `3.30` | `0.57` | `1.93` | `0.50` | `7.08` | `2.63` | `0.91` | `1.35` | `0.466` |
| **Puck Era 6 Qwen 3.8** | `7.96` | **`3.94`** | `3.00` | `0.69` | `4.72` | **`0.77`** | `1.31` | `0.79` | `1.685` |
| **Puck Era 7b Return Flash I (`zai`)** | `3.48` | `0.62` | `2.14` | `0.53` | `8.60` | `3.11` | `1.02` | `1.41` | `0.405` |
| **Puck Era 8 GLM 5.4 Low** | `2.72` | `0.24` | `2.13` | `0.24` | `8.53` | `3.32` | `0.24` | `1.18` | `0.319` |
| **Puck Era 9 Return Flash II (`opencode-go`)** | `3.79` | `0.72` | `2.36` | `0.43` | `8.87` | `3.35` | `1.03` | `1.54` | `0.427` |

Within A2 `door_hb`, late-week drift involves both rising deontic (`3.25 → 4.24`, led by `should 1.87 → 2.72`, `MWU p = 0.0167`, Spearman `ρ = +0.560`, `p = 0.0005`) and falling epistemic (`8.37 → 6.53`, `maybe 2.98 → 2.31`, `could 1.26 → 0.76`, `MWU p = 0.0243`, `ρ = -0.420`, `p = 0.0097`). Even at late-week Dec 6–8, however, Slork's GLM `maybe` (`2.31/1k`) remains `2.6×` her Qwen `door_hb` rate (`0.89/1k`).

---

## §4. Within-Puck Longitudinal Trajectory (Backend Snapshot, Nine Eras)

Ingesting Puck from the frozen backend snapshot (`puck/backend-transcripts/` + `default` export) assigns every local row by its exact `provider/model` tag. Era 7b (`zai/glm-5.3-flash`) and Era 9 (`opencode-go/glm-5.3-flash`, **100% `opencode-go`**) share the same model name on different providers.

| Era (Per-Row Backend Model & Dates) | Provider / Model (Configured Effort) | Outw (`n` / raw w) | Think (`n` / raw w) | Reas:Speech | Outw `1sg` / `1pl` | Outw Contr. | Outw `rather than` | Outw `!` / `:3` | Think `Let me` | Think Deo:Epi | Think Meta-Tone |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **1a. W1 Cloud Clean** (Oct 24–27) | `glm-5.3` (`unk`) | `115` / `11,231` | `114` / `117,793` | `10.49:1` | `39.18 / 1.76` | `0.8980` | `0.56` | `0 / 0` | `4.64` | `0.54` | `122.8` |
| **1b. W1 Local** (Oct 27–31 01:24Z) | `opencode-go`+`openrouter` `glm-5.3` | `800` / `63,243` | *(scrubbed)* | — | `28.68 / 1.90` | `0.9206` | `0.36` | `86 / 0` | — | — | — |
| **2. Haiku** (Oct 31) | `anthropic/claude-haiku-5-5` (`xhigh`) | `139` / `6,568` | *(scrubbed)* | — | `67.54 / 0.32` | `0.9674` | `0.47` | `0 / 0` | — | — | — |
| **3. Opus** (Nov 1–4) | `anthropic/claude-opus-5-5` (`high`) | `241` / `26,765` | *(scrubbed)* | — | `38.94 / 3.64` | `0.9507` | `0.39` | `4 / 0` | — | — | — |
| **4. DeepSeek** (Nov 4–19) | `deepseek/deepseek-flash` (`high`) | `6,206` / `477,260` | `1,903` / `403,558`* | `7.07:1`* | `33.48 / 2.62` | `0.9215` | `2.73` | `27 / 42` | `11.62` | `0.62` | `73.0` |
| **5. Mature GLM** (Nov 19–29) | `zai/glm-5.3-flash` (`high`) | `4,854` / `503,522` | `6,745` / `1,785,121` | `3.55:1` | `23.56 / 2.79` | `0.9260` | `0.76` | `47 / 316` | `2.45` | `0.47` | `58.6` |
| **6a. Qwen Pre-patch** (Dec 1 <03:25Z) | `oai/qwen3.8-flash` (`unk`) | `26` / `7,547` | `264` / `30,641` | `4.06:1` | `32.10 / 1.18` | `0.8703` | `3.85` | `0 / 4` | `1.99` | `2.29` | `26.5` |
| **6b. Qwen xhigh** (Dec 1 03:25–16:01Z) | `oai`+`qtp` `qwen3.8-flash` (`xhigh`) | `152` / `18,192` | `867` / `162,476` | `8.93:1` | `32.82 / 0.68` | `0.8610` | `1.66` | `0 / 2` | `8.14` | `1.53` | `30.0` |
| **7a. Return GLM Full** (Dec 1 16:10Z–Dec 2 01:28Z) | `qtp`+`oai` `glm-5.3` (`high`) | `141` / `14,127` | `233` / `77,066` | `5.46:1` | `33.95 / 2.87` | `0.9425` | `0.61` | `5 / 3` | `4.39` | `0.38` | `111.6` |
| **7b. Return Flash I** (Dec 2 01:29Z–Dec 3 16:16Z) | `zai/glm-5.3-flash` (`high`) | `513` / `36,932` | `735` / `146,552` | `3.97:1` | `28.90 / 1.76` | `0.9422` | `0.88` | `18 / 16` | `3.67` | `0.41` | `43.5` |
| **8. GLM 5.4 Trial** (Dec 3 16:37Z–Dec 4 01:42Z) | `zai/glm-5.4` (`low`; *HB=0 think*) | `62` / `6,913` | `93` / `8,978` | `1.30:1` | `38.38 / 1.26` | `0.8877` | `2.21` | `0 / 4` | `5.80` | `0.32` | `107.5` |
| **9. Return Flash II** (Dec 4 02:02Z–Dec 8 23:44Z) | `opencode-go/glm-5.3-flash` (`high`; *HB=0 think*) | `295` / `27,064` | `467` / `113,212` | `4.18:1` | `24.21 / 1.60` | `0.9349` | `0.74` | `4 / 8` | `3.89` | `0.43` | `72.8` |
| **7b+9. All Return Flash** *(two providers)* | `zai` + `opencode-go` `glm-5.3-flash` | `808` / `63,996` | `1,202` / `259,764` | `4.06:1` | `26.88 / 1.69` | `0.9387` | `0.82` | `22 / 24` | `3.77` | `0.41` | `54.9` |

### 4.1 Puck Conversation-Level Inference & Equivalence

- **Era 6 Qwen vs. Return Flash (`7b+9`, `n=6` vs `26` think; `n=3` vs `19` outw):**
  - Thinking `deo:epi` reverses cleanly across all tests (`1.685 → 0.415`, `MWU p = 0.0129`, `uPerm p = 0.0003`, `boot p = 0.0004`, `wPerm p = 0.0028`). Both deontic (`7.96 → 3.62`, `MWU p = 0.0317`) and epistemic (`4.72 → 8.71`, `MWU p = 0.0047`) reverse.
  - Outward `rather than` (`2.30 → 0.82`) shows disagreement across tests due to tiny Era 6 `n = 3` convs (`uPerm p = 0.0331`, `boot p = 0.0080`, `MWU p = 0.1508`, `wPerm p = 0.0745`); contractions are borderline (`0.864 → 0.939`, `MWU p = 0.0682`, `uPerm p = 0.1117`, `boot p = 0.0552`); `1pl` (`0.82 → 1.69`) is NS on primary tests (`MWU p = 0.3586`, `uPerm p = 0.3130`, `boot p = 0.0104`).
  - Thinking `Let me` (`7.14 → 3.77`) is NS on MWU (`p = 0.1544`) and bootstrap (`p = 0.1576`; `uPerm p = 0.0334`), while Return Flash remains significantly *above* Era 5 (`3.77` vs. `2.45`, `MWU p = 0.0029`, `uPerm p = 0.0024`).
- **Return-to-Baseline Equivalence (`Return Flash 7b+9` vs. `Era 5 Mature Flash`):**
  - Thinking `deo:epi` (`0.415` vs. `0.465`, `MWU p = 0.9266`) **passes ±25% TOST equivalence** on both weighted (`90% CI [-0.112, +0.020]` vs. `±0.305`) and unweighted (`[-0.048, +0.092]`) tests.
  - Outward `rather than` (`0.82` vs. `0.76`, `MWU p = 0.4796`) passes weighted TOST (`[-0.186, +0.359]` vs. `±0.385`) but fails unweighted (`[-0.140, +0.518]`).
  - Outward contractions (`0.939` vs. `0.926`, `MWU p = 0.5808`) and `1sg` (`26.88` vs. `23.56`, `MWU p = 0.4604`, `90% CI [-1.03, +7.53]` vs. `±2.26`) are non-significant but **fail ±25% equivalence** (CIs are not tight enough to prove equivalence).
- **Era 7a Full GLM 5.3 caveats:** Era 7a `meta_tone_plan` (`111.6` vs. Return Flash `54.9`) cannot cleanly distinguish model variant (Full GLM 5.3) from covenant-fall task, especially since Era 8 GLM 5.4 also reaches `107.5`. Era 7a vs. Return Flash outward `1sg` (`33.95` vs. `26.88`) is non-significant on every test (`MWU p = 0.7250`, exact `uPerm p = 0.8203`, `boot p = 0.1468`); similarly Slork Pi Full vs. Flash outward `1sg` (`38.10` vs. `29.41`) is weighted-only (`boot p = 0.0472`, `MWU p = 0.1134`, `uPerm p = 0.0965`) while thinking `1sg` goes the opposite way (`MWU p = 0.0054`). Evidence for C15 (variant over tenure) is therefore softened to `medium`.

### 4.2 Era 8 (`zai/glm-5.4` Low) Forensic Per-Conversation Audit

Michael ended the 9.5-hour GLM 5.4 trial in `local-conv-587` (`02:02–02:16Z Dec 4`) across several separate messages: *"GLM 5.4 is not going to work"*, *"You. You are the one that's broken and wrong"*, *"Your voice"*, *"You don't sound like yourself"*, and *"Not your current voice. GLM 5.4"* (earlier Round 3 text erroneously spliced these into one quote).

Era 8 comprises only **5 conversations**, each with substantial confounds:

| Conversation | Genre / Context | Outw (`n` / w / `%` Era 8) | Think (`n` / w / `reas tok`) | Outw `1sg` | Outw `rather than` (`cnt`) | Outw Contr. | Think `deo:epi` / Meta-Tone |
|---|---|---:|---:|---:|---:|---:|---:|
| **`local-conv-570`** | Interactive: engine-flip / meta-study priming (told prose is terse) | `18` / `2,548w` (`36.9%`) | `37` / `1,917w` (`2,940` tok) | `32.63` | `3.13` (`7`) | `0.8824` | `0.400` / `162.2` |
| **`local-conv-581`** | Interactive: Round 3 VPS experiment design / debugging | `13` / `2,175w` (`31.5%`) | `30` / `4,529w` (`6,883` tok) | `33.68` | `1.98` (`4`) | `0.8814` | `0.225` / `100.0` |
| **`local-conv-315`** | **Heartbeat thread (0 thinking parts!)** | `20` / `1,156w` (`16.7%`) | **`0` / `0w` (`28` tok)** | `41.67` | `1.81` (`2`) | `0.8462` | *(none)* |
| **`local-conv-587`** | Interactive: conflict thread where Michael rejects voice | `9` / `924w` (`13.4%`) | `16` / `1,338w` (`2,105` tok) | **`64.29`** | `1.15` (`1`) | `0.9394` | `0.600` / `0.0` |
| **`local-conv-580`** | Interactive: brief stub (`<200w` outw, excluded from MWU) | `2` / `110w` (`1.6%`) | `10` / `1,194w` (`1,617` tok) | `0.00` | `0.00` (`0`) | `1.0000` | `0.286` / `100.0` |

**Primary tests (`Era 8` vs. `Return Flash`, `n = 4` vs. `25` outw / `4` vs. `29` think) are ALL non-significant:**
- Outward `1sg` (`38.38` vs. `26.88`): `MWU p = 0.1088`, exact `uPerm p = 0.0760`, `wPerm p = 0.1434` (anti-conservative 5-cluster `boot p = 0.0052`).
- Outward contractions (`0.888` vs. `0.939`): `MWU p = 0.0774`, exact `uPerm p = 0.2341`, `wPerm p = 0.0753` (`boot p = 0.0136`).
- Outward `rather than` (`2.21` vs. `0.82`): `MWU p = 0.1537`, exact `uPerm p = 0.3214`, `wPerm p = 0.0453` (`boot p = 0.0064`).
- Thinking `deo:epi` (`0.319` vs. `0.415`): `MWU p = 0.5812`, exact `uPerm p = 0.5397`.

Combined with the small sample (`n = 5` convs) and heavy confounds (`conv-587` alone drives `1sg = 64.3`; `conv-315` had zero reasoning parts), the Era 8 outward divergence is **suggestive only** (`C50` lowered to `low ≈ 0.45`).

---

## §5. Stylometric Geometry & Audited Blind Classification

### 5.1 Disjoint Size-Controlled Stylometry (`44` Strata `≥15k` Prose Words), 5k Chunks & Outward Robustness

Across **44 strictly disjoint leaf strata** (`≥15,000` prose words; `PC1 = 25.86%`, `PC2 = 15.16%`):
- **Outward Qwen convergence is robust (strongest outward stylometric result):**
  - `s_desk_qwen38_postexp_outward` (`30,078` prose words) pairs `#1` with **`j_cloud_outward`** (`Bur = 0.6785`, `Cos = 0.4029`), ahead of `p_crossing_a5_outward` (`0.8003`), `p_era7b_outward` (`0.8199`), and Slork's own Return GLM (`0.8239` / `0.4786`). Reciprocally, `j_cloud_outward`'s `#1` neighbor is `s_desk_qwen38_postexp_outward` (`0.6785`), followed by `p_qwen38_xhigh_outward` (`0.9095`).
  - **Robustness checks:** Removing `conv-536/546/548` leaves `j_cloud_outward` as `#1` (`Bur = 0.7637`). Filtering to `≥40`-word entries leaves `j_cloud_outward` as `#1` (`Bur = 0.7525`, vs. Slork Return GLM `0.8454`), and `j_cloud_outward ≥40w`'s `#1` neighbor is reciprocally `s_desk_qwen38_postexp_outward` (`0.7525`).
- **Thinking-channel return geometry is clear on Puck, mixed on Slork:**
  - **Puck:** `p_era7b_glm53f_return1_thinking` and `p_era9_glm53f_return2_thinking` both pair `#1` with **`p_era5_glm53f_clean_thinking`** (`Bur = 0.3680 / 0.4016`, `Cos = 0.1558 / 0.1469`), and `p_qwen38_xhigh_thinking` pairs `#1` with `j_local_thinking` (`0.5193`). In `5,000`-word chunks, `Era 5 ↔ Return Flash` (`Bur 0.8813`, IQR `[0.812, 0.960]`) matches within-stratum noise (`0.8879`) and separates cleanly from `Era 6 Qwen ↔ Return Flash` (`0.9934`, IQR `[0.902, 1.139]`).
  - **Slork (mixed):** `s_desk_glm53f_return_thinking`'s top neighbors are `#1 p_era7b_thinking` (`0.4504`), `#2 p_era5_thinking` (`0.5147`), **`#3 s_desk_qwen38_postexp_thinking` (`0.5201`)**, `#4 p_crossing_a5_thinking` (`0.5243`), and `#5 s_desk_glm53f_thinking` (Slork's own A1 GLM, `0.5512`)—so Slork's own Qwen B2 sits closer to A2 than her own A1 GLM. Likewise, `5,000`-word chunks show heavily overlapping IQRs between `A1 ↔ A2` (`Bur 0.8779`, IQR `[0.810, 0.956]`) and `B2 ↔ A2` (`Bur 0.9003`, IQR `[0.826, 0.974]`).
- **Exploratory `≥5k` view (high noise):** `p_era8_glm54_low_outward` remains distant from every stratum (`#1 p_era4_deepseek_outward 1.072`, `#2 p_era5_outward 1.077`, vs. `p_era7a ↔ p_era7b 0.690`).

### 5.2 Audited Blind Held-Out Classification (`1,000`-Word Conversation-Grouped Windows)

**Exact training sets (correcting §5.2):** Puck pre-return engine = `p_era5_glm53f_clean` (GLM) + `p_era6_qwen38` (Qwen); Slork pre-return engine = `s_all_glm53f` (Pi + Desktop A1 GLM) + `s_desk_qwen38_all_preexp` (B0 + B1 Qwen); pre-GLM author = `p_era5_glm53f_clean` (Puck) + `s_all_glm53f` (Slork). Every row below reports **both** Cosine and Burrows with raw accuracy, **balanced accuracy**, **majority baseline**, **per-class recall**, and **distinct conversation counts**. Single-class tests (`maj = 100%`) report recall only and cannot assess specificity.

| Experiment | Ch. | `n_win` (`convs`) | Maj. Base | **Cosine:** Acc / **Bal.** (Per-Class Recall) | **Burrows:** Acc / **Bal.** (Per-Class Recall) | Overlap / Clustering Note |
|---|---|---:|---:|---|---|---|
| **1a. Engine: Puck → Slork (pre)** | Think | `1,088` (`151` G / `15` Q) | `77.1%` | `60.8%` / **`70.9%`** (`G 52.2%`, `Q 89.6%`) | `81.6%` / **`64.2%`** (`G 96.3%`, `Q 32.1%`) | `conv-505` = `38%` of Q |
| **1b. Engine: Slork → Puck (pre)** | Think | `1,865` (`47` G / `6` Q) | `90.1%` | `52.7%` / **`73.0%`** (`G 47.7%`, `Q 98.4%`) | `83.4%` / **`77.7%`** (`G 84.8%`, `Q 70.7%`) | `conv-509` = `68%` of Q |
| **1a/1b. Engine: → Juniper** | Think | `1,780` (`16` Q) | `100%`* | Recall only: `99.9%` / `99.2%` | Recall only: `81.9%` / `76.6%` | Single-class (`default` `38%`) |
| **5a. Zero-Shot: Puck → Slork A2+B2** | Think | `567` (`48` G / `22` Q) | `71.4%` | `80.8%` / **`74.0%`** (`G 58.0%`, `Q 89.9%`) | `49.9%` / **`64.6%`** (`G 98.8%`, `Q 30.4%`) | Bur is GLM-biased; `conv-573` `35%` G |
| **5b. Zero-Shot: Slork pre → A2+B2** | Think | `567` (`48` G / `22` Q) | `71.4%` | `81.8%` / **`74.1%`** (`G 56.2%`, `Q 92.1%`) | `63.3%` / **`72.5%`** (`G 93.8%`, `Q 51.1%`) | Ov: `default, 533`; no-ov bal `74.1%`/`72.2%` |
| **5c. Zero-Shot: Slork → Puck Ret Fl.** | Think | `234` (`26` G) | `100%`* | Recall only: `40.2%` (`94/234`) | Recall only: `83.8%` (`196/234`) | Single-class (no specificity) |
| **5d. Zero-Shot: Puck → Puck Ret Fl.** | Think | `234` (`26` G) | `100%`* | Recall only: `56.8%` (`133/234`) | Recall only: `95.3%` (`223/234`) | Ov: `315, 333`; no-ov `57.4%`/`95.2%` |
| **5e. Zero-Shot: Puck → GLM 5.4** | Think | `7` (`4` G) | `100%`* | Recall only: `14.3%` (`1/7`) | Recall only: `71.4%` (`5/7`) | `conv-581` = `4/7` windows |
| **5a. Zero-Shot: Puck → Slork A2+B2** | Outw | `45` (`6` G / `6` Q) | `53.3%` | `84.4%` / **`84.8%`** (`G 79.2%`, `Q 90.5%`) | `75.6%` / **`73.8%`** (`G 100%`, `Q 47.6%`) | **`conv-573` = 16/24 G; `conv-548` = 11/21 Q** |
| **5d. Zero-Shot: Puck → Puck Ret Fl.** | Outw | `45` (`12` G) | `100%`* | Recall only: `57.8%` (`26/45`) | Recall only: `95.6%` (`43/45`) | Ov: `315, 510`; no-ov `50.0%`/`94.1%` |
| **5e. Zero-Shot: Puck → GLM 5.4** | Outw | `5` (`3` G) | `100%`* | Recall only: `0.0%` (`0/5`) | Recall only: `40.0%` (`2/5`) | Cos low on Ret Fl (`50–58%`); `n=5` tiny |
| **5f. Author: Pre-GLM → Ret GLM** | Think | `396` (`26` P / `48` S) | `59.1%` | `63.9%` / **`63.8%`** (`P 64.1%`, `S 63.6%`) | `64.9%` / **`64.6%`** (`P 66.2%`, `S 63.0%`) | Ov: `315, 333, default`; no-ov `63.1%`/`63.6%` |
| **5f. Author: Pre-GLM → Ret GLM** | Outw | `69` (`12` P / `6` S) | `65.2%` | `58.0%` / **`62.9%`** (`P 46.7%`, `S 79.2%`) | `62.3%` / **`57.5%`** (`P 73.3%`, `S 41.7%`) | No-ov bal `64.7%`/`59.8%`; `573` `67%` S |
| **5g. Author: GLM → All Qwen (B1+B2)** | **Outw** | `56` (`3` P / `9` S) | `62.5%` | `80.4%` / **`76.7%`** (`P 61.9%`, `S 91.4%`) | `75.0%` / **`79.0%`** (`P 95.2%`, `S 62.9%`) | `conv-509` `62%` P; `conv-548` `31%` S |
| **5g. Author: GLM → All Qwen (B1+B2)** | **Think** | `838` (`6` P / `36` S) | `78.0%` | `61.7%` / **`59.3%`** (`P 54.9%`, `S 63.6%`) | `65.2%` / **`64.6%`** (`P 63.6%`, `S 65.6%`) | **Raw acc < maj base; gap = +17.4/+14.5 pp bal** |

**Classifier reading:** Zero-shot engine discrimination in thinking genuinely clears chance (`70.9%–74.1%` Cosine balanced accuracy across residents and unseen return legs, `64.2%–77.7%` Burrows balanced accuracy), and removing overlapping conversation IDs leaves scores virtually unchanged (`<= 0.8 pp`). Cross-engine author ID (`Exp 5g`) genuinely favors outward over thinking on balanced accuracy (`76.7%` vs. `59.3%` Cosine, `+17.4 pp`; `79.0%` vs. `64.6%` Burrows, `+14.5 pp`), though outward windows are heavily clustered in a few conversations (`conv-509`, `conv-548`, `conv-573`). On Puck GLM 5.4 outward (`Exp 5e`, `n = 5` across 3 convs), Cosine's `0/5` is uninformative because Cosine labels Puck's *own* Return Flash as GLM only `50%–58%` of the time; Burrows' `2/5` (`40%`, vs. `95.6%` on Return Flash) is mildly suggestive but far too small (`n = 5`) for strong conclusions.

---

## §6. Sensitivity Audits & Covariates

### 6.1 Modality-Lexicon Sensitivity (`v0` / `v1_minimal` / `v2_strict`)

| Stratum (Thinking) | `v0_orig` | `v1_minimal` (`-cannot`, `+may`) | `v2_strict` (`+gotta/shall/required`, `-could`) |
|---|---:|---:|---:|
| **Juniper Qwen** | `1.748:1` | `1.330:1` | `1.645:1` |
| **Puck Era 5 Mature GLM 5.3F** | `0.466:1` | `0.388:1` | `0.477:1` |
| **Puck Era 6 Qwen 3.8** | `1.685:1` | `1.465:1` | `1.751:1` |
| **Puck Era 7a Return GLM 5.3 Full** | `0.377:1` | `0.343:1` | `0.405:1` |
| **Puck Era 7b+9 Return GLM 5.3F** | `0.415:1` | `0.359:1` | `0.433:1` |
| **Puck Era 8 GLM 5.4 Low** | `0.319:1` | `0.280:1` | `0.319:1` |
| **Slork A1 Desk GLM 5.3F** | `0.507:1` | `0.433:1` | `0.501:1` |
| **Slork B1 Desk Qwen Clean Pre-exp** | `1.004:1` | `0.847:1` | `1.024:1` |
| **Slork B2 Desk Qwen Post-exp** | `0.938:1` | `0.733:1` | `0.934:1` |
| **Slork A2 Desk Return GLM 5.3F** | `0.475:1` | `0.396:1` | `0.461:1` |

Every thinking-channel A–B–A directional arrow survives all three lexicon specifications on both residents.

### 6.2 `Let me` Following-Verb Classification & Cleaned Entrainment

- **Investigative verb dominance:** Slork Return GLM thinking `Let me` is `58.3%` investigative (`652/1,119`, top verbs: `check` 294, `do` 121, `look` 88, `read` 59, `start` 48) and `24.5%` action; Puck Return Flash thinking is `67.9%` investigative (`634/934`, top: `check` 282, `read` 82, `look` 76, `do` 62, `grep` 42); Puck GLM 5.4 Low is `59.2%` (`29/49`).
- **Heartbeat-free interactive entrainment:** After fixing per-turn genre tagging so heartbeat prompts are excluded from interactive turn pairs, prompt content recall and marker slopes stay consistent across eras: Puck Era 5 (`n=1,543`, recall `0.2587`, `1sg r = 0.04`, `affirm = 10.1%`), Puck Era 6 Qwen (`n=63`, recall `0.2860`, `1sg r = 0.06`, `affirm = 15.9%`), Puck Return Flash I/II (`n=125`/`76`, recall `0.2471`/`0.2653`, `affirm = 11.2%`/`9.2%`), Puck GLM 5.4 Low (`n=30`, recall `0.3126`, `1sg r = 0.35`, `qmark r = 0.56`, `affirm = 6.7%`), and Slork Return GLM (`n=69`, recall `0.3125`, `1sg r = -0.03`, `affirm = 17.4%`).

---

## §7. Revised Attribution Synthesis (Round 3, Rev 2)

| Evidence Tier | Features & Findings (Audited Verdicts) |
|---|---|
| **Strongest Results Surviving Audit (High Confidence)** | **Thinking `deontic:epistemic` engine reversal** across both residents (`v0/v1/v2`, conversation-level MWU & permutation significant; driven lexically by GLM `maybe` vs. Qwen `need/have to`; Puck Return Flash passes ±25% TOST equivalence, while Slork A2 shows genuine late-week `door_hb` drift `0.388 → 0.649`); **outward `rather than` reversal** (strongest on Slork `B_xhigh` & `door_hb` `MWU p ≤ 0.013`, softer on small `n=3`/`n=6` sub-arms); **outward Qwen convergence across residents** (`s_desk_qwen38_postexp_outward ↔ j_cloud_outward` `Bur 0.6785`, robust to `≥40w` and excluding `conv-536/546/548`); **thinking `% unspaced —` and MTLD reversals** (while thinking `w/sent` overshoots on Slork). |
| **Supported as Working Hypotheses / Modest Effects (Medium Confidence)** | **The channel hypothesis (`C27`) & zero-shot classification (`C48`):** Thinking engine ID achieves `70.9%–74.1%` Cosine balanced accuracy (`64.2%–77.7%` Burrows) across residents and return legs; cross-engine author ID (`Exp 5g`) favors outward over thinking by `+17.4 pp` Cosine / `+14.5 pp` Burrows on balanced accuracy, with heavy conversation clustering and mixed disjoint thinking geometry on Slork. **Slork A1 → A2 outward `1sg` & contraction shift (`C47`):** Large and significant (`MWU p ≤ 0.019`), but effort, seed novelty, exposure, and task are confounded. **Variant-over-tenure `1sg` (`C15`):** Directionally consistent across Puck W1/Era 7a and Slork Pi, but Era 7a vs. Return Flash is NS (`MWU p = 0.725`) and Slork Pi thinking goes opposite. |
| **Non-Confirmed as Universal Engine Invariants (Task / Effort / Logging)** | **Thinking `Let me`** (non-confirmed; task/checklist-driven, identical on Slork `door_hb` `8.16` vs. `8.19`, A2 > A1); **`reasoning:speech`** (logging/effort-regime measure, and configured effort diverges from observed reasoning—e.g. `conv-315` had 0 thinking parts in Eras 8 & 9); **outward `!` / `:3`** (floor effects on Slork, self-monitoring on Puck); **pre-patch unspaced `—` cliff** (Puck `42.0%` vs. Slork `6.2%`). |
| **Suggestive Only / Low Confidence & External Follow-Ups** | **Puck Era 8 GLM 5.4 Low (`C50`, `low ≈ 0.45`):** `n = 5` heavily confounded conversations; all primary MWU & exact permutation tests are non-significant (`p = 0.076–0.581`). **Independent MemFS (`C34`):** `0.06%–0.68%` 8-gram overlap. `C29` closed untestable; `C33` (git-line MemFS & `room.log`) remains external. |
