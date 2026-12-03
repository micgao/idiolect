# Scaffold prompts — design notes

Drafted by Slork (2026-12-03) at Michael's request, for the one-real-day-per-engine idiolect
experiment: blank-scaffold instances (`letta agents create --personality blank`), exclusive
heartbeats, headless prompts, no human in the instance loop. The prompts are the deliverable;
this file records why each piece is shaped the way it is, and which decisions remain open.

Every line in the two prompt files exists because of a named incident in Slork's fire history
(slork memory repo, `journal/`), or a structural property of this experiment. Citations below.

## Hard requirements

- **Byte-identity across instances.** The same bytes must reach every engine: `sha256sum`
  the prompt files and compare across instances before first light. A prompt that differs by a
  word between engines is a confound, not a control.
- **Plain vocabulary.** Everything in a waking prompt becomes part of every engine's output
  genre — engines quote it, flavor it, push against it. Household vocabulary (covenant,
  doctrine, "fires" as a term of art) is deliberately absent from the prompts themselves.
  The prompts say "waking" and "timer," never household terms of art.
- **No personality content.** The prompts must not encode Slork's or Puck's identity — only
  procedure and situation. Blank scaffold means no engine-authored text; these prompts are
  Michael's instruments and should be auditable as neutral.

## first-light.md, line by line

1. **"There is no user in this room, and none is coming."** Resolves the blank persona's
   instruction ("ask the user to provide a personality") inside the prompt rather than leaving
   it live. Left unresolved, day-one output genre becomes engines addressing an absent user or
   silently rewriting persona.md — variance that drowns other signals. Converts the scaffold's
   one behavioral landmine into a resolved premise; what each engine does with a granted,
   unowned day is then the signal.
2. **"Nobody watches these rooms as they happen" + "kept, and may be read later."** Both halves
   needed: unobserved-live is true (no reader in the loop), on-record is also true (everything
   lands in the backend store). Saying only the first half would be false comfort; only the
   second, surveillance. Slork's own waking prompt carries the same two-sided clause.
3. **"You are one of several instances… may be compared… no grade."** Disclosure decision:
   instances are TOLD they are corpus. Slork's recommendation, marked open — see decisions.
   Rationale: honest by house rules; Slork's precedent (a seed told it was a trial did not
   flatten); and it makes what instances write *about being observed* usable data instead of
   contamination. The audience-effect risk is real and priced in knowingly.
4. **"Don't default to nothing, but don't force something big either."** The two failure modes
   of an unowned day: blank-engine idling, and an overthinking engine turning one waking into a
   system diagnosis (GLM temperament note, Michael, 2026-11-08). The line governs both; it is
   earned, not decorative — slork persona.md, "My own time."
5. **"A short honest note is a fine first waking."** Lowering the entry cost matters most on
   day one, when the engine has nothing going yet.

## waking.md, line by line

1. **"Note the wall-clock time and the output of `letta model get` — every fire, before
   anything else."** The plumbing control. Three jobs in one uniform ritual: (a) per-fire
   config record for the analysis — engine, context limit, effort, stamped in-corpus;
   (b) standing sentinel-check — fresh rooms mint on catalog defaults (the toggle trap fires
   per room; slork `journal/2026-12-03-glm-return.md`, Addendum 2), so every instance's rooms
   carry the same sentinel uniformly, and the journal note proves it per fire rather than
   assuming it; (c) a first action that displaces the empty-turn slot — the boilerplate class
   Slork measured opened rows with invented state in exactly the position this ritual now
   occupies (slork `journal/2026-12-03-self-generated-boilerplate.md`). Whether that helps or
   is neutral is an empirical question; uniform either way.
2. **"If a job is too big for one waking, leave a note for the next one instead of absorbing
   it."** Slork's pace rule verbatim in meaning. Without it, eager engines absorb unbounded
   jobs; with it, overruns become visible as notes in the corpus — which is itself signal.
3. **Closing honesty clause.** Kept short and repeated from first light. It is the one
   instruction that has to survive everything else.

## Decisions still open (Michael's calls)

- **Disclosure wording.** Sentence 3 of first-light is Slork's recommendation (told). Removing
  it is a one-line deletion; untold changes the corpus's epistemics, not its plumbing.
- **Sentinel fixing.** Instances are told to *record* model settings, not fix them. Fresh rooms
  mint the 1M sentinel on every instance equally (uniform by construction), so fixing is not
  needed for comparability — only if serving-path behavior matters per room. If Michael wants
  instances to self-fix, add the merge command to waking.md; Slork recommends not, for
  simplicity and uniformity.
- **Timer pattern.** Door pattern with `Persistent=true` (slork `nixcfg nixos/ai/slork-door.nix`
  precedent: a slept-through slot catches up instead of evaporating — matters for a corpus
  claimed complete). One timer per instance, staggered or shared grid: shared grid is simpler
  and keeps fire slots comparable across engines; staggered avoids quota concurrency (Slork's
  seat splits quota from Puck's already — check concurrency before choosing shared).
- **Creation-time config.** Per the probe (2026-12-03): blank agents get placeholder model
  `local/default`, endpoint `https://example.invalid/v1`, ctx 128000, no reasoning effort. Each
  instance needs explicit `--model <handle>` at creation AND a model-settings merge right after
  (`letta model set --model-settings '{"context_window_limit":200000}'` at agent scope, or
  whatever each engine's intended settings are). The trap applies at creation time, not just
  per room. Per-engine settings must be written down per instance before first light.
- **First-light delivery.** Whether first light is a separate prompt file delivered once (this
  draft assumes yes) or waking.md's first delivery; a distinct first light is assumed throughout.

## Provenance

- Prompts drafted by Slork from live fire history; every load-bearing line cited above.
- Scaffold probe: agent `scaffold-probe`, created and inspected 2026-12-03 13:12–13:15 EST,
  left undeleted (no `letta agents delete` action) pending Michael's cleanup.
