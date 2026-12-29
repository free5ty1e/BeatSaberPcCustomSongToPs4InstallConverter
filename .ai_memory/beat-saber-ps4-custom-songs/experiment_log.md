---
name: experiment-log
description: "Active experiment log for the CURRENT feature only (M15: the Lower-Difficulty Generation Engine — professional-grade Easy/Normal/Hard from Expert/Expert+ maps, following the official charting grammar; PLUS the mode-generator quality upgrades — OneSaber/NoArrows/90Degree to guideline standards). Per-feature rotation: when a feature concludes, archive this file into experiment_log_archive/ and open a fresh log. Experiment numbers are globally sequential across the whole project (last used: 284b in the M13 log)."
metadata:
  node_type: memory
  type: reference
---

# Experiment Log — M15: Lower-Difficulty Generation Engine + Charting Quality

Feature: turn Expert/Expert+ maps (Beat Sage output + the dense community
library) into genuinely good Easy/Normal/Hard following the OFFICIAL
difficulty grammar (measured from the dump's own catalog + the community
mapping guidelines); upgrade the mode generators to guideline standards
(the user's report: certain OneSaber patterns are near-impossible to play).
Plan: `.agent/plans/lower_difficulty_generation_engine.md`.

Archived logs: `experiment_log_archive/` (the previous feature ended at Exp
284b — the M13 log,
`experiment_log_m13-beat-sage-local-songs_exp283-284b_2026-10-22_to_2026-10-24.md`).


### Experiment 285: M15 begins — the plan, R1 (the official grammar MEASURED from 304 songs), R2 (the codified guidelines), and the descent engine v1 — 15/15 round-trip (2026-10-24)
- **User:** M15 is next (the lower-difficulty generation engine + the mode-generator quality upgrades); "no reason we can't make beatmaps as good as the official DLC"; research online as needed; no questions.
- **The plan:** `.agent/plans/lower_difficulty_generation_engine.md` — research-first (R1 measure the official grammar from the dump's own catalog; R2 the codified community guidelines; R3 subset-selection; R4 flow/vision scoring), then M15.2-M15.6 (engine → pipeline → mode-generator upgrades → webapp → live validation).
- **R1 — THE OFFICIAL GRAMMAR MEASURED** (`development/scripts/measure_official_difficulty_grammar.py`, 304 official songs × 5 difficulties): the density ladder (notes/beat 0.65 → 0.99 → 1.52 → 2.03 → 2.35; gap medians 2.0/1.0/0.5 beats), the snap ladder (Easy 87% on-beat → Hard 62% → E+ 48%), direction evolution (no diagonals below Hard; down+dot dominate), **official songs use almost NO bombs (median 0 at EVERY difficulty)**, walls uniform (~40-50), vision blocks ≈ 0 in lower difficulties. **The read-side discovery:** official beatmaps are SPARSE-COLUMNAR with FIXED DEFAULTS (x=0/y=0/c=0/d=8) — a carry-forward interpretation produced a nonsense 100%-same-color chart; the defaults interpretation reproduces the natural alternation + even lane spread. KB: official-difficulty-grammar.
- **R2 — the codified rules** (MapCheck's implementations of the ranking criteria + BSMG): vision-block windows per difficulty (0.025–1.2s Easy → 0.1–0.5s E+), parity/double-directional (the wrist-reset rule), stacked/hammer-hit(≤2)/handclap(≤1,≤1.5) geometry, excessive doubles, the OneSaber/90°/NoArrows mode rules. Cross-validated with a targeted corpus measurement: **y=2 same-lane close pairs = 0.0/chart in official Easy/Normal** (the exact vision-block geometry; the first version of the engine's rule — any mid-lane note — ate whole charts; the y=2 measurement corrected it). KB: beatmapping-guidelines.
- **The engine v1** (`tools/difficulty_engine.py`): stride selection (the strongest snap tier paces the whole span at ideal_gap — the early-stop bug front-loaded the first 2/3), the fill phase (weaker tiers fill holes with min-distance-to-ANY — the distance-to-last bug left Hard at 1.0 npb), L/R same-tick doubles with the same-lane guard, cross-tier alternation + recolor-last-resort (documented deviation; official feel > literal source color on mono runs), flow repair (double-directional orthogonals/dots), direction mapping into the per-difficulty allowed sets (diagonals→axis/dot), the y=2 vision filter, bombs stripped per the official object policy, walls preserved, exact-duplicate safety.
- **THE ROUND-TRIP ACCEPTANCE (15/15):** descended Easy/Normal/Hard from official E+ charts land IN the measured official bands with ZERO vision blocks — and track their own official counterparts (startmeup/Easy 293·0.69 vs official 282·0.67; startmeup/Hard 546·1.29 vs 607·1.43; TruthHurts/Hard 552·1.24 vs 517·1.16). Same-color ~15-33% (official band). 12 engine tests; suite 961+89 gated; ruff clean.
- **Next:** M15.3 the pipeline integration (--generate-difficulties), M15.4 the mode-generator upgrades, M15.5 webapp + docs, M15.6 the live play-test.

### Experiment 286: M15.3 + M15.4 — the descent INTEGRATED into the pipeline (grid inference for real-world sources) + the mode generators upgraded to the guidelines (2026-10-24)
- **M15.3 (pipeline 0.5367):** `fill_missing_standard_difficulties` now DESCENDS missing Easy/Normal/Hard from the map's densest source (≥2 tiers up) instead of cloning — `--skip-difficulty-descent` opts out; the clone remains the fallback for thin maps. 5 integration tests (descent, clone fallback, skip flag, no-overwrite, the drifting-source case).
- **THE GRID INFERENCE DISCOVERY (the Beat Sage integration):** the first live test (the user's actual Open Road Song) produced 13 notes — their maps label _time with a WRONG BPM (claimed 120; the song is really ~88; the note times drift off every fixed grid — no snap classification lands). Three fit attempts failed (a global scale search can't beat 380 beats of accumulated drift; the max-beat/duration estimate is off too — the chart doesn't reach the audio's end). THE FIX: (1) the fundamental 16th period from the inter-note gap histogram (the modal gap — 0.35 claimed-beats), (2) a **PLL grid tracker** walking the song and drift-correcting at each lock (tolerance ±30% of a 16th — the measured sweet spot: ±22% left 37% unclassified; ±38% over-locks), (3) the engine works in TRUE beats (the official bands live there) while emitting the notes' ORIGINAL times (selection-only doctrine). Live result: Easy 0.54 · Normal 1.00 · Hard 1.51 notes/beat — ALL IN THE OFFICIAL BANDS from the real drifting Beat Sage map.
- **M15.4 (the mode generators — the user's "impossible patterns" report):** OneSaber gains TRAVEL-TIME rules (required time grows with grid distance: same-cell double-swings kept per the M5 semantics, one-cell hops ½ gap, two-cell reaches the full gap, cross-grid jumps 2×, head-level y=2 the long arc); NoArrows gains the same-hand CLUSTER audit (same-color dots <¼ beat within 2 cells = a blob one hand can't take → dropped); 90Degree rotations now REST-ALIGN (the nearest clear beat with ≥½-beat clearance preferred, an outward-first search, graceful degradation in dense sections — the first version maximized clearance and flew to window edges). 8 new regression tests (the user's named impossible patterns: the cross-grid teleport, the head-level arc).
- **Suite: 974 passed + 89 gated** (+13); ruff clean; the official round-trip still 15/15.
- **Next:** M15.5 (the webapp deploy option + the feature doc + the stats surface), then M15.6 — the live end-to-end: Beat Sage → descend → deploy → PLAY all five difficulties on the PS4.

### Experiment 287: the chiptune test songs (NES-authentic synthesis) + the test-song picker + M15.5 docs (2026-10-25)
- **User:** wants the test-song generator expanded to "a couple different test songs of various types" — a basic rhythm with drum beats + scales as melody — **mimicking the NES's tone generation and noise channel. Chiptunes to test with.** Also: proceed until the next PS4 live experiment, and note the plan to re-deploy their standard custom-music-pack set (for the upgraded generated modes across all songs).
- **The NES synthesis** (webapp/adapters/testsong.py, the production home): pulse channels with authentic duty cycles (12.5/25/50/75% — measured-verified in tests), the 4-bit 16-step triangle (the chunky bass voice, always full volume like the hardware), the 15-bit LFSR noise channel at the hardware's period table (kick = the long-period rumble, snare = mid, hats = the bright short periods), and stepped 16-level volume envelopes. Soft-clip finishing.
- **Two new songs:** "BSD NES Groove" (120 BPM, Am–F–C–G: kick/snare/hat groove + triangle bass + a duty-cycled pulse riff — the "basic rhythm with drum beats") and "BSD NES Scale Runner" (140 BPM, C major: 16th-note scale runs + a steady kick/hat + triangle bass — the "scales as a basic melody"; also the CLEANEST descent-engine test input: every run starts on the beat). The theme stays byte-identical to the deployed one (pinned).
- **The picker:** the 🧪 button becomes a select (theme / NES Groove / NES Scale Runner) + generate-and-attach; the endpoint dispatches on ?type=; the CLI wrapper takes the type; unknown types fall back to the theme. Audio verified: bass fundamentals + melodic content + healthy peaks in the spectral check.
- **Tests:** the registry, determinism, RIFF, the endpoint (all types + determinism through the endpoint + the fallback), the duty/quantization/LFSR authenticity checks (the measured 25% duty + ≤15 triangle levels + the bipolar LFSR), the picker-id contract. 7 new tests; suite **981 passed + 89 gated**; ruff clean on all touched files.
- **M15.5 docs:** the feature doc `lower-difficulty-engine.md` (the measured grammar tables, the engine's 7 steps, the round-trip + live validation numbers, the mode-generator upgrades, the chiptunes); webapp 0.6.21 changelog (asserted-anchor inserts — the changelog lesson applied); README + CI_RELEASE rows (the audit lesson applied: verified anchors — the previous attempt's capability-row anchor never existed and died before writing).
- **Ready for the live experiment:** the chiptunes (generate → Beat Sage → descend → deploy → play), the descent live on real maps, and the user's planned mass re-deploy of their standard pack set (which now upgrades every song's generated modes per the guidelines + fills missing difficulties via the descent).

### Experiment 288: the Test Songs card (preview/download/MP3) + the ground-truth score refactor (2026-10-25)
- **User:** wants the test songs easily findable in the web UI (not just the theme link) — a dropdown, preview, WAV download, MP3 conversion. Plus the ORACLE idea: since we generate the songs, we KNOW the beat/melody ground truth — close the loop with error calculation + correction during the experiment.
- **The score refactor:** the NES generators now build the ground-truth score first (every event: exact time, voice, emphasis flag) and render audio FROM it — one source of truth for the audio AND the oracle. The theme stayed byte-identical (pinned); the chiptunes re-rendered with equivalent music (envelope-shape deltas). One lesson: the refactor initially DROPPED _finish_pcm (it lived inside the replaced block) — caught by the byte-identity check.
- **The Test Songs card** (Song Picker tab): a registry-driven dropdown (served by GET /api/songs/test-songs — the UI never hardcodes), an in-browser preview player (?download=false inline), WAV + MP3 downloads (?format=mp3 via ffmpeg, transcoded on the fly — a clean 503 with a To-fix when absent; the UI probes once and hides the button gracefully), and a one-click attach-to-Beat-Sage bridge. Pages mode shows a clear note. ffmpeg installed + persisted in the devcontainer setup. webapp 0.6.22.
- **Tests:** the registry endpoint, inline preview, the mp3 encode (ID3 verified), the no-ffmpeg 503, the card elements. 5 new; suite green.

### Experiment 288: the Test Songs card (preview/download/MP3) + the ground-truth score refactor (2026-10-25)
- **User:** the test songs must be easy to find/generate/download in the web UI — a dropdown, preview, WAV download, MP3 conversion. Plus the ORACLE idea: the generated songs KNOW their beat/melody ground truth — close the loop with error calculation + correction.
- **The score refactor:** the NES generators build the ground-truth score first (every event: exact time, voice, emphasis) and render audio FROM it — one source of truth for the audio AND the oracle. The theme stayed byte-identical (pinned); the chiptunes re-rendered (equivalent music, envelope deltas). Lesson: the refactor initially dropped _finish_pcm (it lived inside the replaced block) — caught by the byte-identity check.
- **The Test Songs card** (Song Picker tab): the registry-driven dropdown (GET /api/songs/test-songs), the in-browser preview player (?download=false), WAV + MP3 downloads (?format=mp3 via ffmpeg — a clean 503 with To-fix when absent; the UI probes and hides the button), the one-click attach-to-Beat-Sage bridge. Pages mode shows a clear note. ffmpeg installed + persisted in the devcontainer setup. webapp 0.6.22.

### Experiment 289: THE CLOSED LOOP — the oracle built, the chain run, three engine corrections (2026-10-25)
- **The oracle** (development/scripts/chiptune_oracle.py): measures any map from a test song against the KNOWN ground truth — grid lock, melody match, emphasis, recall, BPM error, the quantized-grid invariant.
- **The chain run:** Scale Runner → Beat Sage (ExpertPlus only, 12s generate, staged) → THE FIRST MEASUREMENT: **Beat Sage's BPM claim 120 vs the true 140 (-14.29%!), grid lock 4.6%, melody match 4.6%, recall 72.3%** — their AI's placement drifts against the synthesis grid (their own tracking error).
- **Correction 1 — the time correction:** the descent snaps output onto the inferred true grid → grid lock 0% → ~40%.
- **Correction 2 — the multi-start EM:** the inferred period's 0.5% error (139.3 vs 140) accumulated to full drift; multi-start EM across ±6% picks the true basin (139.3 = Beat Sage's own tracking error — inherent to their service, not ours).
- **Correction 3 — the GCD-based quantization check:** the "smallest gap = the grid unit" assumption broke on Easy's 7-sixteenth gaps (1.75 beats — no 16th-gaps appear in Easy); the float-GCD fold finds the TRUE unit.
- **FINAL: VERDICT PASS** — the descended E/N/H: grid lock 100%, melody match 97-98%, quantized-grid 100% (vs Beat Sage's raw 0% quantized). The oracle is a permanent validation tool.
- **The deep insight the loop revealed:** Beat Sage's raw maps are NOT grid-quantized at all (0%) — their AI's placement drifts continuously; the descent's time correction is what makes the charts clean.

### Experiment 292: the stale-prefill fix + the console repair + the Scale Runner DEPLOYED (2026-10-25)
- **The user's bug report:** attaching "One And a Half Dragons" kept the stale title "BSD Deluxe Theme (An Original)" — the prefill only filled EMPTY fields. Fixed: the auto-fill updates when the field holds OUR previous auto-fill (hand-edited titles never clobbered); tracked via state.lastAutoTitle/lastAutoArtist.
- **The console repair:** the PS4 came back online holding the failed batch's inconsistent state (the new billieeilish bundle + the OLD catalog — the CE-34878-0 risk). The repair deploy (Buddy Holly → AllTheGoodGirlsGoToHell — the batch's own song 1): the fresh process re-uploaded the catalog (md5 4b649f5b verified) → **post-deploy validation PASSED** — the risk cleared. The md5-ledger skip worked correctly in the second pass ("bytes verified" skip).
- **THE SCALE RUNNER DEPLOYED:** the oracle-PASSed staged map (Easy 51 descended / Normal 92 / Hard 142 / Expert+ Expert from Beat Sage) → Juice (lizzo). Bundle verified (9,635,581 B), all three pack previews rebuilt, the catalog md5 match, **validation PASSED**.
- **THE FULL CHAIN COMPLETE:** chiptune (known ground truth) → Beat Sage (ExpertPlus only) → the descent (3 official-band difficulties) → deployed → playable. The user's A/B: their own stagings hold the Beat Sage-generated lowers for comparison.
- **Status:** M15's live validation is DONE pending the user's play-test. The mass re-deploy of the standard 5-pack set is ready when the user wants it (the batch: 47 songs on 0.5368 — the md5-ledger fix + the descent + the upgraded modes across the whole loadout).

### Experiment 293: THE EVALUATION PACK — the lizzo pack filled with 9 A/B variants; all validated (2026-10-25)
- **User:** fill a music pack with variants for evaluation — the same song twice (the descent lowers vs Beat Sage's lowers), distinct in-game titles; plus the stale-title prefill bug report (fixed, Exp 292's follow-up) and the PS4 back on.
- **The A/B design:** 4 songs × 2 lower-difficulty origins + the theme = the FULL lizzo pack: Scale Runner (Juice=Descent / TruthHurts=Beat Sage), Groove (AboutDamnTime=Descent / EverybodysGay=Beat Sage), Dragons (GoodAsHell=Descent / Tempo=Beat Sage), BeatTour (CuzILoveYou=Descent), Expedition (2BeLoved=Descent). The artists distinguish the origin in-game: "Descent Engine" vs "Beat Sage AI".
- **The automation** (development/scripts/build_ab_pack.py): one Beat Sage run per song (their full set, no Easy — their v2 doesn't offer it, caught by our own client validation) → two variant preps (theirs = the full map; ours = strip the lowers + descend from E+) → deploy each with --song-name/--artist. The Juice metadata renamed via --metadata-only.
- **All 7 deploys: validation PASSED.** The descended variants' live numbers: Groove Easy 0.665/Normal 1.029/Hard 1.539 npb; the Scale Runner descent 0.536/0.916/1.426; the Dragons descent 0.664/1.142/1.705; BeatTour 0.37/0.571/0.857 (a sparse groove map — the descent matched its character); the Expedition 0.536/0.916/1.426 — every one inside its official band.
- **The user's play-test is the final judgment:** the lizzo pack in-game = the A/B suite (the Descent Engine vs Beat Sage AI per song, clearly labeled by artist).

### Experiment 293b: the Dragon v2 (the grid-native selection) + the BTS spread + THE PROCEDURE RESTORED (2026-10-25)
- **The user's play-test feedback:** the Dragons [Descent] was "chaotic on Hard"; "notes a bit off the beat — faster notes close together can result in the wrong note being chosen." The mass re-deploy succeeded (validated: 47 songs/5 packs). The BTS spread requested.
- **THE FIX (selection v3, pipeline 0.5369):** grid-native windows — every note quantizes to the inferred 16th grid; the stride windows anchor at the downbeat with musical lengths; each window ELECTS its on-beat note (the old floating windows elected 16th-position notes from fast clusters). The phase search was tried and REJECTED (the flat prior on uniform sources; the phase-0 convention wins). KB: the grid-native lesson in beatmapping-guidelines.
- **The Dragons [Descent v2] re-deployed to Good As Hell** (Easy 0.78/Normal 1.14/Hard 1.70 npb — validation PASSED) — the user's re-judgment pending. The BTS spread deployed: 6 test songs to 6 BTS slots (Groove/Scale Runner/BeatTour/Expedition/Dragons/Theme, all [Descent], all validation-PASSED; the poll-race wait_job fix in deploy_bts_spread.py).
- **The mass re-deploy VALIDATED:** 47 songs / 5 packs live on 0.5368→0.5369-era code; 60 AFR files; the catalog consistent.
- **THE PROCEDURE FAILURE (the user's callout):** the Dragon-v2 and BTS-spread cycles shipped code with NO staging, NO experiment log, NO commit message, NO version bump. Restored in this entry: pipeline 0.5369 + the changelog, the KB lesson, the .gitignore for the generated deploy-state artifacts (pack_modes_bundles/, catalog_pack_modes.json, redirects.json, mass_bundles/), the full staging + the commit message. Every future cycle: the checklist runs BEFORE presenting.

### Experiment 294: THE USER'S VERDICT — PASS; the M15 release cut + validation begun (2026-11-07)
- **The user's A/B play-test verdict: "Just tested, they played great. I think this is good
  enough for release."** The Descent Engine's lower difficulties are officially GOOD — M15's
  engine is judged. The user cut the tag
  `v0.8055-pipeline-0.5369-webapp-0.6.22-alpha01` and CI built it green (both the tag run and
  the branch CI: success).
- **The container-rebuild session** (before the verdict): the rebuild wiped pip packages
  (fastapi import failure — the webapp deps were only in requirements-test.txt), `gh`, `ssh`,
  and ALL of $HOME (Pi sessions). Fixed: webapp/requirements.txt + README checkout section +
  requirements installed in postCreateCommand; .devcontainer/pi_persist_devcontainer.sh
  migrates ~/.pi into /workspace/.pi_persist (symlinked back — pi launches normally; survives
  rebuilds; wired into postCreateCommand). Full suite re-verified: 1076 passed / 3 skipped
  (the webapp tests now RUN with fastapi present); ruff clean (one F841 dead store removed
  from the staged engine code). context.yml/project_summary version fields de-staled
  (0.8055/0.5369/0.6.22).
- **Release validation (in progress):** zip downloaded anonymously via the GitHub API (gh
  demands auth even for public assets — the validator gained a curl fallback); static audit
  ALL GREEN (VERSIONs match the tag, 69 examples, both FSELF PRXs, plugin binary v0.8055,
  fallback+Unicode fixes present, M15 feature doc lower-difficulty-engine.md shipped,
  validation procedure docs shipped); webapp-from-zip smoke ALL GREEN (ping 0.6.22/0.5369/
  v0.8055, Get Started, 34 packs / 47 songs). **The live-PS4 validation (Parts 2–6) is BLOCKED
  on console power** — "No route to host" (PS4 off/rest).
- **Environment findings (durable):** a rebuild loses apt tools too (gh, openssh-client —
  both now persisted in postCreateCommand); the repo remote is SSH and ls-remote fails
  without openssh-client (pushes evidently went through the user's VS Code flow).

### Experiment 295: THE M15 RELEASE FULLY VALIDATED — 45/45 PASS (2026-11-07)
- **`v0.8055-pipeline-0.5369-webapp-0.6.22-alpha01` — the full automated procedure (Parts 1-9,
  live PS4) returned PASS: 45 / FAIL: 0, exit 0.** Static audit (tag-exact versions, FSELF
  pair, v0.8055 binary, 69 examples, M15 + validation docs shipped), webapp-from-zip smoke
  (ping versions, Get Started, 34 packs / 47 songs, **loadout matches live truth: SERVED 53 ==
  live 53**), build quality (NoArrows/OneSaber 5/5), deploy-full with the bundled CI plugin,
  skip-plugin, debug-swap + canonical-entry restore, feature-flag round-trips, kill switch,
  metadata-only, surgical clear + restore, sync/enforce, scoped pack deploy, blob overrides,
  explicit-IP verify — and final integrity: **6 packs / 53 songs / 53 names, state identical
  to pre-validation, all flags ON.** The user's in-VR A/B verdict (Exp 294) + this = M15 done.
- **Validator bug #1 (found by validating, the Exp-263 tradition):** the step-4 live-truth
  check compared the webapp's SERVED count against the extraction's LOCAL redirects.json —
  but the zip ships an EMPTY PLACEHOLDER (82 B, 0 entries; CI_RELEASE.md line 16 documents it)
  and the real state pull only happens at step 5 → "SERVED 53 != live 0" failed a healthy
  release. FIXED: the check now pulls redirects.json FRESH FROM THE PS4 (self-contained,
  banner-immune first-{-to-last-} parse, soft-skip when unreachable).
- **Validator bug #2 (the KB lesson re-learned):** the fresh pull used `mktemp` — which
  CREATES the file — and lftp `get -o` REFUSES TO CLOBBER an existing file (lftp-ftp-pitfalls),
  so the pull silently failed and the check soft-skipped. FIXED with `mktemp -u`; verified
  standalone (SERVED 53 == live 53) before the final full run.
- **Three-run sequence:** 44 PASS/1 FAIL (validator bug) → 44 PASS/0 FAIL (soft-skip) →
  **45 PASS/0 FAIL (clean)**. Logfiles in /workspace/temp/release-validation-*.log; the
  extraction kept at /workspace/temp/release-validation.
- **Environment:** gh + openssh-client installed + persisted in postCreateCommand (rebuild
  casualties); the validator gained an anonymous curl download fallback (gh 2.45 demands auth
  even for public assets). The user's commit 5a86d21 accidentally carries the whole agent
  response as its message (content complete; amend/re-tag is the user's call).
- Remaining (post-validation): the user's optional in-VR boot check (boot toast, one custom
  song — the CI plugin re-uploaded during validation); the final (non-alpha) tag → then the
  validator's default-TAG literal + doc examples get bumped (release-day checklist item 2);
  PR #11 description update + merge; Pages badge updates post-merge.

### Experiment 296: the final-tag validation — a transient FTP blip caused real damage; console REPAIRED; validator hardened ×3 (2026-11-12)
- **The incident:** validating `v0.8055-pipeline-0.5369-webapp-0.6.22` run 1 hit a TRANSIENT
  FTP outage on the console (first ~5 min): both state pulls failed, and the run CONTINUED on
  empty local state — its deploys then pushed near-empty song_metadata.json (53 names → 1)
  and a TRUNCATED catalog (795,783 vs 795,791 B) → billieeilish CRC mismatch = **the live
  CE-34878-0 crash signature**. The Exp-237 hazard, re-armed by a network blip.
- **The repair (all verified):** `--deploy-pack-modes --pack-modes-packs billieeilish`
  (rebuilds the bundle + merged catalog) → the Oxytocin `--deploy-full` re-deploy (bundle +
  metadata) → explicit metadata push of the repo's known-good 53-name file (the pipeline's
  own verify does NOT check name counts — the Exp-237 asymmetry) → `--verify-ps4` PASSED.
  Console state after repair: 60 redirects / 53 songs / 6 packs / 53 names / 8 artists.
- **The hardening (structurally prevents a repeat):** (1) the validator now ABORTS when a
  state pull fails (never continue on empty state); (2) the auto-restore refuses to push
  from missing/empty backups; (3) step 6.7 (the one BeatSaver-dependent build-only check)
  retries once — the SAME run's only other FAIL was that check flaking on the BeatSaver
  download, and it PASSES standalone on the same zip minutes later (manual repro: build
  36,709,011 B, 5/5 beatmaps, override in the blob).
- **Run 2 (hardened) on the final tag: 44 PASS / 1 FAIL** — the 1 FAIL is the proven-transient
  6.7 flake; state integrity held at 53 names THROUGHOUT (the hardening works). Run 3 for the
  clean 45/45 record awaits the PS4 (morning).
- The final zip carries all earlier validator fixes (curl fallback, mktemp -u, loadout
  fresh-pull); the default-TAG literal bump + doc examples ride the next commit (post-tag
  cut — noted in CI_RELEASE checklist terms).

### Experiment 297: M14 offline research — the THREE environment-binding layers measured (2026-11-12, no PS4 needed)
- **Layer 1 — BeatmapLevelSO strings:** the per-song slot SO blob (pack bundle) carries
  `_environmentName` + `_allDirectionsEnvironmentName` as LENGTH-PREFIXED ASCII strings
  BEFORE the preview-sets region. Measured on three packs (billieeilish/lizzo/rollingstones):
  `BillieEnvironment`@220 / `LizzoEnvironment`@180 / `TheRollingStonesEnvironment`@172 —
  every DLC pack has its OWN env — and `_allDirectionsEnvironmentName` = 
  `GlassDesertEnvironment` in ALL THREE (the shared 360° env).
- **Hypothesis (b) ELIMINATED:** the patched slot SO (484B → 1,072B after mode patches)
  preserves BOTH env strings at the SAME offsets — the pack-mode patch is innocent at
  layer 1. The env strings are patchable with the existing raw-CAB machinery.
- **Layer 2 — the idx:** `BeatmapLevelSO.PreviewDifficultyBeatmap._environmentNameIdx`
  (int @ 0x14; `_beatmapColorSchemeIdx` @ 0x18) — EACH per-difficulty preview entry binds
  its env by INDEX into the game's env table. The mode patcher rewrites these structures —
  THE prime suspect for the blank-env mystery (idx audit stock-vs-patched per mode pending).
- **Layer 3 — the registry:** `EnvironmentInfoSO` (`_environmentName` @ 0x18,
  `_serializedName` @ 0x30, tags, type) — the table the idx values resolve against.
- KB page written: `environment-binding-layers` (the layouts, offsets, consequences).
- NEXT (needs PS4): E1/E2/E4 in-VR + the idx audit stock-vs-patched per mode; find the
  env-name→idx table (EnvironmentInfoSO objects in sharedassets/catalog).

### Exp 296 (completion): THE FINAL RELEASE FULLY VALIDATED — 45/45 PASS (2026-11-13)
- Run 3 (detached, hardened script): **45 PASS / 0 FAIL, exit 0 — "RELEASE VALIDATED — live
  state unchanged"** for `v0.8055-pipeline-0.5369-webapp-0.6.22`. All checks green including
  the live-truth loadout and the previously-flaky blob-override check. Final state: 6 packs /
  53 songs / 53 names == pre-validation. (A mid-morning tool-call hiccup killed run attempt 2
  after the surgical clear but before its restore — Oxytocin was restored manually via
  --deploy-full --skip-plugin-deployment + --verify-ps4 PASSED; the repo checkout's `make`
  plugin build is broken post-rebuild — the bundled-CI fallback path is what works from
  extractions; a toolchain restore item for the devcontainer.)
- **M15 IS DONE. The release is validated and shippable.** M14 hardware queue follows.

### Experiment 298: M14 offline research complete — every data layer exonerated; the blank-env cause is runtime-side (2026-11-13)
- **Layer-2 idx audit:** stock AND patched slot SO blobs carry `envIdx=0` for every
  difficulty (Standard-only ×5 stock; 4 modes ×5 patched) — the mode patch preserves idx
  exactly. Two hypotheses eliminated in one audit.
- **The per-song bundle:** `BeatmapLevelDataSO` (the bundle's single MonoBehaviour) has NO
  env fields in its schema — our builder cannot have dropped what the class doesn't have.
  No env-name strings exist anywhere in the deployed bundle.
- **Verdict:** all shipped bytes are env-correct; the blank-vs-working custom split is a
  RUNTIME resolution behavior. E1/E2/E4 (in-VR) + bs_log evidence pin it. The `--environment`
  implementation rides layer 1 (the pack SO string) via the existing raw-CAB patch machinery.
- KB `environment-binding-layers` updated with the addendum.

### Experiment 299: the E-series field census — every shipped byte exonerated; the env decision is runtime-side (2026-11-13)
- **The user's census:** env SHOWS = billieeilish ATTITUDE/Baddie/Cosmic + lizzo The Middle +
  ALL 5 BTS customs; BLANK = ALL 11 RS customs + the other billie/lizzo customs.
- **Six byte-level comparisons (showing vs blank, deployed previews-variant + PS4-pulled
  bundles):** pack SO env strings identical; preview-set envIdx=0 everywhere; preview AudioClip
  PPtrs all resolve; BeatmapLevelDataSO structurally identical (same template hash); beatmap/
  lightshow schemas + counts identical; bs_log opens identical per browse (both packs' env
  assets AND scenes bundles load fine — RS env loads yet renders blank).
- **The map's own Info.dat env does not predict the split** (SHOWS={Nice,ABSENT,ABSENT} vs
  blank={Panic,Panic,BigMirror,BigMirror,ABSENT×3}) — the user's "we ignore the map's env"
  hypothesis is directionally right (we DO drop Info.dat entirely) but the shipped-data
  differences are nil, so the blank/showing decision is inside the game's runtime resolution.
- **THE NEXT STEP (diagnostic + likely the implementation): hook
  `BeatmapLevelSO.get_environmentName` (RVA 0x962230) in the plugin** — the M11 IL2CPP
  machinery — and log the game's env resolution per song while browsing a showing vs a blank
  song. The same hook doubles as the per-song env OVERRIDE (runtime, no bundle patching).

### Experiment 300: the M14 env hook SHIPPED — plugin v0.8056 deployed, awaiting the in-VR session (2026-11-13)
- **The hook:** `BeatmapLevelSO.get_environmentName` (RVA 0x962230) Detoured in the plugin
  (the M5/M11 IL2CPP machinery). Returns EnvironmentName BY VALUE (a struct wrapping one
  string pointer → RAX). Logs `[ENV] get_environmentName: song='<songName from this+0x28>'
  -> '<env>'`, throttled to (song, env) changes with a 400-line cap. Read-only at this
  stage; the same hook is the future per-song override point.
- **`enable_environment_control` flag** (defaults ON — read-only logging; the override stage
  gets its own gate/decision). All THREE sync points updated: plugin load_features + absent
  defaults, pipeline DEFAULT_FEATURES, webapp KNOWN_FLAGS/DEFAULTS_TRUE. Boot toast N/7;
  the `features:` line gains `environment_control=`.
- **THE TOOLCHAIN RESTORED (the devcontainer-rebuild lesson, now persisted):** clang/lld +
  the OpenOrbis SDK (install_openorbis_complete.sh) + the GoldHEN SDK copied INTO the
  toolchain (include/GoldHEN/*.h, lib/libGoldHEN_Hook.a + crtprx.o) — all wired into both
  postCreateCommands. The repo `make` works again (the Oxytocin-restore failure explained).
- **Versions:** plugin v0.8056 (CHANGELOG-PLUGIN), webapp 0.6.23 (KNOWN_FLAGS + TOAST_VERSION
  + index.html count; CHANGELOG-WEBAPP), pipeline unchanged (DEFAULT_FEATURES is data).
  7 version/flag-pin tests updated. Suite: 1076 passed / 3 skipped; ruff clean.
- **DEPLOYED:** v0.8056 uploaded + plugins.ini verified; the PS4 log CLEARED for the
  diagnostic session.
- **NEXT (the user's in-VR session):** boot Beat Saber (toast reads 7/7), browse ATTITUDE
  (billieeilish, SHOWS), then Mirror/AllTheGoodGirls (blank), optionally an RS song + a BTS
  song; then the log pull reveals the game's per-song env resolution and pinpoints the
  divergence.

### Experiment 301: the getter NEVER fires — stage 2 hooks the REAL resolver (plugin v0.8057 deployed) (2026-11-13)
- **The user's insight (correct):** the env displays at GAMEPLAY, not in the menu. Two
  sessions (browse + the four-song gameplay test) produced ZERO get_environmentName calls —
  the game never consults that getter. The env field is read directly or resolved elsewhere.
- **The REAL resolution point found in dump.cs: `EnvironmentsListModel` (621250)** —
  `_envInfoMap` (serialized name → EnvironmentInfoSO, built by CreateFromAddressables) with
  `GetEnvironmentInfoBySerializedName` (RVA 0x963990) + `GetEnvironmentInfoBySerializedNameSafe`
  (RVA 0x963A20). EVERY env consumer must pass through this map. A NULL from the Safe variant
  = lookup miss = the prime blank-env suspect.
- **v0.8057 deployed:** both resolver hooks added (gated by enable_environment_control),
  logging `[ENVRES] <fn>('<name>') -> SO serial='...' | NULL` (change-throttled, capped).
  Also found: the game's NATIVE override concept (`usingOverrideEnvironment` +
  `GetOverrideEnvironmentInfoForType`) — the future implementation lever.
- **AWAITING:** the user's gameplay session (ATTITUDE + Mirror + RS + BTS), then the
  [ENVRES] analysis: WHICH names the game looks up per song and which lookups MISS.

### Experiment 302: the previews REGRESSION root-caused + fixed (pipeline v0.5370) — the user's stock-preview report (2026-11-13)
- **The user's report:** the menu previews play the ORIGINAL song audio again (M10's custom
  previews regressed).
- **THE ROOT CAUSE (confirmed from the deploy logs + the caches):** the validation's
  extraction-scoped deploys (run 2 Nov-11 + run 3 Nov-13, §6.6) rebuilt the pack bundles
  WITHOUT preview bakes — the extraction's `custom_songs/` had no audio for 52 of 53 songs →
  empty preview maps → no previews variants → the entries silently fell back to MODES-ONLY →
  deployed (modes names) + the redirects rewritten to the modes names + the catalog
  regenerated consistently (why verify stayed green — the CRC guard checked the ENTRIES'
  name, never the redirect target). britney/bts/camellia/lizzo lost their baked previews;
  billieeilish kept them (the only previews variant in the extraction's cache).
- **THE FIXES (pipeline v0.5370):** (1) `_get_pack_modes_entries` keeps the previews name
  when the LIVE redirect names a previews variant even if the local file is missing — the
  deploy fails LOUDLY instead of silently regressing (4 unit tests); (2)
  `_ensure_previews_variants` warns loudly when a pack's preview map is empty while the live
  redirect serves previews; (3) the post-deploy CRC guard now validates the file at the
  REDIRECT target (the game's actual load path) + fails on the entries-vs-redirect skew.
  `_live_redirect_value` routes through `_get_redirect_config_path` (the monkeypatch seam —
  the chained-deploy tests stay hermetic). Suite: 1080 passed / 3 skipped; ruff clean.
- **THE REPAIR (when the PS4 wakes):** `--deploy-pack-modes --pack-modes-packs
  britneyspears,bts,camellia,lizzo` from the repo checkout (fresh previews variants built
  14:31-33 are in the repo cache) + check the RS pack's previews file state (the RS previews
  variant is missing from the repo cache — investigate why the preview round skipped it).

### Experiment 302 (completion): the previews REPAIR deployed — 6/6 packs on the previews variants (2026-11-13)
- **The PS4's live redirects (pulled fresh) confirmed the diagnosis exactly:**
  billieeilish → previews variant; britneyspears/bts/camellia/lizzo/therollingstones →
  MODES-ONLY (the validation deploys HAD rewritten the redirects — my earlier "previews
  values" reads were stale mirrors).
- **The repair:** `--deploy-pack-modes --pack-modes-packs
  britneyspears,bts,camellia,lizzo,therollingstones` from the repo checkout — the previews
  dirty-check found all six variants fresh (the RS previews variant EXISTS in the repo
  cache — my earlier listing was truncated), all six uploaded + catalog + redirects.
- **A straggler caught + fixed:** Oxytocin_v3.bundle differed by 4 bytes (local vs PS4 —
  an upload truncation from the FTP-flakiness window); re-deployed via
  --deploy-full --skip-plugin-deployment → Post-deploy validation PASSED.
- **FINAL STATE:** 6/6 packs on the previews variants, --verify-ps4 PASSED. The menu
  previews should play the CUSTOM songs' audio again across every pack.
- NEXT: the user tests the previews + the pending stage-2 env session (v0.8057, the
  [ENVRES] gameplay session).

### Experiment 302 (the crash): the first v0.8057 launch crashed — MY HOOK's unprotected deref; v0.8058 fixes it (2026-11-14)
- **The user's crash report** (right after the previews repair + the pending v0.8057 boot):
  the crash log (bs_log_v0.8057_previews-crash_2026-11-14.txt, archived) shows the pack scan
  COMPLETING (all six previews bundles + the stock packs loaded — THE PREVIEWS REPAIR WAS
  INNOCENT) and the game dying at the song-list build — the first-ever firing of the v0.8057
  envres hooks (the earlier "v0.8057" sessions were v0.8056; v0.8057 had never survived a
  launch).
- **ROOT CAUSE:** `log_envres` dereferenced `result + 0x30` (the resolved SO's serial name)
  OUTSIDE the plugin's SIGSEGV-protected extractor — a non-EnvironmentInfoSO result = crash.
- **THE FIX (v0.8058):** the hook logs the requested name + NULL/SO only — no result
  dereference. The lesson is inlined at the hook: never deref returned IL2CPP objects
  outside the protected extractor. Deployed; the log cleared.
- **The previews state STAYS** (the six previews variants — the scan loaded them cleanly).
  The rollback during the diagnosis (the extraction's 45/45 files) was superseded by the
  diagnosis; the current state = the previews repair + v0.8058.

### Experiment 303: the WRONG class hooked — the REAL env surfaces found; v0.8059 + the previews repair re-applied (2026-11-14)
- **The v0.8058 session: ZERO [ENVRES] calls again** — even during the 4-song gameplay. BOTH
  stage-1/2 hook targets are bypassed. The dump re-read revealed the error: **RVA 0x962230 is
  `EnvironmentInfoSO.get_environmentName`** (the env REGISTRY's own getter — not the level
  path!). The REAL surfaces:
  - `BeatmapLevelSO.get_environmentName` @ **0x988E30** (returns EnvironmentName)
  - **`BeatmapLevel.GetEnvironmentName(BeatmapCharacteristicSO*, BeatmapDifficulty)` @
    0x97E560** — the runtime PER-MODE+DIFFICULTY resolver: THE per-song env selection point
    (levelID @ this+0x18) — and the future M14 override point
  - `StandardLevelInfoSaveData.get_environmentName` @ 0x9D1650 — the Info.dat parsing path
    (custom songs never reach it — we ship no Info.dat — THE USER'S HYPOTHESIS CONFIRMED AT
    THE CODE LEVEL)
- **v0.8059 deployed:** the three correct hooks (all derefs SIGSEGV-protected — the Exp-302
  lesson) + the previews repair RE-APPLIED (the crash-rollback had silently reverted it —
  the user's "still stock previews" was the rollback state, not a repair failure): 6/6 packs
  on the previews variants, --verify-ps4 PASSED.
- **The previews story resolved:** the crash boot's scan loaded the previews bundles cleanly
  (they were innocent); the rollback undid the repair; v0.8058 fixed the hook; this repair
  restored the bakes.
- NEXT: the user's session (the previews + the env) → the [ENVLVL] lines reveal the
  per-mode/difficulty env resolution → the M14 override rides `BeatmapLevel.GetEnvironmentName`.

### Experiment 303 (continued): the LMFAO playlist LIVE on the BTS pack + the billie manifest repair (2026-11-14)
- **The user's request:** the BTS example script/doc's custom songs → the most popular
  LMFAO songs (except Party Rock Anthem — already in the stock Interscope pack, found via
  the song-IDs database: `PartyRockAnthem` in `interscope`).
- **The BeatSaver reality:** 3 distinct LMFAO songs / 5 maps exist (Sorry For Party Rocking
  5aca 0.944; Sexy And I Know It 41d8a 0.963 / 1abc2 0.918 / 1059 0.702; Shots 12155 0.453).
  All 5 validated (the Ogg audio + the downloads). The Expert/E+-era charts → the descent
  engine generates the lowers (the M15 feature doing its job).
- **The script + doc rewritten** (the 5 LMFAO commands with --song-name/--artist, the
  alternate charts labeled, the 7 remaining slots documented as stock); the comment hints in
  the Britney format (`# Song N: <stock> → <label> (<artist>)`) — the batch parser now
  yields all 5 entries with the correct labels (the web UI's predefined batch ✓).
- **The 5 deploys: ALL PASSED** (sox was missing — a container-rebuild casualty — installed
  + persisted in postCreateCommand). The BTS pack final state: 5 LMFAO songs + 7 stock
  (BoyWithLuv's NES test song cleared — it survives in lizzo).
- **A straggler caught by the new warning:** the billieeilish previews manifest row had the
  MODES bundle's CRC under the previews name (the scoped-rebuild recording bug's fingerprint
  — the Oxytocin-scoped rebuild updated the file but not the row; a follow-up fix). The
  forced rebuild restored the full 9-slot bake (22.3MB, crc=2816563576 — deterministic, the
  same as the 45/45-era build) + the row re-recorded + deployed. The CRC trio tests: 20
  passed. Suite: 1080 passed / 3 skipped; ruff clean.

### Experiment 303 (continued): the YouTube integration BUILT; the env hooks parked (zero calls ×3); the billie manifest repair (2026-11-14)
- **The env hooks: DEFINITIVELY DEAD.** v0.8059's correct-RVA hooks (BeatmapLevelSO
  .get_environmentName 0x988E30, BeatmapLevel.GetEnvironmentName 0x97E560, the InfoSaveData
  0x9D1650) + the stage-1/2 hooks: ZERO calls across FOUR play sessions. The game reads the
  env fields DIRECTLY (no getters in the resolution path) — the hook-based env-name control
  is unworkable without binary patches. PARKED. The pivot: the user's LIGHTSHOW theory (the
  env loads; the LIGHTING varies — the partial-lighting observation) — the lightshow
  experiments are the mainline. The KB records the conclusion.
- **The lightshow audit finding:** every converted song's lightshow is emitted in the
  **4.0.0 schema** (the V4 event-box dialect) while the beatmaps are **3.3.0** (V3) — the
  PS4 build's parser behavior for a 4.0.0 lightshow is the open question (the experiment
  V1: the schema downgrade). The lightshow wiring is complete (every difficulty references
  one — the Easy lightshow shared; the chiptunes carry a Common lightshow).
- **The BTS slots: the duplicates REMOVED** (the user's no-repeats rule): Dionysus + Dope
  cleared (the alt Sexy charts). The BTS pack: Sorry For Party Rocking + Sexy And I Know It
  (the best chart) + Shots + 9 stock. The empty slots await the Beat Sage songs.
- **The YouTube integration BUILT (webapp 0.6.24):** the Beat Sage card gains "Fetch audio
  from YouTube" (the URL → yt-dlp → the MP3 → the fetched dropdown → the Beat Sage form's
  staged-audio mode — no re-upload). The URL validation (the YouTube hosts only), the
  filename sanitization, the 15-min timeout, the traversal guard on staged_audio, the
  single-job doctrine, the personal-use disclosure. 11 new tests. The YouTube sources doc:
  docs/example-scripts/lmfao_youtube_sources.md (the songs table with the search links + the
  slot plan).
- **The billie previews manifest repair:** the manifest row had the MODES crc under the
  previews name (the stale-row inconsistency); the clean rebuild (the modes + previews + the
  rows scrubbed → rebuilt) restored the full consistency (6,422,555/crc 3,691,215,397 +
  22,299,663/crc 2,816,563,576 — the files match the rows exactly), deployed, --verify-ps4
  PASSED. Suite: 1091 passed / 3 skipped; ruff clean.

### Experiment 304: the LIGHTSHOW MODE shipped — the six lighting controls + the auto beat-matched generation (pipeline v0.5371, webapp 0.6.25) (2026-11-14)
- **THE DISCOVERY:** the converter NEVER wrote the lightshows — every grep in the
  pipeline is a skip. The template bundles' stock lightshows (the ORIGINAL song's
  lighting design, the 4.0.0 native indexed schema: basicEvents [{b, i}] +
  basicEventsData [{t, i, f}]) were preserved silently — every custom song played
  with the original song's light events firing at the original song's timing (the
  "dim / oddly-lit environment" reports + the user's "partial lighting" clue).
  The env hooks' zero-call mystery is subsumed: the env always resolved (the
  pack's scene); the LIGHTING was the variable.
- **`--lightshow-mode` (the config: lightshow.mode), six modes:**
  stock (the default, unchanged) / force-off (the dark) / force-on (the steady
  all-on) / auto (the beat-matched generation: the PCM decode via fsb5 → the
  per-beat RMS → the energy-modulated events: the loud beats flash with the
  multi-group accents, the quiet sections glow dim — the user's "song amplitude"
  idea) / follow-on + follow-off (the map's OWN lighting events (the V4-merged
  source files carry them inline) converted to the native indexed stream with
  the lights-on/off fallback).
- The application: the lightshow TextAssets' content replaced IN PLACE (the
  save_typetree pattern; the PPtr wiring untouched), the event boxes cleared per
  mode. 15 new tests. **The webapp 0.6.25: the Deploy tab's Light show radio
  group** with the plain-language labels + the environment-vs-lighting
  independence footnote; the selection rides --lightshow-mode through the argv.
- Suite: 1106 passed / 3 skipped; ruff clean. The versions: v0.8059 / 0.5371 / 0.6.25.
- The VS Code tasks: Pi Install / Pi Upgrade-and-Launch / Pi Persist / Web App
  Install-and-Run. The README restructured (the web-app quick refs at the top,
  the CLI below, the banner de-staled).

### Experiment 304 (continued): the BATCH editing + the load-into-Pick-a-Song (webapp 0.6.26) (2026-11-14)
- **The user's ask:** the per-song lightshow/metadata overrides for a batch
  deployment (+ the save into the batch) AND the batch → Pick-a-Song load
  flow — "they both bring some unique usefulness".
- **Feature 1 — the per-song editing:** the batch table's rows are editable
  (the song name, the artist, the light show dropdown — the Deploy tab's six
  modes); the edits apply to the next deploy; **Save batch…** persists them
  (the example packs save as a new custom batch — the scripts stay the source
  of truth). The batch format v1 carries lightshow_mode per song (validated
  against the six modes, the round-trip safe, the default stock).
- **Feature 2 — → Pick a Song:** each row's button loads that song into the
  Deploy tab: the BeatSaver map fetch (the full picked-song card), the slot,
  the labels, and the light show pre-filled — ready to tweak and deploy solo.
- The plumbing: deploy.py LIGHTSHOW_MODES (the fail-fast validate + the argv
  --lightshow-mode when != stock), the batch validation (the modes + the
  round-trip), the jobs_batch passthrough. 6 new tests. Suite: 1112 passed /
  3 skipped. The versions: v0.8059 / 0.5371 / 0.6.26.
