# Current status, standing decisions, and release history

> Split out of `CLAUDE.md` on 2026-08-17. Read at the START of a session —
> ⚠️ this file lags `main`; reconcile against `git log` and `gh issue list` rather than trusting it.

## Current Status

▶️ **NEXT SESSION:** nothing is queued. Prod runs **`0.15.1`** (shipped 2026-12-28), a security patch, and `main`
is ahead of it only by this record. `anthropic` 2.25 was checked against the real API on the dev stack
(Ask and the month read), not in production. **No issue is ready to pick up:** #499 (scan, SBOM, signing) needs a per-platform
scan matrix, and its comment's gate on fixable CRITICALs is the lesson of 2026-11-04; #500 (Postgres)
waits for Sean to pick a date. Milestone `0.16.0` is open and empty. **No Dependabot PRs are open**
(2026-12-28). Since #622 the `/` pip entry excludes `infra/**`, and `/infra` ignores `ansible-core >=2.22`
until the VM's and the Mac's Python move past 3.12. **Sean's calls, 2026-11-05: DigitalOcean's backups stay
off for now, and the rebuild rehearsal is "a later date"**, with no issue and no date. Don't propose either as
next work, but the off-server copy is still only the VM, and RUNBOOK §8 has still never been run.
⏳ **Sean to look at on his phone:** the 0.15.1 strip, the report's `*` markers, a card check-in with a bare
number.
✅ **The pytest hold (#588) is lifted (#653, 2026-12-28)**: pytest 9.2.0 with xdist 3.9.0. The 26.04 rebuild has no
issue and no date, and its base now belongs to `droplet-infra`.

⏳ **Still to observe, nothing to build:** **Sunday 2026-11-08's digest arrives once**, which is #483's
real test. Re-read `/sys/fs/cgroup/memory.peak` for web and worker after a few days (at 2026-11-03,
132 of 512 MiB and 55 of 256 MiB, moments after the restart, so it says little). ⏳ **Not yet checked
by Sean:** his real Discover export through the import **in production**, a real phone screenshot, a
multi-page PDF, #437's device list on his phone, and the round-trip of `budget-buddy-env-local`
through the new `bw-env.sh`. **Sean's open call:** whether the Droplet's Compose plugin keeps upgrading
unattended (the recommendation is yes). Orbit Ops left it, and the plugin is `droplet-infra`'s now.
⚠️ **The Droplet's login banner says `System restart required`**: a reboot takes Budget Buddy and Orbit
Ops down together, so schedule it on its own. ⚠️ The `Acceptance criteria` check is **still not a
required status check** (re-checked 2026-10-23). **Before a batch of LXD runs, warn Sean:** the VM is
on his Mac, and each run is about 5 minutes of load. **Cross-project items (Sean's call, 2026-10-30):**
an action another repo must take is a `cross-repo` issue in **that** repo; a shared VM/droplet change
is an entry in `personal-vault/infra/CHANGES.md`. No more handoff notes.

### The 2026-12-28 session: five Dependabot PRs, the pytest hold lifted, and 0.15.1 shipped

| PR | Issue | |
|---|---|---|
| #651, #649, #652 | (Dependabot) | infra PyYAML 6.0.5; `claude-code-action` 1.0.298; `anthropic` 2.25 / pypdf 7.4.2 / resend 2.61.2 / xdist 3.9.0 |
| #654 | #653 | pytest 9.2.0, and the Dependabot ignore removed |
| #656, #655 | (Dependabot) | Redis 8.12.2, Python 3.15.3: both carry security fixes |
| #658 | #657 | cut `0.15.1` |
| this PR | #659 | this record |

- ✅ **`0.15.1` shipped** (release run 52321280828): `backup ok … (66081 bytes)`, web and worker both report
  `0.15.1`, `db` still `Up 7 weeks`, only redis/web/worker recreated, `/healthz` 200, announced to 4 devices.
- ✅ **The pytest hold (#588) is over.** With xdist 3.9.0 the full suite passed 10 of 10 runs and all 133 sweep
  tests ran on one worker. `test_xdist_grouping.py` still fails on xdist 3.8.0, so the guard works.
- **Editing `dependabot.yml` made Dependabot open #655 and #656 within a minute** of #654 merging (they're on the
  monthly schedule). Expect a config change to bring new PRs.
- **The SDK bump was tested past the mocks.** The built production image ran the real `anthropic` and `resend`
  packages against an offline stub server, through every structured-output model and both tool-use seams.
  Then one real Ask and one real month read on the dev stack.
- ⚠️ **My first rate-limit check proved nothing:** every POST was a 400 for a missing CSRF token, before the
  limiter. With a token, ten attempts passed and then 429. Look for the 429, not for the absence of errors.
- **A patch release renames the open milestone.** `0.16.0` became `0.15.1`, because it held what was shipping,
  and a new `0.16.0` was opened on ship day.

### The 2026-12-15 session: one Dependabot round

| PR | Issue | |
|---|---|---|
| #646, #645 | (Dependabot) | `anthropic` 2.20 / pypdf 7.3.1 / resend 2.57.1 / ruff 0.17.7; `claude-code-action` 1.0.296 |
| this PR | #647 | this record |

- Merged one at a time under strict protection: #646 first, then `gh pr update-branch 645`, its checks, the merge.
  `main` was green after each. No release note mentioned a break; pypdf 7.3's one deprecation
  (`ViewerPreferences.PRINT_SCALING`) is nothing we call.
- The rebuilt dev `web` serves the new versions, and `./test.sh` passed on `main` (all scenarios, no failures).

### The 2026-12-07 session: two Dependabot rounds, #36 unparked, and 0.15.0 shipped

| PR | Issue | |
|---|---|---|
| #627, #625, #626, #629, #636 | (Dependabot) | `claude-code-action` 1.0.294, the Python digest, Redis 8.12, infra `cryptography` 51, `anthropic` 2.17 / pypdf 7.2.0 / resend |
| #635 | #622 | `ansible-core` held at 2.21.7, `/` excludes `infra/**` |
| #632 | #36 | the budget report grades each month against the budget in effect at its end |
| #637 | #613 | Claude Code attribution off in `.claude/settings.json` |
| #638 | #610 | a credit-card check-in takes the amount owed |
| #640 | #639 | cut `0.15.0` |
| this PR | this issue | this record |

- ✅ **`0.15.0` shipped** (release run 47841864364): the first run of #601/#603 printed `backup ok … (60549 bytes)`,
  `running version 0.15.0 (matches 0.15.0)`, `db` `Up 4 weeks`, only redis/web/worker recreated, `/healthz` 200,
  announced to 3 devices. Milestone `0.15.0` closed with 14 issues, and `0.16.0` is open.
- **#36's fallback was changed in the issue** (Sean's call): a month with no `budget_history` row on or before its
  end is NOT graded. Migration 22 seeded a row per budget at its `created_at`, so no row means no budget then.
  The issue's original "fall back to today's amount" would have graded a month against a budget that didn't exist.
- 🛑 **Dependabot's `/` entry scanned `infra/`**, which is how #611 got `ansible-core` 2.22 past the `/infra` rules.
  Merging #629 then made Dependabot close and regroup the open PRs twice (#628 → #634 → #636).
- ⚠️ **Under strict protection a behind PR can read `BLOCKED`, not `BEHIND`.** Ask the compare API's `behind_by`.
- **#610's `+450` escape hatch was dropped**: `<input type="number">` submits `+450` as empty.
- **#613:** this session added the attribution lines to #632 and #635 (and their squash commits) before reading
  the issue, which is why it's a setting now rather than a rule.
- **Sean's production data was reconciled** from his bank exports, as on 2026-10-25, and the SQL was relayed to a
  Claude session on the Mac over Remote Control. The method is in the maintainer's local notes, not here.

### The 2026-11-30 session: a Dependabot round, and a pypdf test that named itself by random bytes

| PR | Issue | |
|---|---|---|
| #614 | (Dependabot) | `claude-code-action` 1.0.284 |
| #616 | (Dependabot) | gunicorn 27.0.1 |
| #618 | (Dependabot) | `anthropic` 2.14, Redis client 8.2, resend 2.56, pydantic 2.14.4, ruff 0.17.6, infra's packaging and PyYAML |
| #621 | #620 | pypdf 7.1.1, replacing #617, and fixed ids on the PDF refusal cases |
| this PR | #623 | this record |

Also on `main` since 2026-11-05, merged between sessions: #611 (`anthropic` 2.8, ruff, pydantic, resend,
click, **`ansible-core` 2.22**) and #607 (actions). #619 closed as a subset of #618. Sean approved the merges.

- 🛑 **pypdf 7 salts an encrypted PDF, so `make_pdf(password=...)` is no longer deterministic.**
  `test_a_pdf_the_model_must_never_see_is_refused` had no `ids=`, so pytest named each case by its bytes,
  each xdist worker collected a different name, and the run aborted at collection (`Different tests were
  collected between gw0 and gw2`). Measured: 6.21.4 gives identical bytes for both a plain and an encrypted
  PDF, and 7.1.1 differs for the encrypted one. Removing the `ids=` again reproduces CI's error. **Any
  parametrize over a value built at collection time needs explicit `ids=`**: the same class as
  `TEST_PREFIX` in an id.
- **`check_pdf` behaves the same on 7.1.1:** a password lock raises `FileNotDecryptedError`, a malformed
  file `PdfStreamError`, and an owner-only lock still opens. It's the app's only pypdf call.
- **gunicorn 27** rejects more malformed requests (a `Transfer-Encoding` not ending `chunked` is now 400).
  Nginx fronts it. `--no-control-socket` (#498) still exists. The rebuilt dev stack serves on 27.0.1.
- **`anthropic` 2.8 → 2.14** marks Claude Opus 4.5 deprecated; the app uses `claude-haiku-4-5` and
  `claude-sonnet-5`. Not checked against the real API this session. Mocked seams can't tell.
- 🛑 **Found during the wrap: #611 broke `infra/test.sh` on the VM (#622).** `ansible-core` 2.22 needs
  Python 3.13, and pip on the VM's 3.12 offers nothing past 2.21.7rc1. No CI job runs it, so nothing went red.
  Seen through `personal-vault/infra/CHANGES.md`'s 2026-11-23 entry, where droplet-infra had already held it
  back. Look in the sibling repo first, again.
- **Prep notes for the next release:** CHANGELOG has an entry only for pypdf (#620). gunicorn 27, `anthropic`
  2.8 → 2.14, the Redis client 8.2 and ansible-core (once #622 settles it) still need lines.

### The 2026-11-05 session: 0.14.0 shipped, the rebuild steps corrected, and a dump that could fail silently

| PR | Issue | |
|---|---|---|
| #598 | #597 | Cut `0.14.0`: the changelog, and a one-line What's-new strip |
| #600 | #599 | RUNBOOK §7's restore and §8's rebuild match the scripts and roles |
| #602 | #601 | A failed `pg_dump` stops the deploy, and the hand-run dumps load `.env` |
| #604 | #603 | The dump must show `pg_dump`'s completion line |
| this PR | #605 | this record |

- ✅ **`0.14.0`'s deploy left `db` alone,** #580's first real run: no `budget-buddy-db-1 Recreate` line, and
  `db` still `Up 2 days`. `running version 0.14.0 (matches 0.14.0)`, announced to 3 devices. Live `/healthz`
  200 on both apps. `0.14.0` is closed, with 20 issues, and `0.15.0` is open.
- 🛑 **`release.yml` said a failed dump fails the deploy, and it didn't.** `set -e` with no `pipefail` sees only
  `gzip`, so a failed `pg_dump` left a valid 20-byte gzip and printed `backup ok`, and a second comment relied
  on that claim. No deploy is known to have hit it (`0.14.0`'s dump was 50,643 bytes), and older logs weren't
  checked. Found only by following up one unsourced `$DB_USER`. **Orbit Ops had already fixed this in its #116**,
  and more strongly, which is where #603 came from. Look in the sibling repo first.
- ⚠️ **Three of my own mistakes, all caught.** The first test extracted the step up to the phrase `backup ok`,
  which my new comment contained. `ls -l backups/ | tail -1` in #602's runbook block showed the alphabetically
  last file, not the new dump (#603 replaced it). And Orbit Ops's comment that `dash` refuses `pipefail`
  made me check my fix: `deploy`'s remote shell isn't `dash`, because `source ./.env` works there and
  `dash` fails on `source`.
- **The rebuild findings came from a session the night before** that was never filed, read back from its
  transcript. Checked rather than trusted: the `worker` drop failure was reproduced in a throwaway Postgres.
  Certbot was read from 2.9.0's source, taken to be Ubuntu 24.04's version without checking, and **hasn't
  run**. Checking also added `source ./.env`, the `deploy` user and `backup-export` (via `host.yml`), the ping URL,
  and `sql/` from the tag.
- **Left as is:** `/opt/budget-buddy/sql` isn't shipped by deploys, so the configs tarball's copy stops at migration 29.
  Harmless today, since `schema.sql` runs only on an empty volume and §8 now takes `sql/` from the tag.
- **Prep notes for next time.** Dependabot PRs add no changelog entry, so Redis 8, `anthropic` 2.3 and dateutil 4
  were missing at prep. The old `### Security` entry compared 3.15.2 with a 3.15.0 that never shipped, so it
  was reworded; whether 3.14.10 carried CVE-2026-114583 wasn't checked. `0.14.0` has no feature, so
  `VERSIONING.md`'s table reads as a patch; Sean kept the MINOR, for the size of the runtime moves.
- **Filed in Orbit Ops:** orbit-ops #389 (pytest 9.2.0 ignores `--dist loadgroup`, latent since nothing there
  groups), and a comment on orbit-ops #361 to go to 3.15.2.

### The 2026-11-04 session: all six Dependabot PRs, and a CVE I nearly walked back in

| PR | Issue | |
|---|---|---|
| #561 | (Dependabot) | `claude-code-action` 1.0.266 |
| #589 | #588 | Replaces #562: pytest held at 9.1.1, the other four bumps, `test_xdist_grouping.py` |
| #590 | (Dependabot) | `python-dateutil` 4.0.0, replacing #563 |
| #564 | (Dependabot) | `anthropic` 2.3, API version `2026-10-21` |
| #560 | (Dependabot) | Redis 8.10.3 |
| #555 | (Dependabot) | Python 3.15.0 |
| #592 | #591 | CI's test jobs, ruff's target and the docs to 3.15; the runbook's Redis line |
| #594 | #593 | Python 3.15.2 |
| this PR | #595 | this record |

- 🛑 **I recommended Python 3.15 without checking the patch it landed on.** #555 pinned 3.15.0, and
  3.15.1 and 3.15.2 (2026-10-25) were already out as expedited security releases. 3.15.2 lists
  CVE-2026-115557 as fixed, one of the two #544 removed, so `main` was briefly behind production on it.
  **Nothing flagged it:** all checks were green, and I found it only because CI's `setup-python` printed
  3.15.2 next to the image's 3.15.0. Nothing deployed. Read a runtime bump's release list, not just its tag.
- 🛑 **pytest 9.2.0 with xdist 3.8.0 silently stops `--dist loadgroup`.** #562 looked routine in this file
  and failed 5 of 5 full runs here, with a different set each time, which reads as a flake. The cause
  is in pytest's `nodes.py`: `nodeid` now comes from `_id`, and xdist writes `_nodeid`. Upstream fixed it on
  2026-10-07 but hasn't released it. The new test runs a real two-worker session rather than reading the
  `@group` suffix, because the upstream fix changes how the group travels.
- ⚠️ **My first pytest comparison was false.** `pip install` into the running container did nothing, and the
  "9.1.1" runs were still 9.2.0. `--version` printed it right there. A rebuild gave the real result.
- ⚠️ **`@dependabot rebase` can replace a PR with a newer version.** #563 became #590, going from dateutil
  3.0.0 to 4.0.0, which needed its own read. The app has no `yearday`, `isoparse` or `dateutil.tz`, and the
  suite passed. A conflict came from #589's `pypdf` line sitting next to dateutil's.
- ✅ **`anthropic` 2.x checked three ways:** the migration guide's Python section against the code, a local
  stub showing the headers and body, and one real Haiku request (`req_011Cgi6sfT1XoMfBuxtFQH7f`). Note
  `with_raw_response` has no `parse`. The SDK's licence moved from MIT to Apache 2.0.
- **Redis 8** enforces limits the same as 7.4 under both limiter strategies, and idles at about 6 MiB against
  about 4. It adds AGPLv3 to the licence options. Its image now loads modules such as `timeseries`.
- **Not from 3.15:** `Control server error: Read-only file system: '/home/appuser/.gunicorn'` logs at every web
  start, and on 3.14 too. It comes from #498's lockdown (see below).
- **Sean approved the merges** (the set, then #594 on its own). One compound command with a merge was refused with no reason given, and the
  bare merge then went through. Dependabot security alerts are disabled on this repo, and the `gh` token can't
  read them.

### The 2026-11-03 session: 0.13.1 shipped, `db` recreated, and the server gets its own repo

| PR | Issue | |
|---|---|---|
| #579 | #578 | Cut `0.13.1`: the changelog, and a one-line What's-new strip |
| #581 | (#580) | Corrected `0.13.1`'s changelog: the deploy did recreate `db` |
| #582 | #580 | The release's `up` names every service but `db`; both deploys stop on an empty service list |
| `droplet-infra` | #576 | The new public repo, built with its history: `droplet_host`, `droplet_export`, Terraform |
| #583 | #577 | Budget Buddy becomes a tenant: copies deleted, host layer pinned at `d9805e7` |
| #585 | #584 | `--no-deps` on the runbook's hand-run recreate, found by Orbit Ops |
| this PR | #586 | this record |

- 🛑 **The `0.13.1` deploy recreated the production `db`, after I told Sean it wouldn't.** No harm done:
  a clean shutdown, about 12 seconds down, the same Postgres, and the live row counts matched the
  pre-deploy dump. **Cause, reproduced on the VM:** the Compose plugin upgraded itself from 5.3.1 to
  5.6.1 on 2026-10-21, and between those versions `com.docker.compose.image` went from the index digest
  to the platform manifest's. The first `up -d` afterwards saw a different label for the same image.
  The guard compares only the config hash, which matched, and its comment wrongly called that everything
  `up -d` compares. **Nothing flagged it:** I found it reading the deploy log by hand, so that log line is
  now a thing to check at every release.
- 🛑 **Proof beat theory twice.** My first theory, that `postgres:16` had moved, was wrong: the image was 3
  months old with no predecessor left. The release notes then suggested the real cause, and only a
  throwaway project under both binaries proved it. The same project then proved the fix: the old
  command's dry run said `db Recreate`, and the new one left the same container running.
- **The empty-list check is a hole that was already in `rollback.yml`.** `config | grep | tr` reports
  `tr`'s status, so a failed `config` gives an empty list, and `up -d --no-deps` with no names starts
  everything, `db` included.
- **The What's-new strip got a block on a patch (Sean's call).** Patch fixes aren't normally blocks, but
  every release now pushes "Check out what's new in the app!" and the tap lands on the strip (#115, #131).
  `release_prep.py` moves only the version, which would have put 0.13.0's feature list under a 0.13.1
  heading, so check this at the next patch too.
- **`0.13.1` despite an `### Added` section.** The `release-prep` agent reads any `### Added` as a MINOR.
  Those entries were `infra/` code, not in the image, and `VERSIONING.md`'s test is "no new surface".
- 🛑 **Splitting history: a clone brings the tags.** After `filter-branch`, `main` was clean, but 16 tags
  still pointed at the whole of Budget Buddy, and a push would have defeated the split. The scan caught
  it because it used `--all`. Commit messages were rewritten from `#530` to `BB-530`, so they can't link
  to the wrong issue in a new repo. The classifier refused to create the public repo, so Sean ran that.
- ⚠️ **A check moved out of CI.** `budget-buddy-backup` and `backup-export`'s `configs` must archive the
  same paths, and only `infra/test.sh` has both files now, since CI doesn't fetch the host layer.
- ⚠️ **I merged #583 past a red check without reading it**, by chaining the merge after the watch. It
  turned out to be the stale run from before the PR's hand-claims, and the rerun passed. That was luck,
  because the check isn't required, so nothing else would have stopped it. Read the rollup before merging.
- **Copying commands to the Mac took several tries.** Prose between commands opened a quote in zsh, Sean
  couldn't copy from a long box, and `vi` was the wrong thing to hand him. What worked: one file in the
  repo root, listed in `.git/info/exclude`, opened in the editor, holding one paste with an inline heredoc
  instead of an editing step. The file holds the Droplet's address, so delete it afterwards.
- **Two other sessions finished their halves the same morning.** orbit-ops #383 also found a gap here
  (#584), and filed its own #384 for #580. seandesmet.com #44 took the snippet and `landing-deploy` too,
  then shipped a real site change, so `app.yml` from `main` would have undone it until #577 merged.

### The 2026-11-02 session: the IaC set closes

| PR | Issue | |
|---|---|---|
| #568 | #553, #567 | Control node fully pinned, `--no-deps` into a clean venv + `pip check`; Dependabot on `/infra`; the Mac needs Python 3.12 |
| #569 | #554 | Bitwarden helper links out of local image builds |
| #570 | #531 | `budget_buddy_app` and `www_site` roles; production check `changed=0` |
| #571 | #532 | `budget_buddy_backup` role; the scripts left `personal-vault`; production check `changed=0` |
| #572 | #535 | `backup-export`'s `orbit-ops` command; the VM job pulls the newest dump |
| #573 | #533 | The Droplet in Terraform, imported, `No changes`; `plan -destroy` fails on `prevent_destroy` |
| this PR | #574 | this record |

- 🛑 **"Orbit Ops finished" didn't mean BB had.** The request was to close the IaC issues because
  Orbit Ops's side was done, but its issues mirror BB's and none of BB's work existed. Checked before
  closing anything; Sean chose to do the work.
- 🛑 **#533's premise was wrong against the platform.** DNS is at **Squarespace**, not DigitalOcean
  (`dig NS`), so Terraform covers the Droplet only (Sean's call) and the records stay by hand.
  One search found no Squarespace provider or public DNS API, which isn't conclusive. The same
  check found the image's slug retired: Terraform must name image ID `195932981`.
- ✅ **First real role run against production** (`app.yml`, from the Mac, at `abcafcf`): it replaced
  `backup-export` only, `changed=1` then `changed=0`, nothing restarted. **`host.yml` has still never
  run for real.** The VM's pull then brought `orbit-ops_2026-11-02.sql.gz` home, with no restore test.
- 🛑 **Describe production from production.** Site files came from the nightly configs tarball (only
  those paths extracted), modes and hashes from `stat`/`sha256sum`, and the key's options from the live
  line. `backup-export`'s own comment and RUNBOOK §3 had both drifted; following either would have
  shown as a change, or rewritten that line on a real run.
- ⚠️ **The new test found a bug in a role already merged.** `www_site` lacked `flush_handlers`, so a
  later role's refusal lost its Nginx reload, and the next run saw nothing to do. Production wasn't
  affected, since it had never run for real.
- ⚠️ **`lxc launch` reads config from a non-terminal stdin**, so it hangs from a Claude session: 5 of
  5 without `</dev/null`, 5 of 5 took 2s with it. My first theory, a stalled image fetch, was wrong.
- ⚠️ **About 15 LXD runs back to back drained Sean's battery with no warning.** #535 then showed the
  better shape: run the script itself with `sh` in pytest, and keep one LXD run for real SSH.
- **#534 is NOT_PLANNED** (Sean's call). BB's deploy stays rehearsed only by CI's smoke test and the
  gate. The Terraform token was never saved: delete it and make a new Read Only one when next needed.

### The 2026-11-01 session: back to VS Code, the VM locked out, #526 merged

| PR | Issue | |
|---|---|---|
| #557 | #556 | Docs point at VS Code and Mac-only Droplet steps; `.vscode/` ignored; #526 needs no `cap_add: [CHOWN]` |
| #559 | #558 | The VM is deliberately locked out of the Droplet (standing decision below) |
| #526 | #498 | The lockdown, merged after `main` was merged in and the memory check was done |
| this PR | #565 | this record |

- 🔁 **Sean weighed agent forwarding through VS Code and decided against it**, the same day. Sean
  removed the VM's key from root's `authorized_keys`, and the user-level `permissions.ask` for
  `ssh`/`scp`/`sftp`/`rsync` is gone too. The Mac logs in to the VM with that same key, so it stays
  in the VM's `authorized_keys`.
- 🛑 **`./test.sh` doesn't recreate running containers.** #526's first green run after the merge
  had `ReadonlyRootfs=false`: the containers were started from `main`'s compose file, so it tested
  none of the lockdown. `docker compose up -d --build --no-deps web worker`, confirm with `docker
  inspect`, then run the suite. The second run really was locked down.
- **`docker stats` is one moment; `/sys/fs/cgroup/memory.peak` is the high-water mark.** Over 11
  days up on `0.13.0`, production peaked at about 300 MiB (web) and 178 MiB (worker), against caps
  of 512m and 256m. That counts file cache, so it can read high. The figures are from `0.13.0`, so
  re-read them after `0.13.1`.

### The 2026-10-30 second session: the VM reaches the Droplet, and #530 closes

| PR | Issue | |
|---|---|---|
| #545 | #544 | `python:3.14.10-slim` by index digest; two CRITICAL CPython CVEs found by Orbit Ops's Grype scan, filed here `cross-repo` |
| #547 | #546 | Docs: the VM can reach the Droplet; VM routes first, Mac routes kept |
| #549 | #548 | Host role installs `docker.io` + Docker's Compose plugin, `docker.list`, checksummed key |
| #550 | (#530) | RUNBOOK §8 "Where the host role and production differ, deliberately" |
| this PR | #551 | this record |

- 🔁 **Sean reversed the VM-isolation rule** (standing decision below). The VM reaches the
  Droplet as root while JetBrains Gateway is connected; every Claude session asks before
  `ssh`/`scp`/`sftp`/`rsync` (user-level `permissions.ask`). The mechanics live in the gitignored
  `CLAUDE.local.md`. Orbit Ops (orbit-ops #357) and the landing site (seandesmet.com #41) have
  `cross-repo` issues for their own docs. *(Ended 2026-11-01: with Gateway gone the VM has no
  route, and Droplet steps run from a Mac terminal, #556.)*
- 🛑 **#530's check mode found an engine swap.** Production runs Ubuntu's `docker.io`; the role
  installed `docker-ce`, so its first real run would have removed the engine under both apps.
  `infra/test.sh` builds from nothing and passed throughout: **a from-scratch test cannot see how
  production got where it is.** Fixed in the role (#549), and the LXD test now asserts `docker.io`.
  Orbit Ops was told to pin `4632f78`, not `5dad811` (orbit-ops #322).
- **Public comments stay generic.** The auto-mode classifier refused a #530 comment listing
  production's exact versions and SSH settings; the detail is in the maintainer's notes.
- **#526 (#498) will break PyCharm's interpreter** without `cap_add: [CHOWN]` in the dev override
  (orbit-ops #354's measurement); noted on the PR. *(Void since 2026-11-01: PyCharm is
  uninstalled, so #526 doesn't need it, #556.)*

### The 2026-10-30 session: #529 and #530, from Orbit Ops's last handoff note

| PR | Issue | |
|---|---|---|
| #538 | #529 | QEMU before buildx; `platforms: linux/amd64,linux/arm64`; smoke stays amd64. **Reopened** (see below) |
| #539 | #530 | `infra/ansible/roles/droplet_host/` + `infra/test.sh`; pinned control node, `tests/test_infra_pins.py`; `infra/` kept out of the image |
| this PR | #540 | this record |

- **The handoff was checked before acting on it**, and every checkable claim held. #529's arm64
  image was built natively on the VM and booted with `--read-only --cap-drop ALL` against a
  throwaway Postgres: `/healthz` 200, `uname -m` `aarch64`. That was a local build, **not the
  pushed tag**, so #529's criteria wait for a release.
- 🛑 **#538 closed #529 by accident.** Its body said `Refs #529`, then "Close #529 by hand after
  the next release", and GitHub read `Close #529` as a keyword. `closingIssuesReferences` showed
  `[529]` throughout. Reopened with a comment. **Run that check on a Refs-only PR too.** The
  criteria check reads the same field, which is why #538's was red and #539's (closing nothing)
  was green.
- **#530 is merged but open.** Six of its seven criteria are claimed by hand from `infra/test.sh`
  runs (three passes in a row: first run `changed=14`, second `changed=0`). The seventh,
  "Production already matches the role", is Sean's check-mode run against production.
  *(Done the same day from the VM; #530 closed. See the second session above.)* Orbit Ops's three
  answers (SHA `5dad811`, the LXD settings, the shared duties) are on #530.
- **The role is defined by what it refuses**, because the box is shared: non-exclusive
  `authorized_keys` (a planted Orbit Ops-shaped key survives), no Nginx site purge (a planted
  site survives; only the packaged `default` link is removed, by name), no certificate request
  (`acme-v02` is pointed at 127.0.0.1 in the test container). **RUNBOOK §3 was wrong**: the
  configs backup shows `default` is *not* enabled on prod.
- **LXD on `jupiter`** was initialised from a preseed (`dir` pool, `lxdbr0` on `10.111.0.1/24`,
  no IPv6; `infra/README.md`). ⚠️ **Docker's `FORWARD DROP` blackholed `lxdbr0`**: two
  `DOCKER-USER` rules, added with Sean's go-ahead after the permission classifier refused them,
  fix it. **They don't survive a reboot**; `infra/test.sh` fails fast naming the fix. Logged in
  `personal-vault/infra/CHANGES.md`.
- **Three bugs found by the first real runs:** `sshd -t` needs `/run/sshd`, which a
  socket-activated 24.04 host lacks; `sshd -T | grep -q` under `pipefail` failed **one run in
  two** on a correct setting (SIGPIPE; the first guess, `\r` from `lxc exec`, was wrong and was
  caught by counting bytes); an `lxc launch` hung for 14 minutes with no LXD operation running,
  so it's now under `timeout 300`.
- **Guesses check mode will settle** (the configs backup holds Nginx sites only): Docker's apt
  source (`docker.sources` from `download.docker.com`), whether the sshd drop-in is new, and
  ufw's rule spelling (`22` per §2, `OpenSSH` per §8).
- The `bw-env.sh`/`bw-seed.sh` symlinks are in BB's root (gitignored). Their round-trip is Sean's.

### The 2026-10-27 session: the IaC set filed from Orbit Ops's handoff

No code changed. The handoff (vault, `Budget Buddy/reference/IaC handoff.md`) was checked against
the repo before anything was filed, and six of its claims needed changing:

| # | Issue | What the check changed |
|---|---|---|
| #529 | multi-arch release image | the base is already pinned to the index digest; `release.yml` has **no scan** to extend, so scanning and `--hash` are out of scope |
| #530 | Ansible host role, `infra/ansible/roles/droplet_host/` | Orbit Ops consumes it by SHA; `deploy`'s `authorized_keys` is shared, so keys are managed non-exclusively; open decision: **the Mac has no clone** to run check mode from |
| #531 | BB app role, plus a separate `www_site` role | `release.yml` already writes `docker-compose.yml` and `.env`'s `TAG=`, so the role **asserts, never writes** both |
| #532 | backup units into the repo | **in neither layer of the handoff**, so a rebuilt server would take no backups. The scripts hold no secrets |
| #533 | Terraform, imported, plan shows no changes | owns `learn`'s record; state on the backup-less Mac is accepted (re-import); notes the cutover's IP change |
| #534 | LXD staging (optional) | — |
| #535 | `backup-export` ships Orbit Ops's dumps | Sean chose option B (below) |

- 🛑 **Orbit Ops's database had no nightly backup.** Orbit Ops's RUNBOOK §6 said to add its
  backups dir to BB's export, which was never done: neither droplet script mentions it. Sean
  chose **option B**: Orbit Ops owns its nightly dump (orbit-ops #324, first), and BB's
  `backup-export` ships it (#535, blocked by #532 so the change is made once, in this repo).
- **No IaC milestone, despite the handoff asking for one.** BB keeps exactly one open milestone,
  and it means a release, so the set is under `0.13.1` and moves on ship day.

### The 2026-10-26 session: a `/cycle` of three, two merged and one left for Sean

| PR | Issue | |
|---|---|---|
| #522, #523 | Dependabot | actions group; ruff 0.17.2, pydantic, pypdf, resend. Merged one at a time (strict protection) |
| #524 | #493 | README rebuilt from `ai.py`, no counts; ~80 `v10.x` tags out of `app/` (the issue said 11); `CLAUDE.md` 474 → 367 lines; sessions before 2026-10-23 → `docs/status-archive.md` |
| #525 | #497 | plain `COPY`, `PYTHONDONTWRITEBYTECODE`; CI fails on `find /app -writable` as the default user |
| #526 (merged 2026-11-01) | #498 | web/worker read-only, `cap_drop: ALL`, no-new-privileges, pids 200, mem 512m/256m; redis pinned; Dependabot `docker-compose` ecosystem |

- **#497 measured before changing:** `docker diff` on the old image showed the only writes under
  `/app` were `__pycache__`. The CI step was run, pulled out of `ci.yml` rather than copied,
  against the old image (fails on ownership) and a `chmod o+w` mutant (fails on writability).
- **#498 was run as a separate compose project** (release image, no override, a dummy AI key aimed
  at a dead port). Backup, a 0.9 MB import through apply and a 14.7 MB upload all worked. web
  peaked at 324 MiB. Docker's tmpfs is **`noexec`** (broke three dev tests, so dev allows `exec`),
  and the dev suite peaks at ~1.7 GB (OOM under the cap, so dev `!reset`s it). `db`'s
  `config --hash` is unchanged.
- ⚠️ **A compose mutation run through `./test.sh` recreated the dev `db` container read-only.**
  `test.sh` applies the real compose file. Restored at once with data intact; compose guards are
  now mutated on a string.
- **RUNBOOK §5's compose block was regenerated from the file**, not patched: it had been
  missing #483's `SCHEDULER_IN_PROCESS` since before this session.
- Not filed: `helpers.ai_enabled()`'s docstring still describes the "NL quick-add (v9)".

### The 2026-10-24 session: #489 finished in twelve parts, and #513 found on the way

| PR | Issue | |
|---|---|---|
| #506 | #489 (1) | `forecasts.py`, `agent.py` → `app/services/`; `tests/test_module_boundaries.py` |
| #507 | #489 (2) | `services/recurrence.py`: next-due maths and the occurrence walkers |
| #508 | #489 (3) | `services/budgets.py`: spend vs budget, the budget-change log |
| #509 | #489 (4) | `services/accounts.py`: the balance SQL, credit utilization and interest |
| #510 | #489 (5) | `services/ownership.py`: `validate_category_account` |
| #511 | #489 (6) | `services/devices.py`: a push device's label |
| #512 | #489 (7) | `services/chart_palette.py`: the fold and the slot assignment |
| #514 | **#513** | five positional unpacks one assignment from a fetch; the scan now sees them |
| #515 | #489 (8) | `services/due_runners.py`; `ALLOWED_LAZY` empty, its criterion claimed |
| #516 | #489 (9) | `services/month_read.py`: every month figure; `insights.py` is a route |
| #517 | #489 (10) | `services/goals.py`: goal progress and projection |
| #518 | #489 (11) | `services/ask_tools.py`: **the security boundary**; `ask.py` is the route |
| #519 | #489 (12) | `services/history.py` + `helpers.history_filters`; `ALLOWED_EDGES` empty, #489 closed |
| this PR | **#520** | this record |

- **The issue named about half the edges.** An AST scan found 34 blueprint→blueprint imports in 15
  modules, against the issue's list of about a dozen. The test was written from the scan, not the
  issue.
- **The allowlist is checked in BOTH directions**: a new edge fails, and so does a listed edge
  that has gone, so every PR had to delete the lines it made false and the list could only
  shrink (28 → 0; lazy markers 7 → 0). Each PR's test run named exactly the edges it predicted
  before the list was edited. ⚠️ **Its positive control had to move once**: it asserted `main →
  budgets` existed, and part 3 deleted that edge. It now anchors on an import the finished state
  keeps (`main.py` importing a service).
- **The order was leaves first, not the issue's "outward from the `# lazy` imports".** Moving
  what others import (`budgets`, `accounts`, `transactions`' pure helpers) before what imports
  them meant every PR removed edges and added none. Moving Ask's tools first would have traded
  one edge for three service→blueprint ones.
- **The services rule is stronger than the criterion**: no service imports a blueprint either,
  so the cycles could not simply move into `services/`.
- **Sean chose the History split** (#519) from three previewed options: the balance walk in
  `services/history.py` with explicit args, the request-filter parsing in `helpers.py`, and each
  blueprint rendering its own `<tbody>` (`transfers._history_tbody()` is the twin). No service
  reads the request or renders a template.
- **Every moved guard was mutated at its new home.** Both `FOR UPDATE` locks (the schedules lock
  fails both race scenarios; the transfers lock fails `test_concurrent_runs_post_exactly_one_pair`),
  `validate_category_account` (8 isolation tests across all three callers), Ask's
  `_resolve_category` (`test_dispatch_cannot_total_another_users_category`), the two Jinja globals
  `accounts.py` now registers with `add_app_template_global` (4 failures each), and the finished
  boundary rule itself.
- **#513, found reading the due-runners**: `due = cursor.fetchall(); for (sid, …) in due` got past
  #491's scan, which matched an unpack only directly on the call. Five sites, both due-runners
  among them. The scan now flags an unpack through a name the SAME function bound from a fetch;
  per-function scoping keeps `build_budget_report(spend_rows)` and `category_spending()`'s by-name
  tuples quiet. Fixed before part 8, so the runners moved already reading by name.
- **Two traps hit and caught by counting.** A blanket `_advance_past` rename turned two tests into
  `testadvance_past_*`, which `python_functions = test_*` silently stopped collecting (1786 vs
  1788 passed, nothing red); diffing collected IDs against `main` found it. And a `web` rebuild
  started while `./test.sh` was running made pytest exit with `service "web" is not running`
  after behave passed, which a background wrapper reported as success. **Never rebuild `web`
  while the suite runs in it.**
- **`transfers` had two unmarked lazy imports** ("to avoid a circular import", no `# lazy`), which
  the lazy-marker test could not see. The edge test did, so they went with the last edge.
- **Pointers moved with the code**, including the two agent prompts in `.claude/agents/` that
  named `_load_history`'s `ORDER BY` pair, the `push.js`, `style.css` and template comments, and
  `test_history_row_shape.py`'s source path (its precondition test would have failed loudly).
- **Not seen in a browser:** push is not configured on dev, so part 6 proved Profile's device rows
  are built (the route builds them unconditionally) but not rendered; `test_push_devices.py`
  covers the render with push on.
- The untracked `budget-buddy-container-hardening-handoff.md` was **deleted** on Sean's request;
  its content lives in #497–#500.
- **Milestones:** #489, #513 and #520 are on `0.13.1`.

### The 2026-10-23 session: three review issues merged, and a hardening review filed

| PR | Issue | |
|---|---|---|
| #501 | **#491** | Rows read by column name everywhere; an AST scan keeps positional reads out |
| #502 | **#490** | `create_app()` starts no scheduler; `app/wsgi.py` is gunicorn's entry and the only scheduler start |
| #503 | **#492** | CI compares the migrated database with a fresh `schema.sql` one, object by object |
| this PR | **#504** | this record |

- **An outside container-hardening review** (an untracked
  `budget-buddy-container-hardening-handoff.md`, read at `b14ba7d`, never committed, deleted
  2026-10-24) became four issues: **#497** root-owned code, **#498** runtime lockdown, **#499**
  scan/SBOM/signing, **#500** the Postgres window. Its diagnosis held. Corrected on filing:
  its "done when" wanted `/healthz` to report the version (a standing decision says never;
  `/settings` does), it named `test_hardening.py` for compose assertions (that file is HTTP
  hardening), the `$HOME` check belongs to #498 not the optional `nologin` item, tmpfs is
  charged to `mem_limit`, and #499's scan starts report-only.
- **#491's issue listed about half the sites.** An AST scan found ~30 in 12 files (Ask tools,
  every chart payload, the schedule loops). Scope was commented on the issue first.
- **#490 kept the old-compose matrix row** rather than retiring it: pre-#402 files run the
  image's new CMD, and 0.12/0.13 files' `app:app` resolves through a lazy module attribute that
  builds via the factory and starts nothing. #483's shutdown-in-`run-scheduler` was deleted as
  unreachable. ⚠️ **Never add a root `wsgi.py`/`app.py`**: Flask's CLI imports those first.
  Verified on the built image in five boots by counting `APScheduler` threads. A mutation
  showed `@with_appcontext` on `run-scheduler` changed nothing (Flask's CLI pushes the context
  itself), so it went.
- **#492 compares catalog facts as sets**, not a `pg_dump` diff: column order is free, names
  and grants are compared. Replayed against `sql/38`–`41`'s real commits first (all match); a
  `schema.sql` carrying #314's `amount = amount` fails, naming each constraint. The script is in
  the classifier's `sql` filter. It ran for real on its own PR in Actions.
- **Found for #498:** gunicorn writes a control socket to `/home/appuser/.gunicorn/` at
  startup, which `read_only: true` would break. Commented on the issue.
- **Milestones:** #490, #491 and #492 were filed without one (as were #489 and #493) and were
  put on `0.13.1` once merged, so the milestone records what that release carries.

### Older sessions

Every session from 2026-08-17 to 2026-10-21 is in [`status-archive.md`](status-archive.md),
unedited (#493). Read it for the reasoning behind a decision, not for current state.

### `CLAUDE.md`'s status block as it stood on 2026-10-26 (moved here by #493)

> Moved out of `CLAUDE.md`, unedited, when its `## Current status` was cut down to current state
> and standing rules. The per-release detail below is history; the rules it argued for are
> restated briefly in `CLAUDE.md`.

▶️ **On `main`, not yet deployed (`0.13.1`'s content): #483** (the digest sent twice, #494),
**#491** (rows read by name), **#490** (the app factory: gunicorn runs `app.wsgi:app`, and the
compose file changes with it), **#492** (CI compares `schema.sql` with what the migrations build),
**#489** (the `app/services/` layer, #506–#519: no blueprint imports another) and **#513** (five
more positional row reads). Cutting it is Sean's call, with no deadline. **NEXT UP:** **#493**,
then the container-hardening issues **#497–#500**, in the order `docs/status.md` gives. ✅ **Prod runs `0.13.0`, shipped 2026-10-12** (27 PRs; three additive migrations
`sql/39`–`41`; `pypdf`; statement import #445–#474; the device list #437). The deploy log is in
`docs/status.md`: **#433's compose copy passed on its first real run** and left `db` untouched,
and RUNBOOK §3's Nginx upload block was added first and proven from outside (a 2 MB POST went
from Nginx's 413 to the app's response). ⏳ **Not yet checked by Sean:** his real Discover
export **in production** (the first real bank file, and the first live call on `anthropic`
1.12.1), a real phone screenshot, a multi-page PDF, and #437 on his phone. ⚠️ The Droplet's
banner says `System restart required`; a reboot takes Orbit Ops down too. **#36** stays
date-parked.

🛑 **THE MAC HAS NO CLONE OF THIS REPO** (2026-10-05). Every line of code lives in the VM, and
Droplet steps run from a Mac terminal (again since 2026-11-01; the VM had a route from
2026-10-30 until then). So "scp it from your
clone" copies whatever file is in the Mac shell's directory. A `diff` against that file is then vacuous, and at 0.12.0 it printed
`identical` over the stale v0.11.0 compose file. #433 (shipped in `0.13.0`, proven on its first deploy) makes the
workflows copy it themselves; as break-glass, use RUNBOOK §5's recipe:
a download pinned to a tag, checked against a hash taken from the repo at both ends. **Before
handing Sean commands for the Mac, check what exists there**, and give one command per copy box.
Rolling back past #402 still needs the old compose file first (RUNBOOK §5).

⚠️ **"Issue criteria are claimed by tests" is still NOT a required check** (re-checked
2026-10-23 against branch protection), so a red result doesn't block a merge. It's Sean's
setting.

🛑 **AN ISSUE BEING OPEN IS NOT EVIDENCE THAT IT IS OPEN WORK.** Kept as a standing rule now that
its examples are closed. On 2026-09-04 "#326 and #314, the two migrations" was proposed as the next
session's work when **#326 was not work at all** — Sean had decided on 2026-09-02 to close it as
premise-wrong, and a decision recorded in a comment leaves no trace in `gh issue list`. **Read the
comments, not just the body, before proposing any issue as work.** A mechanical milestone roll
cannot read comments either, so it always overstates the work.

🛑 **AN ISSUE'S SPECIFIED FIX CAN BE WRONG AGAINST THE PLATFORM, not just against the code**
(#314, 2026-09-16). It specified `CHECK (col = col)` to reject a NaN, on the premise that
`NaN <> NaN`. True in IEEE 754; **false in PostgreSQL `numeric`, which defines NaN as equal to
itself** so the type can be sorted and indexed. Verified against `postgres:16`: that constraint
accepts a NaN and stores it, so the migration would have applied cleanly, passed CI and protected
nothing. The working form is `<> 'NaN'::numeric`, and it is the **inverse of Python** — a guard
ported from the app layer into SQL keeps its shape and loses its meaning. `docs/gotchas.md` carries
the rule; `docs/status.md` carries the session.


⚠️ **The open milestone is `0.14.0`.** ✅ **`0.13.1` was closed on ship day** (2026-11-03, 49/49, #576 and #577 moved first). ✅ **`0.13.0` was closed on ship day** (2026-10-12, 42/42). ✅ **`0.12.0` was closed on ship day** (2026-10-05, 24/24). ✅ **`0.10.0` was closed ON SHIP DAY** (2026-09-11) at
`open=0, closed=25`, with its nine open items moved to `0.11.0` first — the corrective landing, and
the shape every milestone but `0.9.0`'s has closed at. `0.9.0` was closed 2026-09-03, late: it
shipped on 2026-09-02 but was left open to hold a backlog, so **seven commits landed after the
`v0.9.0` tag carrying a milestone for a version that had already shipped**. That contradicts the rule two
sections above — *exactly one is open at a time, closed when that version ships* — and it is the
only milestone in the project's history that has ever been open with work in it. Corrected in
#359; `docs/status.md` records how the boundary was drawn, including the two traps that make it
easy to get wrong.

⚠️ **[`docs/status.md`](docs/status.md) is the detail, and it lags `main` by construction** — it
describes the last session rather than the current tree, and it asserts rather than going quiet.
**Reconcile against `git log` and `gh issue list` at the start of every session.**

- ✅ **`0.12.0`, shipped 2026-10-05** (23 PRs, no new env vars, no migrations, **the
  compose file changed**). The **first** deploy failed at step 3c (`service "worker" is not
  running`), because the Droplet still held the v0.11.0 compose file. Production stayed up on
  0.12.0 with the safe single-worker path. After a tag-pinned, hash-checked copy, the failed job
  re-ran green: `redis:7-alpine` pulled, `worker-1` and `redis-1` started, `running version
  0.12.0` → `worker version 0.12.0 (matches 0.12.0)` → `Nothing to apply for phase after-pull`
  → `Announced 0.12.0 to 3 device(s).` Live `/healthz` 200, and the CSP header is served.
  ⏳ **Not yet checked by Sean:** the installed PWA under the CSP, `docker compose logs worker`
  showing `Scheduler running`, the `[INFO] [<id>]` lines (#404), and the first live model call on
  **`anthropic` 1.11.0** (request shape compared offline against 1.8.0: identical apart from the
  version strings).
- ✅ **`0.11.0`, shipped and verified 2026-09-24** (16 PRs, no new env vars, **one
  migration**). The deploy log read, in order: `backup ok` → `applying 38_money_is_finite.sql ...
  ok` → `running version 0.11.0 (matches 0.11.0)` → `Nothing to apply for phase after-pull` →
  `Announced 0.11.0 to 3 device(s).`, and live `/healthz` returned 200. `sql/38` was rehearsed
  first against a restore of that morning's production dump, because it fails the deploy if a NaN
  exists. The What's-new strip holds one block (the NaN refusal), on Sean's call: nothing else in
  the release is user-facing. ⚠️ **`anthropic` is now 1.7.0 (#379) and still has made no live
  model call**, so the first round trip is still a manual check in prod. ⚠️ The Release was
  **drafted, then published only after `main` was confirmed at the prep commit**. The tag is
  created at publish time, so a merge in between would have shipped a commit the prep never saw.
- ✅ **`0.10.0`, shipped and verified 2026-09-11** (13 PRs, no new env vars, no new
  migrations). `/healthz` 200 on the first attempt; `Announced 0.10.0 to 3 device(s).` Unlike
  `0.9.0` it carries **user-facing change** — the What's-new strip holds three blocks rather than
  one admin-only note. ⚠️ **`anthropic` STILL has not made a live model call**, now on `1.3.0`
  after two bumps (#342, #366); CI sets no key, so the first round trip remains a manual check in
  prod. ⚠️ **The release-prep PR must merge BEFORE the Release is published** — `release.yml`
  builds the release's *target commit*, so publishing first ships an image stamped with the new
  version whose What's-new strip names the old one, and **every check still passes**.
- ✅ **`0.9.0`, shipped and verified 2026-09-02** (35 commits, no new env vars, no
  new migrations). **All three of its first-time mechanisms passed in the real deploy log**, in
  this order: `Nothing to apply for phase before-pull — up to date.` → `running version 0.9.0
  (matches 0.9.0)` → `Nothing to apply for phase after-pull — up to date.`, then `/healthz` 200
  on the first attempt and `Announced 0.9.0 to 3 device(s).` The empty-pass migration case and
  the version-stamp assertion are now **proven**, not just written down. ⚠️ **Still unproven:
  `anthropic` 1.0.0 has made no live model call** — CI sets no key, so the first real round trip
  is the month read and the Ask box being exercised in prod by hand. ⚠️ The release carried **no
  user-facing feature at all**: the single `### Added` was the admin-only version stamp, so the
  What's-new strip holds one block naming a `/settings` card, and every `### Fixed` was a patch
  fix. The `0.8.0` milestone is closed at 47 issues; `0.9.0`'s stays open for its backlog.
  Dependabot **#342 was deliberately held out** of the bundle and rides `0.10.0`. The bundle
  briefly also held the ai-atlas landing card (#280); **#288 removed that card again on
  2026-08-24** after the project was abandoned and its repo deleted, and since it never shipped
  in a release its changelog entry was deleted outright rather than answered with a
  `### Removed` line — which is why nothing in `0.9.0`'s notes mentions it
- **The tracker is NO LONGER empty**, and its contents are now mostly **#309's output rather than
  #309 itself**. ✅ **The full-repo read is COMPLETE** (closed 2026-08-31, ten tranches): every
  tracked file — `app/`, `sql/`, `scripts/`, `tests/`, `.github/`, `.claude/` and the root build
  config — has been read once, on purpose. It filed **twelve issues**: **#312**, **#314**,
  **#315**, **#316**, **#319** (tranches 1–4), **#323**, **#324**, **#326**, **#328**, **#329**
  (5–7), **#333** (8) and **#339** (9). **#315** is still the one to read first (two categories
  sharing a name merge into one budget row and invent an overrun, which the AI month read then
  narrates as ground truth); **#328** is the loudest (the `scripts/` ingest pipeline cannot insert
  a row and has not been able to since the app gained users). **#36** stays date-parked to
  ~Dec 2026 with no milestone. (The open milestone at the time was `0.10.0`.)
  ⚠️ **`docs/status.md` carried the review's resume point, and it went stale THREE times** (#331,
  #337, #343) — every time because a tranche merged without touching it. **The loop ended because
  the work finished, not because the problem was solved**; the next tranche-shaped piece of work
  will reproduce it unless something mechanical links merging to updating
- ⚠️ **`anthropic` is on `1.0.0`** (#286, merged 2026-08-25) alongside the minor/patch group
  (#285). The major bump was read rather than rubber-stamped, because the mocked `_call_*_model()`
  seams mean a green suite says nothing about an SDK change. **`tests/test_sdk_call_shape.py`
  now closes that gap** — it introspects the installed SDK and asserts it still accepts what
  `ai.py` passes, with no network call and no key. ⚠️ #285 also proved the ruff double-pin real:
  Dependabot bumped `requirements-dev.txt` alone and CI went red until `ci.yml` matched
- ⚠️ **A green PR does not predict a green `main`.** The `changes` classifier fails open on a
  push to `main`, so an inert PR (docs) skips the expensive STEPS and meets them for
  the first time AFTER merge — that is #281, found by a landing-page change. Check the `main` run
  after every squash-merge, and do not re-run a red one before reading it: a race goes green on
  re-run and hides. ⚠️ **A skipped job reports `pass`, not `skipped`** — the steps skip inside a
  job that still succeeds, so `gh pr checks` prints "Tests pass" for a run that executed no
  tests, and it is indistinguishable from a real one at a glance (seen on #288). The number to
  trust is the `main` run, or the classifier's own `app=/image=/sql=` line in the "What changed"
  job log
- ✅ **The deploy handle is the version stamp, not `css_v`** (#305). The image is built with
  `--build-arg APP_VERSION`/`APP_COMMIT`, so `/settings` reports which build is serving and both
  deploy workflows fail if the running container is not the release they just deployed. **A
  release no longer needs a handle chosen before cutting** — which `css_v` did, and it proved
  nothing at `0.4.1` or `0.7.0` and worked at `0.8.0` only because the front-end overhaul
  happened to rewrite the stylesheet.
  ⚠️ **It is a build arg, NOT a `.env` variable** — `TAG` there records what compose was *told*
  to pull, which a stale or hand-restored `.env` can make lie. Do not add it to `.env.example`.
  ⚠️ **It is admin-only and must never reach `/healthz`.** This file proposed exactly that for
  months, against a deliberate decision written in `main.healthz` and `admin.integration_status`;
  `tests/test_version_stamp.py` now states the boundary so the suggestion cannot come back
- **Standing decisions that must not be re-opened** are listed in `docs/status.md`. Check there
  before re-filing anything that looks like an obvious improvement

### Standing decisions — settled, do not re-open

- **The development VM is deliberately locked out of the Droplet; Droplet steps are Mac-only**
  (Sean, 2026-11-01). This restores the 2026-08-14 isolation rule. The VM had a route from
  2026-10-30 through the JetBrains client's forwarded agent. Sean weighed the same thing through
  VS Code and decided against it, and the VM's key is gone from the Droplet. `Permission denied
  (publickey)` from the VM is the expected result: don't work around it or re-propose forwarding.
  Production changes are still confirmed with Sean first. The mechanics are in the gitignored `CLAUDE.local.md` §Droplet
  access.
- **Do not send a release notification for a release with no user-facing change** (Sean,
  2026-08-10). The only built-in lever is marking the GitHub Release as a pre-release —
  `release.yml` gates the announce step on `prerelease == false` — but that also suppresses the
  `:latest` update, so it is a misuse with side effects. Usually the right answer is that there
  is nothing to release.
- **#64's privacy design** (in-app feedback carries only what the user typed) — settled
  2026-07-30, do not re-open. Two deliberate deviations from the issue's own wording are worth
  keeping: the env var is **`FEEDBACK_GITHUB_TOKEN`**, not `GITHUB_TOKEN` (a magic name in
  Actions), and the HTTP call uses **stdlib `urllib`**, not `requests`.
- **#115's "the summary text comes from the Release notes body" was REVERSED by #131** (same day,
  before it ever deployed). Do not restore it from the issue's history — see the fixed-body
  gotcha for why the reversal *deletes* the injection surface rather than guarding it.
- **#133 is verified on a real device** (Sean, 2026-08-03). The "cannot be verified until the next
  release" caveat is DISCHARGED; do not re-raise it. It did **not** reopen #131.
- **#140 (Sonnet 5) stands on capability, not cost.** Intro pricing is not reliably cheaper once
  adaptive thinking (billed as output) and a ~30% tokenizer are in play. Do not re-file it as a
  cost win.
- **#111/#83 — the "colour is a pure function of the category" rule is deliberately reversed.**
  See the slot gotcha; it is safe only because the #108 fold caps the chart at 6 real slices.
- **#52 is closed as a one-off flake.** If it ever recurs, candidate fix **C** (pin buildx to the
  `docker` driver) still **does not work** — `type=gha` caching requires `docker-container`.
- **#37 (the unscheduled-backlog holding pen) was closed not-planned.** Its ideas and the standing
  rejection of *net worth over time* remain readable in the closed issue; **do not re-open it as a
  bucket.** Off the list for good: net worth over time (redundant with the net-balance-trend
  chart). ~~**CSV import**~~ was on this list too, and **was reversed by Sean on 2026-10-05**
  (#445): no reason for the rejection was ever recorded, and what shipped is a
  reconcile-and-fill tool rather than a bulk loader. It compares a statement with the ledger and
  adds nothing that isn't shown and checked.
- **#33's design fork was decided YES** (Sean, 2026-07-28), against a recommendation to keep it
  read-only: the daily job also runs the due-runners server-side, for every user.
- **Three candidates checked and deliberately NOT filed** (2026-08-03): Flask-Login's 345
  deprecation warnings (**0.6.3 is the latest release**, so there is nothing to bump to); a second
  latent xdist race (schema checked — `push_subscriptions.endpoint` really is the only
  globally-unique non-user-scoped column besides `users.username`); and #36's trigger date
  (verified, not assumed).

**Parked with a trigger:** **#36** budget-report-v2-reads-history (~Dec 2026, when the 6-month
window sits fully inside logged history). The **only** date-parked item, and it correctly carries
**no milestone** — calendar-gated scope is not part of any release.

**Roadmap:** the issue tracker is authoritative — **recount from `gh issue list` rather than
trusting any figure written here.**

### Release history — the reusable lessons

⚠️ `CHANGELOG.md` is the durable per-change record and the GitHub Releases carry the ship notes.
What is kept here is only what a future session would otherwise re-derive.

- **`0.7.0` (2026-08-17) — prod runs `ghcr.io/caddismaster/budget-buddy:0.7.0`.** Variable-amount
  bill alerts (#191) and pending rows pinned to page 1 (#210). One additive migration
  (`sql/35_variable_bills.sql`), applied automatically by `release.yml` step 2. Reusable lessons:

  ⚠️ **`css_v` could not verify this deploy, and neither could anything else public** —
  `app/static/` was byte-identical to `0.6.0` and `sw.js` still read `bb-static-v3`. The deploy
  was confirmed from the box's own output instead, which is the only place the ordering is
  observable: `pinned TAG=0.7.0` → `backup ok` → `Applied 1 migration(s).` → pull → up, with
  `db … Up 6 days` proving the database container was **not** recreated. Ask what will be
  observable from outside *before* cutting.

  ⚠️ **Three of the four defects fixed this cycle were in the release tooling, not the app**,
  and each was found by *using* it rather than by testing it — the suite was green throughout.
  Two were the same defect recurring in the same file days apart, past a comment describing it
  exactly. That is the case for changing a mechanism rather than a document; see
  `docs/testing.md`.

- **`0.6.0` (2026-08-10) — shipped `ghcr.io/caddismaster/budget-buddy:0.6.0`.** Background jobs
  you can check on (`app/jobs.py`, the `/settings` panel) plus `scripts/release_prep.py`. One
  additive migration (`sql/34_job_runs.sql`). Verification lessons, all reusable: **the app logs
  NOTHING when the scheduler starts**, so an empty `logs | grep -i scheduler` is not evidence —
  what discriminates is the **thread**, `docker compose exec -T web sh -c 'for p in /proc/[0-9]*;
  do for t in $p/task/*; do cat $t/comm 2>/dev/null; done; done | sort | uniq -c | sort -rn'`
  showing an `APScheduler` line. **`job_runs` is EMPTY immediately after a deploy**, so the panel
  reads NEVER for every job until the daily pass fires — correct, but the first sight of a new
  panel reading NEVER looks exactly like a fault; do not report it as one. And **`pywebpush`
  2.4.0's real delivery is confirmed only as far as the SEND** — the suite stubs `_call_webpush`
  by design, so whether a notification *appeared* still needs a human looking at a phone.
- **`0.5.0` (2026-08-03)** — the Sonnet 5 move and the integration-status panel. ⚠️ **The `css_v`
  deploy check only works when the release CHANGED the CSS** — it proved nothing for `0.4.1`.
  Check `git diff <lastTag>..HEAD -- app/static/style.css` before relying on it. The strongest
  check is **importing a module that did not exist in the previous image**, which is a fact about
  the running code rather than about metadata.
- **`0.4.1` (2026-07-31)** — feedback, release notifications, Python 3.14. ⚠️ **`v0.4.0` was
  tagged and WITHDRAWN at the approval gate, never deployed** — do not treat it as a shipped
  version, and there is deliberately **no `0.4.0` milestone**. Three things that forced or
  followed from it: **`github.event.release.body` is FROZEN at trigger time** (editing the notes
  does not change an in-flight run, and re-running replays the original payload), so combined
  with the announce logic living inside the already-built image **there is no way to change a
  release's notification after publishing** — it takes a new version; **cancelling a release run
  is safe ONLY at the approval gate** (confirm with container uptime + the absence of a new
  `backups/pre-deploy-*` dump); and **two PRs that both add a `## [Unreleased]` entry WILL
  conflict in `CHANGELOG.md`**, which is not a sign either branch is wrong. Three findings from
  the 3.14 work: `--only-binary=:all:` fails on `http-ece` **identically on 3.11**, so always run
  the same probe against the CURRENT runtime before calling a result a regression; **a
  warning-count explosion can be one warning** (345 vs 7, every one `flask_login`'s deprecated
  `datetime.utcnow()`) so count **distinct messages** before reacting; and **Dependabot's ignore
  state is not in `.github/dependabot.yml`** — it lives inside Dependabot and is cleared by
  commenting `@dependabot unignore python` on the original PR.
- **`0.3.1` (2026-07-31)** — the colour-collision fix, cut hours after `0.3.0`. ⚠️ **This was a
  shipped defect that had been identified, filed, judged low-risk and released anyway** — and the
  judgement was wrong on evidence already in hand. **If a known defect's trigger condition is
  "the user has more than N of something", check what N is on the real account before calling it
  unlikely.**
- **`0.3.0` (2026-07-31)** — the triaged backlog, the doughnut fold, automated issue triage and
  the dev-tooling pass. Process notes worth not repeating: **a PR merged out from under an
  in-flight session**, whose symptom (PR head frozen while the branch ref moves on) reads exactly
  like GitHub lag — **`gh pr view --json state` distinguishes them in one call**; a squash-merge
  means a stacked branch must be **rebased** (`git rebase --onto origin/main <old-base>`), not
  merely retargeted; and **CI only triggers on PRs targeting `main`**, so a stacked PR shows "no
  checks reported" and looks broken when it is merely unrunnable. ⚠️ **Four issues running (#87,
  #83, #86, #108) had a specified approach that was wrong on contact with the code** — treat a
  filed approach as a hypothesis and check it before building it. Also: the local dev database was
  wiped and reseeded from `seed_dev.py`, so the old hand-built demo data is gone deliberately
  (`docker compose exec web python scripts/seed_dev.py --username sean`).
- **`0.2.0` (2026-07-28)** — the first FEATURE release under the rebuilt envelope, and the first
  end-to-end exercise of issue → PR → Release → approval gate → automated deploy carrying real
  behaviour. **Push delivery was confirmed on the actual phone** — the one claim no test can make.
- **`0.1.0` (2026-07-27) — the repository reboot.** Kept because it explains why this repo starts
  at `0.1.0` with no earlier tags and why several conventions exist: the app was mature and
  unchanged, and the *envelope* around it was rebuilt — issue→PR workflow, CI+CD in Actions, ghcr
  instead of Docker Hub, a non-root image, `/healthz`, a least-privilege `budget_app` DB role, a
  non-root `deploy` user, and the stack moved `/root/budget-buddy` → **`/opt/budget-buddy`**.
  ⚠️ **The numbered `sql/` files are NOT replayable** — `schema.sql` is the only fresh-DB
  artifact, which is why `--baseline` exists. Docker Hub stopped being the source of truth at the
  cutover and its images were retired 2026-07-28; if ghcr is ever unreachable, **roll forward
  rather than back**. The retired `deploy.sh`/`promote.sh` remain in git history
  (`git show v0.1.0:deploy.sh`). Smoke aside carried over: POSTing `/insights/generate` without
  the form's year/month caches the CURRENT month, not the last complete one — the UI always sends
  them, so it only bites hand-rolled requests.

### Release ledger

⚠️ **`CHANGELOG.md` (committed) is the authoritative record** — do not duplicate it here.
It carries `## [Unreleased]` plus a `## Prior history` summary of the `v1`–`v10.15.0` era,
whose full detail lives in the archived repo's tags and release notes.


## Milestone convention — the full rule

> Relocated from `CLAUDE.md` on 2026-08-17. The short form is in `CLAUDE.md`; this is the detail.

**Milestones = what shipped in a release** (#183, backfilled 2026-08-10). One per released
version, holding the issues **resolved in that release cycle** — not strictly "which PR closed
it", since an issue can be resolved in one cycle and closed by a PR that lands in the next.
Exactly **one milestone is open at a time** (the next release); it is **closed when that version
ships**. An issue closed `NOT_PLANNED` gets none — abandoned scope is not part of any release —
and neither does a date-parked item like #36.

⚠️ **There is deliberately NO `0.4.0` milestone.** That tag was cut and **withdrawn at the
approval gate**; it never deployed, and its contents shipped as `0.4.1`. A milestone means *what
users actually got*, so creating one would assert a release that never happened. ⚠️ `0.3.1`
*does* have one — it was a real shipped patch, not a re-cut of `0.3.0`.

⚠️ **This convention lapsed once already** — used for `0.1.0` and `0.2.0`, then dropped for four
releases, which is why `0.3.0`–`0.6.0` had to be reconstructed from `git log <prev>..<tag>` and
each PR's `closingIssuesReferences`. That reconstruction is possible but tedious; assigning at
filing time costs nothing.
