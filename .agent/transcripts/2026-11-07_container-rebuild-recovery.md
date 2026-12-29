# Session — 2026-11-07: container-rebuild recovery + Pi session persistence + webapp checkout deps

Branch: `feature/lower-difficulty-generation-engine`. New session after the user's devcontainer
rebuild wiped home-dir state (Pi sessions lost). Continuation of M15 (plan:
`.agent/plans/lower_difficulty_generation_engine.md`; transcript of the M15 feature work:
`.agent/transcripts/2026-10-24_m15-lower-difficulty-engine.md` — Cycle 8 / Exp 293b there was
staged but never committed or summarized).

## User's asks (this session)
1. Get up to speed from: uncommitted changes + last commits + the M15 plan + KB index +
   AGENTS.md + introduction.md; figure out where the previous agent left off (staged changes
   present, but no summary / commit message survived).
2. Build `pi_persist_devcontainer.sh`: auto-detect Pi's state in the user folder, migrate it
   into the workspace (`.pi_persist`), and symlink home → workspace so `pi` launches normally.
3. (mid-session) Web app fails to start after rebuild: `ModuleNotFoundError: No module named
   'fastapi'` — requirements unclear for a repo checkout; README only covers the release
   artifact — fix + document.

## Where the previous agent left off (reconstructed)
- Last commit `e36791e` = Exp 293 (the evaluation pack; the lizzo A/B suite). Its quoted user
  response contained the Dragon report: "chaotic on Hard… notes a bit off the beat… faster
  notes close together can result in the wrong note being chosen", plus: validate the user's
  5-pack mass re-deploy, then spread the test songs over the BTS pack.
- The STAGED (uncommitted) changes = Exp 293b (Cycle 8), fully documented by that agent in
  experiment_log / transcript / KB / changelog before staging: the grid-native selection v3
  (`tools/difficulty_engine.py`, pipeline 0.5369 — quantize-first, the phase search tried and
  rejected), `deploy_bts_spread.py` (6 BTS deploys, the wait_job poll-race fix), the
  .gitignore for deploy-state artifacts, docs. The Dragons [Descent v2] re-deployed to Good As
  Hell (validation PASSED); BTS spread deployed (all PASSED); mass re-deploy validated
  (47 songs/5 packs). The user's RE-JUDGMENT is still pending → then the M15 release.
- Gaps the previous agent left: `project_summary.md` Status line stale (still M13-era),
  `context.yml` top version fields stale (plugin 0.8054 / pipeline 0.5364 vs actual
  v0.8055 / 0.5369), a ruff F841 dead store (`span_q`) in the staged engine code, and no
  commit message handed over.

## This session's work

### 1. Orientation
- Read the plan, staged diff, last commit bodies, transcript, KB index, HANDOFF.md (stale —
  2026-08-25 Exp-197-era, not current), project_summary, context.yml.

### 2. Webapp deps (the user's error)
- Root cause: the container rebuild wiped pip installs; the webapp runtime deps (fastapi,
  uvicorn, python-multipart) exist only inside `beat_saber_deluxe/requirements-test.txt`
  (the release zip ships that file AS its requirements.txt — CI line 252), and README §3.1b
  showed no install step for repo checkouts.
- Also found `/home/vscode/.local` root-owned (rebuild artifact) — chowned back to vscode
  (the container's own setup_devcontainer.sh does exactly this at creation), then:
  `pip3 install --break-system-packages -r requirements.txt -r beat_saber_deluxe/requirements-test.txt`
  → all imports OK, `from server import app` OK.
- NEW `beat_saber_deluxe/webapp/requirements.txt` (runtime-only: fastapi/uvicorn/
  python-multipart, header pointing at requirements-test.txt for dev).
- README §3.1b: added the "From a full repo checkout" install block (webapp-only and
  everything variants).
- BOTH devcontainer postCreateCommands (`.devcontainer/standard|openorbis/devcontainer.json`)
  now install the project requirements on rebuild (persisted toolset per the rules).

### 3. Pi persistence (`.devcontainer/pi_persist_devcontainer.sh`)
- Design: migrate ALL of `$HOME/.pi` (166MB: agent/{sessions,auth.json,settings.json,
  models-store.json,bin,install}) into `<ws>/.pi_persist`, then `ln -s` home → workspace so
  `pi` works with no special params/env changes (PI_MANAGED_INSTALL_ROOT etc. resolve through
  the link).
- Modes: already-persisted (idempotent exit; folds newer session files from any
  `.pi.pre-persist-*` backups — a running pi keeps its fd on the OLD session file after the
  swap) / restore-after-rebuild (symlink only) / migrate (copy → backup-rename → symlink) /
  merge (rsync home over target: fresh install wins conflicts, old sessions preserved) / seed.
- Nothing deleted: original renamed to `~/.pi.pre-persist-<ts>`; undo line printed.
- Auto-adds `.pi_persist/` to the workspace .gitignore (auth.json = credentials — never commit).
- Wired into BOTH postCreateCommands (after the pip installs) so rebuilds restore the link
  automatically; header says: RUN ONCE MORE BEFORE REBUILDING (the backup lives in $HOME,
  which the rebuild wipes).
- RAN it live: migrated 166MB / 1 session; verified the live session file readable+growing
  through the symlink; `.gitignore` got the `.pi_persist/` line.

### 4. Docs currency + lint gate
- `context.yml`: plugin_version 0.8054→0.8055, pipeline_version 0.5364→0.5369 (short
  0.5369/0.5368/0.5367 notes prepended, history kept).
- `project_summary.md`: Status line refreshed to M15-current (Exp 293b state, re-judgment
  pending, the Cycle-8 checklist note, this session's env items).
- ruff F841 in staged `tools/difficulty_engine.py` (dead `span_q`) REMOVED; re-ran
  tests/test_difficulty_engine.py: 17 passed.
- FULL SUITE: 1076 passed, 3 skipped (10m07s) — larger than the historical 948+87 because the
  webapp tests now RUN with fastapi installed. ruff tools/+tests/ clean.

## Key findings (durable)
- A devcontainer rebuild loses: pip packages AND `$HOME` (Pi sessions/auth). The webapp
  runtime deps must be installed from requirements files, now wired into postCreateCommand.
- Release-zip requirements.txt = requirements-test.txt (CI copies it); repo checkouts now
  have webapp/requirements.txt (runtime) + root requirements.txt (pipeline).
- Pi keeps an open fd on the live session file → after the persist swap, the session tail
  keeps writing into the backup dir; the script's Case-1 fold + "run before rebuild" note
  handle it.

## Files changed (this session)
- NEW: `.devcontainer/pi_persist_devcontainer.sh`, `beat_saber_deluxe/webapp/requirements.txt`
- MODIFIED: `README.md` (§3.1b checkout setup), `.devcontainer/{standard,openorbis}/devcontainer.json`
  (postCreate: requirements + pi persist), `.agent/context.yml` (versions), `.agent/project_summary.md`
  (status), `.gitignore` (`.pi_persist/` via script), `beat_saber_deluxe/tools/difficulty_engine.py`
  (ruff F841 dead store out)
- STAGED-BY-PREVIOUS-AGENT (Exp 293b, left intact): context.yml milestone, KB
  beatmapping-guidelines, M15 transcript, experiment_log, .gitignore M15 entries,
  CHANGELOG-PIPELINE (v0.5369), VERSION, deploy_bts_spread.py, difficulty_engine.py (now also
  carries the F841 fix).

## Next steps
1. User: commit (two suggested commits: Exp 293b feature work — already in the index, plus
   this session's env-recovery work) + re-judge the PS4 A/B: Good As Hell [Descent v2] vs
   Tempo [Beat Sage] + the BTS 6-song spread.
2. Then: the M15 release (tag + validation per the release procedure).
3. Optional cleanup: stale untracked HANDOFF.md (Exp-197-era) can be deleted.

## Cycle 2 — the user's verdict + the M15 release validation (Exp 294)

- **User: "Just tested, they played great. I think this is good enough for release, please
  validate the new tag / release I just created — watch github for the build completion and
  then download and thoroughly validate the release, the tag is
  `v0.8055-pipeline-0.5369-webapp-0.6.22-alpha01`."** → M15 ENGINE VERDICT: PASS.
- Commit mishap found: the user's commit 5a86d21 carried the WHOLE agent response as the
  message (both suggested messages + next steps + the user's reply). Content is right;
  message is garbled — flagged to the user (amend + re-tag is their call; I cannot run git
  writes). Commit 2 (env-recovery files) is still uncommitted: README, project_summary,
  devcontainer ×2, pi_persist script, webapp/requirements.txt, this transcript.
- Tag IS on GitHub (pushed via the user's VS Code flow — this container's CLI git can't SSH:
  openssh-client was a rebuild casualty; now installed + persisted). gh was missing too —
  installed + persisted; gh 2.45 demands auth even for public release downloads → the
  validator script gained an anonymous curl fallback (bash -n OK).
- Build status via the public API: tag run 42754489773 completed SUCCESS (+ branch CI success).
- Zip downloaded (1,211,517 B — exact API size match) → extracted → STATIC AUDIT ALL GREEN
  (VERSION 0.5369 / webapp 0.6.22 / 69 examples / FSELF pair / v0.8055 binary / no-prompt /
  bundled-plugin fallback / Unicode fix / M15 + validation docs shipped).
- Webapp smoke from the zip ALL GREEN (ping versions, Get Started ×4, 34 packs / 47 songs).
- **Live-PS4 validation BLOCKED: PS4 off ("No route to host").** Asked the user to power it
  on; the full automated run (`release-validation-test-procedure.sh --log <TAG>`) fires the
  moment it's up. Exp 294 logged; project_summary refreshed.

## Cycle 3 — THE M15 RELEASE VALIDATION (Exp 295): 45/45 PASS

- User powered the PS4 on → full automated run #1: **44 PASS / 1 FAIL** — the single FAIL was
  "loadout vs live truth: SERVED 53 != live 0". Root-caused to a VALIDATOR ordering bug: the
  step-4 check compared SERVED against the extraction's local redirects.json, but the zip
  ships an EMPTY placeholder (CI_RELEASE.md documents it) and the real pull happens at step 5.
  The release was never at fault — SERVED 53 matched the true live count (53 songs / 6 packs,
  confirmed by step 5 minutes later).
- Fix #1: the check now pulls redirects.json fresh from the PS4 (self-contained, banner-immune
  parse, soft-skip when unreachable). Run #2: 44 PASS / 0 FAIL — but the loadout row
  soft-skipped: my pull used `mktemp` (CREATES the file) and lftp `get -o` refuses clobber
  (the KB's lftp-ftp-pitfalls lesson, re-learned). Fix #2: `mktemp -u` + standalone proof
  (SERVED 53 == live 53 PASS).
- Run #3 (definitive): **45 PASS / 0 FAIL, exit 0 — "RELEASE VALIDATED — live state
  unchanged."** All static/webapp/deploy/flag/kill-switch/surgical/integrity checks green;
  final state 6 packs / 53 songs / 53 names identical to pre-validation.
- Pages workflow runs on main pushes (post-merge). CI green for the tag + branch. gh/ssh
  persisted; validator curl-fallback shipped. Docs: Exp 294 + 295 logged, summary → VALIDATED.
- Staged for the next commit: validator fixes, Exp 294/295 log entries, transcript, summary.

## Cycle 4 — the final tag is missing; the M14 plan written

- The user merged to main and believed they kicked off tagged CI for
  `v0.8055-pipeline-0.5369-webapp-0.6.22` — but the tag exists NOWHERE (404 on the tag ref,
  no release, no tag-triggered run; not even locally in this container). The main-branch
  builds that ran were the merge push (Build/CI/Pages all green on main — the merge landed
  and the Pages deploy ran). Told the user: create + push the tag (git writes are
  agent-blocked); CI + the release build fire automatically when it lands.
- Local repo still on `feature/lower-difficulty-generation-engine` (in sync with origin —
  e9483cb + 08565c4 pushed and merged). The new feature branch is the user's to cut.
- M14 PREP: audited .agent/plans — NO environment-control plan existed → wrote
  `.agent/plans/custom-song-environment-control.md` (research-first: R1 = the roadmap's
  E1–E4 + the env-idx mapping; R2 = the injection mechanism — the Exp-129 raw-CAB patch vs
  the UnityPy blocker Options A/B/C, the layer decision; R3 = the four modes defined by
  evidence; phases M14.1–M14.5; feature-flag enable_environment_control). Key dump finding
  folded into the plan: TWO env layers — BeatmapLevelSO._environmentName (string, 0x18) AND
  a pack-side record's _environmentNameIdx (int, 0x14) — the pack/Addressables layer binds
  envs by INDEX, prime suspect for the blank-vs-working split (roadmap hypothesis b).

## Cycle 5 — the final tag: an FTP-blip incident, the repair, the hardening, and M14 offline research (Exps 296–297)

- The user pushed the REAL final tag (`v0.8055-pipeline-0.5369-webapp-0.6.22` — the earlier
  "kicked off" was from the wrong repo) and cut `feature/environment-control-for-custom-songs`
  (the M14 plan commit rode it). Final-tag build: SUCCESS (run 43358494013).
- Validation run 1 vs the final tag: a TRANSIENT FTP outage on the console failed both state
  pulls; the run CONTINUED on empty state and its deploys WIPED live metadata (53→1) and
  shipped a truncated catalog (8 bytes short) → billieeilish CRC mismatch = the live
  CE-34878-0 signature. REPAIRED: billieeilish pack re-deploy + Oxytocin --deploy-full +
  explicit metadata push (the pipeline's verify doesn't check names — Exp-237 asymmetry) +
  --verify-ps4 PASSED + live metadata re-verified 53/8.
- Validator hardened: (1) ABORT on failed state pulls; (2) auto-restore refuses empty
  backups; (3) step 6.7 retries once (its FAIL in run 2 was a BeatSaver flake — the check
  PASSES standalone on the same zip; manual repro: 5/5 beatmaps, override in blob). Default
  TAG literal + doc examples bumped to the final tag. Run 2 (hardened): 44 PASS / 1 FAIL —
  the 1 FAIL = the proven-transient 6.7 flake; state integrity held at 53 names throughout.
- Run 3 (the clean 45/45 record) AWAITS THE PS4 — the user shut it down for the night.
- M14 OFFLINE RESEARCH (Exp 297) while waiting — the THREE env-binding layers measured:
  (1) BeatmapLevelSO length-prefixed ASCII env strings (per-pack custom envs —
  BillieEnvironment/LizzoEnvironment/TheRollingStonesEnvironment; shared
  GlassDesertEnvironment for 360°); (2) PreviewDifficultyBeatmap._environmentNameIdx —
  per-DIFFICULTY env INDEX (the mode patcher rewrites these structures — the blank-env
  prime suspect); (3) EnvironmentInfoSO (the registry). Hypothesis (b) ELIMINATED (the
  patched SO preserves env strings at identical offsets). KB page
  `environment-binding-layers` written; plan status updated. NEXT: E1/E2/E4 in-VR + the
  stock-vs-patched idx audit + the env-name→idx table hunt.

## Cycle 6 — THE FINAL RELEASE VALIDATED 45/45 + M14 offline research complete (Exps 296-298)

- Morning: the user's staged-changes confusion resolved (they're staged on
  `feature/environment-control-for-custom-songs`; VS Code hides them in a collapsed section).
- The clean final-tag run: attempt 1 was killed by a tool-call hiccup AFTER the surgical
  clear but BEFORE its restore (PS4 left at a consistent 52 songs) → Oxytocin restored via
  --deploy-full --skip-plugin-deployment (the repo checkout's `make` plugin build FAILS
  post-rebuild — the bundled-CI fallback is the working path; toolchain restore = a
  devcontainer item) + --verify-ps4 PASSED. The full run then launched DETACHED (nohup, immune
  to tool hiccups): **45 PASS / 0 FAIL, exit 0 — "RELEASE VALIDATED — live state unchanged."**
  `v0.8055-pipeline-0.5369-webapp-0.6.22` is shippable.
- M14 offline research completed (Exp 298): the layer-2 idx audit (stock AND patched carry
  envIdx=0 everywhere — patch preserves idx exactly; two hypotheses eliminated) + the
  per-song bundle audit (its BeatmapLevelDataSO schema has NO env fields at all). Every
  shipped byte is env-correct → the blank-env cause is RUNTIME-side; E1/E2/E4 in-VR + bs_log
  pin it. KB updated. The get_cab_raw 0-byte-duplicate lesson: the dump contains 0-byte stub
  bundles — always resolve via song_ids.json's packBundle, never a hardcoded hash.

## Cycle 7 — Exp 299: the E-series census + six byte-level eliminations

- The user's in-VR census: SHOWS = billieeilish ATTITUDE/Baddie/Cosmic, lizzo The Middle, all
  5 BTS customs; BLANK = all 11 RS + the other billie/lizzo customs.
- Mapped titles→slots via song_metadata.json (keys are STOCK display names! 'The Middle' =
  AboutDamnTime slot etc.) + song_ids.json for packs.
- Pulled the play-session log (archived: .ai_memory/experiment_logs/
  bs_log_v0.8055_m14-env-research_user-session_2026-11-13.txt). The game boot-scans ~40 env
  bundles; per-pack visits load the pack env assets+scenes ONCE; per-song browses open the
  SAME file set in both camps (slot redirect ×2 + env-scenes ×4 + PlayerData). RS env loads
  yet renders blank!
- Six eliminations: pack SO env strings (both variants, all slots); preview idx (0 everywhere);
  preview PPtrs (all resolve to AudioClips); BeatmapLevelDataSO (identical, template hash
  994dd216e918de50); beatmap/lightshow schemas+counts; opens. The BeatSaver map env
  correlation fails too (deployed-version drift unverified).
- CONCLUSION: the env decision is INSIDE the game's runtime. NEXT: hook
  BeatmapLevelSO.get_environmentName (RVA 0x962230) — diagnostic AND likely the M14 override
  mechanism. (walk_blob's layout proven: 28B header + m_Name + version + 5 strings + PPtr +
  8 floats + cover PPtr + 2 env strings + envNames[] + colorSchemes[] + sets.)

## Cycle 8 — Exp 300: the M14 env hook built + deployed (plugin v0.8056)

- The user approved the hook approach. Implemented: HOOK_INIT(hook_get_environment_name) +
  `get_environment_name_hook` (logs songName from this+0x28 + the returned env string,
  change-throttled, 400-line cap) + install in try_install_tmp_hook (il2cpp_base + 0x962230)
  + the `enable_environment_control` flag (all THREE sync points: plugin load_features,
  pipeline DEFAULT_FEATURES, webapp KNOWN_FLAGS) + toast N/7. Plugin v0.8056.
- THE TOOLCHAIN RESTORED: the container rebuild had wiped clang + /opt/openorbis. Ran
  .devcontainer/openorbis/install_openorbis_complete.sh (clang+lld+SDK) + copied the GoldHEN
  SDK into the toolchain (include/GoldHEN/, lib/libGoldHEN_Hook.a + crtprx.o). BOTH steps
  persisted in both postCreateCommands. The repo `make` works again.
- Webapp 0.6.23 (KNOWN_FLAGS + TOAST_VERSION v0.8056 + index.html 7/7). 7 version/flag-pin
  tests updated. FULL SUITE: 1076 passed / 3 skipped; ruff clean.
- DEPLOYED: v0.8056 + plugins.ini verified; the PS4 log CLEARED for the session.
- AWAITING: the user's in-VR browse session (ATTITUDE → Mirror → RS → BTS), then the log
  pull + the [ENV] analysis.

## Cycle 9 — Exp 301: the getter never fires; the resolver hooks deployed (v0.8057)

- The user's browse session: the hook installed but ZERO get_environmentName calls. The
  user's insight (correct): the env displays at GAMEPLAY — they then PLAYED 4 songs
  (bellyache/ATTITUDE, allthegoodgirls/Mirror, angry/RS, burningup/BTS) — STILL zero calls.
  The game never consults the getter (direct field access or another path).
- Log archived: bs_log_v0.8056_m14-env-hook-diagnostic_2026-11-13.txt (browse) +
  bs_log_v0.8056_m14-env-hook-gameplay_2026-11-13.txt (gameplay). Console log cleared after
  each pull.
- dump.cs trace: the env consumer chain runs through EnvironmentsListModel (621250) —
  _envInfoMap + GetEnvironmentInfoBySerializedName (0x963990) / Safe (0x963A20). ALSO found:
  the game's NATIVE override concept (usingOverrideEnvironment +
  GetOverrideEnvironmentInfoForType @ 633509).
- v0.8057: both resolver hooks added + deployed; log cleared. AWAITING the gameplay session.

## Cycle 10 — Exp 302: the previews REGRESSION root-caused + fixed (pipeline v0.5370)

- The user noticed the menu previews play STOCK audio again. Root cause confirmed from the
  deploy logs + caches: the validation's extraction-scoped deploys (run 2 + run 3 §6.6)
  shipped MODES-ONLY pack bundles for britney/bts/camellia/lizzo (the extraction's
  custom_songs/ lacked 52 songs' audio → empty preview maps → no previews variants → the
  silent modes fallback) with consistent redirects/catalogs (the verify's CRC guard checked
  the entries' name, never the redirect target). billieeilish kept its previews build.
- FIXES (pipeline v0.5370): (1) the entries keep the previews name when the live redirect
  names previews (loud deploy failure > silent loss); (2) the empty-preview-map warning;
  (3) the CRC guard validates the REDIRECT target + fails on the skew. 4 new regression
  tests; `_live_redirect_value` routes through `_get_redirect_config_path` (the hermetic
  seam). Two version-pin tests updated to v0.8057. Suite: 1080 passed / 3 skipped; ruff clean.
- THE REPAIR (when the PS4 wakes): --deploy-pack-modes for britney/bts/camellia/lizzo from
  the repo (fresh previews variants in the cache) + the RS previews-variant investigation.
- The stage-2 (v0.8057) env-resolution session still PENDING — remind the user.

## Cycle 11 — Exp 302 completed: the previews repair deployed (6/6 packs)

- The PS4's live redirects confirmed the diagnosis (billie=previews; the other five=modes).
- The repair: --deploy-pack-modes for all five affected packs — the previews variants were
  already fresh in the repo cache (the RS variant existed; my earlier listing truncated) —
  all six uploaded + catalog + redirects. The Oxytocin 4-byte size mismatch (an FTP-flake
  upload truncation) caught by verify + fixed by the redeploy. Final: 6/6 previews,
  --verify-ps4 PASSED.
- AWAITING: the user's previews test + the stage-2 env session (v0.8057).

## Cycle 12 — the crash: my envres hook's unprotected deref; v0.8058 (Exp 302 continued)

- The user's first v0.8057 launch CRASHED. The crash log: the pack scan COMPLETED (all six
  previews bundles loaded — the previews repair was innocent!) and the game died at the
  song-list build = the first firing of the envres hooks. ROOT CAUSE: log_envres
  dereferenced result+0x30 outside the SIGSEGV-protected extractor.
- v0.8058: the deref removed (name + NULL/SO only — the diagnostic payload stands). Deployed;
  the log cleared. The previews state STAYS (the bundles loaded cleanly at scan).
- The offline previews-bundle diff (repo 22.3MB vs the extraction's known-good 8.2MB billie
  previews): the difference = the NUMBER OF SLOTS BAKED (10 vs 1 — the extraction only had
  Oxytocin's audio), the appended FSB5 slices structurally regular (1,764,125B strides), the
  clip objects' offset fields differ per build as expected. No content defect found — the
  bundles are probably fine; the boot will tell.

## Cycle 13 — Exp 303: the wrong class hooked; the REAL surfaces; v0.8059 + the repair re-applied

- The v0.8058 session: zero [ENVRES] calls AGAIN. The dump re-read: 0x962230 =
  EnvironmentInfoSO's getter (the registry — wrong class!). The REAL surfaces: BLSO
  .get_environmentName @ 0x988E30; BeatmapLevel.GetEnvironmentName(char, diff) @ 0x97E560
  (the per-mode resolver = the override point); StandardLevelInfoSaveData @ 0x9D1650 (the
  Info.dat path — confirming the user's "we ignore the map's env" at the code level).
- v0.8059: the three correct hooks (protected derefs only) deployed. The previews repair
  RE-APPLIED (the crash-rollback had reverted it — the user's stock-previews report was the
  rollback state): 6/6 packs previews, verify PASSED.

## Cycle 14 — the LMFAO playlist on the BTS pack + the billie manifest repair (Exp 303 cont.)

- The user's request: the BTS example script/doc → the LMFAO songs (Party Rock Anthem
  excluded — stock Interscope, found via song_ids). The BeatSaver reality: 3 songs / 5 maps.
  All validated + the script/doc rewritten (the Britney comment-hint format — the batch
  parser yields all 5 with the labels).
- The 5 deploys PASSED (sox installed + persisted — the rebuild casualty). The BTS pack:
  5 LMFAO + 7 stock (BoyWithLuv's test song cleared — it lives in lizzo).
- The billie previews manifest row had the MODES crc (the scoped-rebuild recording bug's
  fingerprint) — the forced rebuild + the re-record fixed it (the new warning fired as
  designed). The CRC trio tests pass. Suite 1080/3.
- PENDING: the lightshow experiment V1 (the Mirror source downloaded — the V4 lightshow
  embedded in the difficulty .dat files) + the user's env session (the [ENVLVL] hooks).

## Cycle 15 — the YouTube integration; the env hooks parked; the LMFAO playlist finalized (Exp 303)

- The user: no repeated charts (the best Sexy chart only), more LMFAO songs via Beat Sage +
  the MP3s, the YouTube automation + the webapp integration.
- The env hooks: zero calls ×3 generations — the game reads the fields directly. PARKED;
  the lightshow/LIGHTING theory is the mainline (the user's partial-lighting clue).
- The lightshow audit: the emitted lightshows = the 4.0.0 schema (the beatmaps = 3.3.0);
  the wiring complete; the parser behavior unknown → the experiment V1 (the schema
  downgrade) queued.
- The BTS slots: Dionysus/Dope cleared (the alt charts out — the user's no-repeats rule).
  The BTS pack: 3 LMFAO + 9 stock, the slots await the Beat Sage songs.
- The YouTube integration: webapp 0.6.24 — youtube_fetch.py (the URL validation, yt-dlp
  -x --audio-format mp3, the sanitization, the timeout), the endpoints (the fetch + the
  fetched listing), the staged-audio mode for the Beat Sage job (the traversal guard), the
  UI (the fetch row + the fetched dropdown + the poller). 11 tests. yt-dlp installed +
  persisted (the requirements-test.txt). The YouTube sources doc created (the songs table
  + the slot plan).
- The billie previews manifest repair (the stale row → the clean rebuild → the consistency
  restored + deployed). Suite 1091/3; ruff clean.

## Cycle 16 — Exp 304: the LIGHTSHOW MODE shipped (v0.5371 / 0.6.25)

- The user's requests: the self-explanatory UI (the footnotes), the beat-matched
  auto-generation, the tasks.json items, the README quick refs.
- THE DISCOVERY: the converter never wrote the lightshows (all the greps are
  skips) — the stock lightshows (the original song's lighting, the 4.0.0 native
  indexed schema) preserved silently. The env mystery subsumed: the LIGHTING was
  the variable.
- The feature: --lightshow-mode (six modes incl. auto — the PCM decode via fsb5
  → the per-beat RMS → the energy-modulated native-indexed events), the
  in-place TextAsset replacement (the save_typetree pattern), the flag + the
  config + the webapp radio (the self-explanatory labels + the
  environment-vs-lighting footnote), 15 tests. The webapp radio wired through
  currentOpts + the preview.
- The tasks.json: Pi Install / Pi Upgrade-and-Launch / Pi Persist / Web App
  Install-and-Run. The README: the quick refs at the top (the existing users →
  the first-timers → the CLI below), the banner de-staled.
- The LLMF work continued: the YouTube sources doc created + linked from the BTS
  doc; the BTS pack: the duplicates cleared (Dionysus/Dope — the user's
  no-repeats rule); the LMFAO playlist = 3 songs + 9 stock, the slots await the
  Beat Sage songs.
- The suite: 1106 passed / 3 skipped; ruff clean. The versions: v0.8059 / 0.5371 / 0.6.25.

## Cycle 17 — the batch editing + the load-into-Pick-a-Song (webapp 0.6.26)

- The user's ask: the per-song overrides (the lightshow + the metadata) with
  the save-into-batch, AND the batch → Pick-a-Song load. Both built.
- The backend: deploy.py LIGHTSHOW_MODES + the validate; the batch adapter
  (the lightshow_mode validated + round-tripped); jobs_batch passes it.
- The UI: the editable batch rows (the labels + the lightshow dropdown), the
  edit-hint footnote, → Pick a Song per row (the BeatSaver fetch + the
  pre-filled Deploy tab + the page switch). 6 tests. Suite 1112/3.
- The webapp server relaunched for the user (the Pages-mode confusion
  resolved: the hosted github.io = the command-builder subset; the local
  server = the full app — the README callout added).
