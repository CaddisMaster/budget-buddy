# Testing

> Split out of `CLAUDE.md` on 2026-08-17. Read before adding or changing tests,
> and before any change that sweeps across files.

## Testing

Run with **`./test.sh`** (args pass through to pytest, e.g. `./test.sh -k semimonthly`).

## The behave scenarios (#356 — the BDD pilot)

`tests/features/*.feature` are executable Gherkin, run by **behave**. `./test.sh` runs them
**before** pytest, in the slot ruff uses — inside the `flock`, before the `exec`, fail-fast — and
**only when given no arguments**: a targeted `./test.sh tests/test_x.py` or `-k foo` is aimed at
pytest. `SKIP_BDD=1` skips them, mirroring `SKIP_LINT=1`. CI runs them as a separate step in
the Tests job (it calls pytest directly, never `test.sh`) and inside the shipped image.

- ⚠️ **Always `python -m tests.run_behave`, never bare `behave`.** Measured on 1.3.3: a missing or
  empty features directory exits 1, but **a run that selects zero scenarios exits 0** — a tag
  filter matching nothing, or a feature with no scenarios. The wrapper counts scenarios that
  passed or failed from behave's own model and fails on zero. `test_behave_harness.py` runs it
  in a subprocess against each case and asserts no script invokes bare `behave`.
- ⚠️ **behave's own `Took …` line undercounts by ~10×.** It times steps only, not the
  `before_scenario` hook where the users are created (bcrypt). Time the process instead: the
  pilot's 12 scenarios were ~5.6s wall, the same as their 12 pytest twins run serially (~1.2s
  since #384 made test users cheap to hash). **behave
  has no parallel mode**, so a scenario always costs what a serial pytest test costs.
- **The prefix is `__behave__`**, never pytest's — `tests/features/environment.py` is conftest's
  fixtures rebuilt as hooks, and `test_behave_harness.py` asserts neither prefix starts the
  other. Serial means one fixed prefix suffices; a sharding layer would need a per-shard one.
- **Step functions carry distinct names**, not behave's customary `step_impl` everywhere, which
  ruff reports as F811. Step fields use **constrained types** (`{who:Who}`, `{frequency:Freq}`):
  parse's bare `{}` is a lazy `.+?` that spans spaces, so "a paused monthly … schedule" matched
  the generic "a {frequency} {kind} schedule" step with `frequency="paused"`.
- Steps must not import from `environment.py` — behave loads it itself, so an import is a
  second copy of the module.
- 🛑 **Every step file imports `tests/features/support.py` first, and no step file imports
  another** (#389, both asserted in `test_behave_harness.py`). behave hands every step matcher one
  shared type registry, compiles patterns lazily, and loads `steps/` **alphabetically**. So a
  step file using `{who:Who}` that sorts before the file registering `Who` crashes the whole run
  with `ValueError: format spec 'Who' not recognised`. That was measured with a probe, not
  inferred from the source. Shared types and `_user` live in `support.py`, outside `steps/` and
  defining no steps. Shared *steps* ("user A is signed in") live in `steps/common_steps.py`: an
  imported step file would run twice and register every step twice.
- 🛑 **Neither runner may lower the logging level a test checks (#404).** behave's log capture sets
  the ROOT logger to INFO around every scenario, and pytest's `caplog.at_level(logging.INFO)` lowers
  the logger it captures from. Either one makes an INFO line production drops look logged, and
  between them they hid #404's defect from both its old test and its new scenario. `run_behave.py`
  passes `--no-logcapture`, and `log_steps.py` asserts the root is at WARNING before reading. Read
  the app's real handler (`app.logs.handler.setStream(buffer)`), or plain `caplog` without `at_level`.
- Default output is `progress3`: one line per scenario, and a failure printed inline with its
  step, `file:line` and assertion message. `progress` drops the message; `pretty` lists every step.

## Which tests get behave, and which stay pytest (#357)

Decided 2026-09-24: **behaviour only, and the boundary is provisional** (#357 option 3). Answer
two questions about the test you are about to write. Both are about what is in front of you, and
neither asks you to judge whether your test is "behavioural":

1. **Are you transcribing a `Scenario:` from the acceptance criteria of the issue you are
   closing?** No → **pytest**. A regression test, a guard found while working, a structural check
   — anything not written as Gherkin first — is pytest.
2. **Does its `When` drive the app as a user?** That means a request through `client_a`,
   `client_b` or `admin_client`, or a job run over that user's data (the schedules runner, the
   daily reminders pass). No → **pytest**, even though it started as Gherkin. That covers pure
   functions (`compute_initial_semimonthly_due`), repo-file checks (the ruff pins, the migration
   phases, the design tokens), doc claims, and **checks on a stored value that needs a user only
   as setup**.

**Both yes → a `.feature` scenario** under `tests/features/`. For example, #357's own
"`docs/testing.md` states the rule" scenario fails question 2 and is not a behave scenario.

⚠️ **Question 2 was tightened on 2026-09-24, the day it was written (#384).** It first asked
"does it need a user row?", and #384's "test users are hashed at cost 4" passed that question.
That test creates a user and reads the stored hash, but no user does anything in it, so it belongs
in pytest. Needing the database is not the same as having an actor, and the actor is what makes
Gherkin read well.

**Why this boundary, not "everything":**

- **Most invariants have no actor.** In Gherkin, "Given two files pin ruff, Then they agree" is
  just an assertion in costume. It is longer and indirect, and it says less than a docstring. The
  files that make CLAUDE.md's rules mechanical (`test_lint_local.py`,
  `test_migration_phases.py`) would lose directness for nothing.
- **behave is serial, and nothing else about it costs more.** Measured on the pilot, a scenario
  costs what the same test costs in pytest with `-n0`. The only difference is that behave has no
  `-n` to reach for. The boundary is how the suite stays short, and a short suite is what makes
  CLAUDE.md's "do not ration test runs" affordable.
- **Question 2 tracks the cost.** A test that drives the app as a user needs users in the
  database. That is exactly where Gherkin reads well (an actor, an action, a result) and where the
  per-scenario setup is spent.

**The runtime cost, measured 2026-09-24 on `jupiter` (8 cores), ~1357 pytest tests + 12
scenarios**, before and after #384 put test users at bcrypt cost 4. The same method was used for
both columns: only `TEST_BCRYPT_ROUNDS` changed, and each run's pass count was checked.

| | cost 12 (before #384) | cost 4 (now) |
|---|---|---|
| behave, the 12 pilot scenarios | 5.6–5.7s, ~0.47s each | **1.2–1.3s, ~0.1s each** |
| pytest, `-n 10` (the default) | 63–64s | **15–16s** |
| pytest, `-n0` | 380s | **58s** |

A bcrypt hash takes 0.183s at cost 12 and 0.001s at cost 4. Test users were hashed at 12 until
#384, and every `users` fixture and every scenario creates two. That was most of the suite's time,
not just behave's. `tests/test_bcrypt_cost.py` holds both sides: test users at 4, the app at 12.

⚠️ **Connections are pooled since #401, and a run now opens ~300, not ~10,000.** Measured on
`budget_test`'s `pg_stat_database.sessions`: **10,247 → 304**, and pytest went from ~13s to ~6s.
The ports problem below was the symptom. An instrumented serial run showed where they came from:
3,174 from the app's `db_cursor()`, and **6,793 (96% of the rest) from `tests/helpers.py`**, mostly
`_delete_user`/`_create_user`/`_seed_basic_data` around every test. Both now borrow from
`app.db`'s pool. The helpers go through `_PooledConnection`, whose `close()` returns the connection,
so none of them changed shape.

🛑 **A race test must warm the pool first: `helpers.warm_the_pool(n)` before the barrier.** A
thread that finds a warm connection runs at once, and one that must open a fresh connection starts
milliseconds late, so the threads serialize and the race never happens. Measured with `FOR UPDATE`
removed, 20 runs each: the page-load race scenario went red **20/20 without the pool and 0/20 with
it**, and the transfer race **0/20**. Every run stayed green while the tests had stopped checking
the lock. With the warm-up, all three are 20/20 again. `n` above `POOL_IDLE_MAX` (4) cannot all
stay warm.

⚠️ **A fast suite ran out of ports, and the dev container now reuses them.** Every
`get_db_connection()` opens a fresh TCP connection, and a full run opens **~9,000**. Each one
holds its local port in TIME_WAIT for 60s against a range of 28,232 (32768–60999). At 63s a run
the ports drained as fast as they were used. At ~15s, **the third back-to-back `./test.sh` failed
every connection** with `psycopg2.OperationalError: … Cannot assign requested address`, which
shows up as hundreds of errors across files nobody touched. `docker-compose.override.yml` sets
`net.ipv4.tcp_tw_reuse: 1` on `web` (dev only; the Droplet has no override). After that, six
back-to-back runs passed and TIME_WAIT levelled off at ~11,200. **If you see that error,
`docker compose up -d web` to pick up the sysctl** — a container started before this change does
not have it. CI is unaffected: it runs the suite once, on the runner.

Applying the rule to today's suite, **at most 627 of the 1178 test functions** could become
scenarios. That is the count needing a user row, and the tightened question 2 admits fewer.
Converting all 627 at the measured serial cost is roughly **30–60s of behave** (627 × ~0.043s, the
serial pytest average, up to 627 × ~0.1s, the per-scenario figure). The parallel pytest run it
would replace takes 15s for the *whole* suite, so even this bounded rollout makes a full run
noticeably longer. Converting everything (option 2) is ~58s serial, plus whatever sharding layer
is then built to escape it.

**Existing tests are not converted just because they now qualify.** An area moves over
deliberately, as a stage of #355. Its pytest twins are deleted only after each behaviour is broken
in `app/` and the scenario is shown to fail, which is the oracle #356 used.

**Re-open this decision** (#355 carries the thread) when either of these happens first:
- behave's wall time on a full `./test.sh` passes **15s**, as long as the whole parallel pytest
  run (lowered from 30s in #384, when pytest itself fell from 63s to 15s)
- a **third area** beyond schedules has been converted, so there is evidence and not a prediction.
  **Transfers is the second** (#389, 2026-09-24), so the next conversion is the one that triggers it

### Converted areas

| Area | Issue | Scenarios | Twins |
|---|---|---|---|
| schedules | #356, #395 | 12 | **deleted** in #395 (11 twins; the create-from-today scenario had none). The pilot had kept them as the oracle |
| transfers | #389 | 10 | **deleted**, after every behaviour was broken in `app/` and its scenario went red |

⚠️ **#389's mutation pass found two old twins that could not fail.** Removing the same-account
check made the app record a transfer from an account to itself: an expense and an income that
cancel out. The balance didn't move, which is all `test_transfer_to_same_account_rejected`
checked, so it passed. The scenario checks the refusal message and that nothing was recorded.
And deleting the transfer badge left `test_history_renders_transfer_row` green, because its
`b"Transfer"` is also in the nav's "Transfers" link. **Converting is a chance to re-check what a
test asserts, not just to re-type it**, and running the mutation against *both* runners is what
showed it.

⚠️ **#395's pass found a gap the twin and the scenario SHARED.** Dropping `user_id` from the
due-runner's SELECT makes user B's run post A's schedule, but under **B's** id. Both versions
counted A's *ledger*, which stayed at 0, so "B's run never posts A's schedule" held while it was
being broken. The scenario only went red through a foreign-key error in teardown, which is not
an assertion. The step now counts by `schedule_id` (`helpers.count_posted_from_schedules`),
and it also asserts every such row landed in the owner's ledger. Each assertion was shown red
on its own. **When the rows a check counts are selected by the very column the mutant
corrupts, the check cannot see the mutant.**

## The suite's own database (#400)

`test.sh` drops and rebuilds **`budget_test`** in the dev Postgres container from `sql/schema.sql`
before behave, and again before pytest, then runs both with `-e DB_NAME=budget_test`. The dev
server in the same container keeps its own environment, so the dev database is never touched.
Verified across a full run: identical row counts, and Postgres's insert/update/delete counters for
the dev database did not move.

- **Why:** test users were prefixed and torn down, but anything that sweeps *every* user
  (`materialize_all_users()`) reached the real dev users on every run.
- **No cached template.** The whole build measured **~0.3s**. That's cheaper than deciding
  whether a template is stale, and it builds exactly what CI's "Load schema" step builds.
- 🛑 **Both runners refuse a database that already holds users**
  (`helpers.refuse_a_database_that_holds_users`: pytest's `pytest_configure`, behave's
  `before_all`). A fresh test database has none, and a real one does. It is checked by emptiness,
  not by name, because CI's database and the dev one are both called `budget`. Removing the
  `-e DB_NAME` from `test.sh` makes the run stop at the dev database's users (exit 1) instead of
  sweeping them. ⚠️ Under xdist the pytest check runs **only in the controller**, before any
  worker exists. A late worker would otherwise see its siblings' fixture users.
- ⚠️ **Running `pytest` by hand in the container now refuses**, because it inherits the dev
  server's `DB_NAME`. That's intended. `./test.sh <args>` is the way to run a subset, and it
  rebuilds the database too.



#309 read every test asking **"can this fail?"**. #396 asked **"does it still earn its place?"**,
file by file (the table is in #399's body). **The suite turned out to hold very little
redundancy**: 11 schedule twins (#395), two tombstone files, three duplicate pairs, and two tests
that had never run. Most of what the audit found was tests that **could not fail**, not tests that
were unneeded.

**Method, so it can be repeated:**
- `coverage` with `dynamic_context = test_function` over a serial pytest run, plus behave under
  its own context. From that: each file's lines that no other file reaches, and pairs of tests in
  different files that run **identical line sets** (≥30 lines). Coverage is a place to look,
  never a verdict. It can't see an assertion, a CHECK constraint or CSS. 11 files reach no line
  of their own and are all keeps, because each is the only thing that *checks* lines others merely
  run. It isn't installed. `pip install --target /tmp/covlib coverage` inside the dev container,
  then `PYTHONPATH=/tmp/covlib`, is enough.
- **Every deletion is a mutation, not an argument.** Break what the test guards, run the suite
  without it, and show that another test goes red.
- **Clean up after a mutant that crosses users.** An unscoped due-runner writes rows that point
  at another user's account, and the teardown then fails with a foreign-key error in every later
  test. `materialize_all_users()` sweeps *every* user, so until #400 it also wrote into the dev
  database's real dev users. Since #400 the suite has its own database, and the next `./test.sh`
  rebuilds it, so a mutant's debris lasts only until then.

🛑 **A test that skips before asserting anything has not run, and nothing says so.** Two tests in
`test_profile_settings_login.py` skipped whenever push or feedback was unconfigured, which is
always true in CI and dev. One of them was the **only** check that the feedback form's
public-posting warning sits above the fields. Moving it below "Send report" left all 1338 tests
green. The skip named another file as "the always-running copy", and a meta-test guarded that
pointer, but the copy never checked position. **Turn the feature on with `monkeypatch` and
assert, rather than skip.** A skip that follows an assertion, like `test_state_first_pages`'s
"the form really is absent", is fine.

## Every promised scenario is claimed (#358)

The `Acceptance criteria` PR check (`.github/workflows/criteria.yml` →
`scripts/check_criteria.py`) reads every issue the PR **closes**. It takes the `Scenario:` titles
inside the Gherkin fences under the issue's **"Acceptance criteria"** heading, at any level: issue
forms render it as `###`. It fails the PR if any title is not claimed. Three ways to claim one,
matching the title case-insensitively with whitespace collapsed:

| Where the criterion is implemented | Claim |
|---|---|
| a pytest test | `@pytest.mark.criterion(384, "Test users are hashed at low cost")` — two **literals**; anything else is an error, not a silent miss |
| a behave scenario | the same title, tagged `@issue-384` on the scenario, its `Rule:` or its `Feature:` |
| nothing a test can hold (docs, process, a measurement) | a PR-body line `Verified by hand: #384 "The saving is measured, not assumed" — what you checked` |

Which of the first two to use is #357's rule above. The claim follows the test; it doesn't decide
where the test goes.

- ⚠️ **A wrong criterion is corrected in the ISSUE**, and the check reads the issue at run time, so
  the implementation never has to bend to match a bad spec. A claim left behind by the correction
  is a **warning, not a failure** (`test_correcting_the_issue_leaves_a_stale_claim_as_a_warning_only`).
  **Editing an issue does not trigger the check**, so re-run the workflow afterwards. Editing the
  *PR body* does trigger it (`edited`).
- ⚠️ **Only the "Acceptance criteria" section counts.** Issues quote other issues' Gherkin to
  explain themselves, and #358's own body quotes a scenario from #324. A column-0 `#` inside a
  Gherkin fence is a comment, not a markdown heading, and does not end the section.
- ⚠️ **It fails closed.** If `gh` cannot read the PR or an issue, the step exits 2 and says so. It
  is its own workflow and is **not gated by `ci.yml`'s `changes` classifier**, which fails open on
  a push to `main` (#281). A PR that closes no issue (Dependabot) or only issues without criteria
  (bugs) passes and prints why.
- **Nothing is backfilled.** The check only reads the issues of the PR it runs on, so the history
  before #358 is untouched. Run `python3 scripts/check_criteria.py --pr <n>` locally against any PR
  to see its table; the two PRs merged just before it (#383, #385) fail and name six scenarios
  between them, which is the gap #358 described.

⚠️ **`test.sh` runs `ruff check` FIRST and stops if it fails** (#264). Ruff used to exist
only in CI, so an unused import was invisible locally and turned the remote build red —
#263 orphaned four imports in `goals.py`, the local suite was green, CI failed on `F401`,
and a ~4-minute pipeline re-ran for a one-line fix. **`SKIP_LINT=1 ./test.sh`** is the
escape hatch when you already know a stray import is there and want the test signal first.
Fail-fast was chosen over warn-and-continue deliberately: a warning you can ignore is a
warning you *will* ignore, which is how this reached CI to begin with.

- ⚠️ **The ruff version is pinned in ONE file: `requirements-dev.txt`** (#426). CI's
  `astral-sh/ruff-action` reads it with `version-file:`; it used to carry its own
  `version:` literal, and `.pre-commit-config.yaml` a third as ruff-pre-commit's `rev:`.
  Dependabot edits `requirements-dev.txt` only, so six groups in a row (#285 … #419)
  went red on the equality test and needed a hand-made commit. The action installs the
  *newest* ruff when unpinned, and **`version-file` fails open** — on a parse failure it
  warns and installs `latest` in a green job — so the Lint job's next step compares the
  action's `ruff-version` output with the pin and fails otherwise.
  `test_lint_local.py` executes that step's script (pin, newer, missing) and sweeps every
  config file for a second pin, with the real one as its positive control. The
  pre-commit ruff hook was dropped rather than kept in step: pre-commit was not installed
  in the working clone, and `./test.sh` lints first.
- ⚠️ **The `exec` and the `flock` are untouched.** Ruff runs *before* the `exec`, so the
  lock on fd 9 is held across it and inherited by pytest exactly as before — verified:
  a second run is still refused, and `kill -9` on an in-flight run still frees the lock.
  Option C in #264 (drop the `exec`, run both, exit non-zero if either fails) was
  rejected for exactly this reason; it would have rewritten documented lock reasoning to
  buy test output on a lint failure, which `SKIP_LINT=1` already provides.
- ⚠️ **The container probe covers ruff as well as pytest** (`web_has_dev_deps`). A
  container built before #264 has pytest but no ruff; probing only pytest would send it
  down the "use the live container" path and then fail on every run. It falls through to
  the throwaway path instead, which rebuilds and fixes it — the same self-healing the
  pytest probe was written for.
- ⚠️ **`kill -9` on a run still orphans the container-side pytest** (unchanged by this,
  and unrelated to the lock, which the kernel frees). Check with `docker top`, not
  `exec ps`; `docker compose restart web` is the reliable cleanup, since the slim image
  has no `kill` binary and `docker top` reports host PIDs you cannot signal.

⚠️ **`test.sh` REFUSES TO RUN while another run is in flight** (#206) — an advisory
`flock` on fd 9, taken before anything expensive and never released, so it survives the
final `exec docker compose …` and the kernel drops it when the run ends (including a
`kill -9`, which a marker file would not). This is the guard that actually holds, because
`test.sh` is the one place **every** path goes through. Set `TEST_SH_LOCKFILE` to override
the path; a machine with no `flock(1)` warns and continues rather than refusing.

⚠️ **`runtests` is GONE** (2026-08-17). It was a machine-local wrapper that sent the suite to a
visible tmux pane; tmux was retired with the terminal front end, so **`./test.sh` is the only
path** and a stale `runtests` on `PATH` should be deleted rather than repaired. The `flock` above
is unaffected — it always was the guard that actually held, and it lives in `test.sh` itself.

⚠️ **`ws-test` is gone too** (2026-08-26), and it is worth knowing it existed. tmux came back
briefly on 2026-08-25, and with it a per-project `inotifywait` loop that re-ran `./test.sh` on
every `close_write` under `app/` and `tests/`. It was retired with tmux the next day, so
**nothing re-runs the suite on save any more — every run is one you started by hand.** If you
find yourself editing and wondering why no tests ran, that is why.

⚠️ **If a watcher is ever rebuilt, it must stay a plain `inotifywait` loop.** `watchexec` and
`entr` were both tried and both hang: `test.sh` drives `docker compose run`, which attaches to a
**controlling** terminal, and watchexec puts the child in its own process group — so the child
gets a pty on stdin but no controlling tty, and docker's attach waits forever at
`Container … Created`. Wrapping it in `script -qec` to fake a pty hangs in a second, different
place. The retired script and its full write-up are in `personal-vault/infra/vm/tmux/ws-test`.
This is a property of `test.sh`, not of tmux, so it will bite the same way under any front end.

It runs in a throwaway `web` container on the image's Python 3.15 — no local venv;
`requirements-dev.txt` adds `pytest`, `pytest-xdist` and `ruff`. Needs the dev `db` container up: the suite
runs in a **`budget_test` database inside it** (#400, see below), never the dev database itself. Also runs in **GitHub Actions CI** on every push/PR (`.github/workflows/ci.yml`,
`postgres:16` service + `schema.sql`) — but **only when the diff can affect behaviour** (the
`changes` job's `app` flag; a docs-only PR skips the suite and the job still reports success).
**When `Dockerfile`/`requirements*.txt` change, the suite ALSO runs inside the built image**
(`docker-build`'s "Test suite runs inside the shipped image") — the runner's Python is not
necessarily the shipped one, so a base-image bump used to go green having tested the runtime it
was replacing.

**`test.sh` takes one of two paths and says which:** if the dev stack is up it runs the suite
inside the **live `web` container** (`docker compose exec`) — no container created, no image
built, no dependencies installed; otherwise it falls back to a throwaway `run --rm --build`. A
container started before the `dev` stage existed has no pytest, and one built before #264 has no
ruff, so the script probes for **both** (`web_has_dev_deps`) and falls back rather than dying on
an import error. Both paths run the same image, and the lint step uses whichever path was chosen.

**⚠️ `tests/conftest.py`'s `TEST_PREFIX` is PER-WORKER** — `"__pytest__" + PYTEST_XDIST_WORKER`
— and that is the single thing making `-n auto` safe. Workers are separate processes sharing ONE
database; with a shared prefix they all create and tear down the same three users, and a run
produces hundreds of errors (verified: 424 errors + 1 failure with the prefix hardcoded). The
env var is absent serially, so the prefix is then exactly `__pytest__` and nothing changes.
**Never hardcode `__pytest__` in a test** — build names from `TEST_PREFIX`. Two files had done
so and were fixed in #71 (`test_admin_backup.py`'s log assertion, `test_seed_dev.py`'s
`SEED_USER`); a third literal in `test_hardening.py` is a deliberately-nonexistent username and
is fine.

**⚠️ The prefix rule is WIDER than usernames: it covers any GLOBALLY UNIQUE column** (#128,
2026-07-31). `TEST_PREFIX` protects rows scoped by `user_id`; it does nothing for a column whose
uniqueness spans every worker by definition. `push_subscriptions.endpoint` is the one such column
today, and `test_push_reminders.py` hardcoded endpoints for months — two workers then addressed
ONE row and the helper's `ON CONFLICT (endpoint) DO UPDATE SET user_id` silently reassigned a
device mid-test. Every endpoint that reaches the DB now goes through `EP()`; `test_release_announce.py`
builds its own from `TEST_PREFIX` for the same reason. ⚠️ A **broadcast** test compounds this — it
SELECTs every row globally, so assert on **your own endpoints, never a total count**, and make a
failing seam fail **selectively by endpoint** (an unconditional `PushGone` stub deletes a parallel
worker's subscriptions).

**⚠️ Adding tests can expose another file's latent race** by changing xdist's work distribution —
#126's 22 new tests turned #128 red, in a file that PR never touched. Before assuming you broke it
(or that it is "just flaky"): `git diff --stat main~1 main -- <file>` and `grep -c TEST_PREFIX <file>`.
A file that writes shared state and references the prefix **zero** times is latently broken whether
or not it fails today. Verify a fix with **five consecutive full runs** — a one-in-three race passes
a single re-run often enough to look fixed.

**⚠️ The `Dockerfile` is multi-stage and `prod` MUST STAY LAST.** `base` → `dev` (adds
`requirements-dev.txt`) → `prod` (empty, `base` under a name). A build with no `--target` gets
the FINAL stage, and three things build with no target: CI's `docker-build` job, the release
workflow, and a bare `docker build .`. Make `dev` last and all three silently ship pytest to
production. `docker-compose.override.yml` (local only, never on the Droplet) selects
`target: dev`. CI's "Shipped image carries no test dependencies" step is the enforcement —
it asserts `import pytest` FAILS in the built image.

**Gotcha — `python -m pytest`, never bare `pytest`:** going through the module guarantees the
interpreter holding the dependencies is the one that runs them. (In the `dev` stage they are
installed as root into system site-packages, so bare `pytest` would in fact resolve there — but
CI installs `requirements-dev.txt` into the *prod* image as `appuser`, where console scripts land
in `/home/appuser/.local/bin`, which is NOT on `PATH`.) `test.sh` also passes
`-p no:cacheprovider`: `/app` is root-owned and not writable by appuser (#497), so
pytest can never write its cache there, and passing it turns two warnings per run into none.

**⚠️ Test-run economy is OBSOLETE — a full run costs ~35 SECONDS.** **Just run the full
suite.** The old rationing advice — targeted `-k` runs for iteration signal, one full run per
commit as the gate, batching mechanical commits coarser so each full run gates more work,
capturing red output to a file because re-running was expensive — was written when a run cost
2:40 and is now actively counterproductive. Delete it from your habits; a `-k` run saves
~30 seconds and risks missing the thing that broke.

⚠️ **`./test.sh` defaults to a BOUNDED `-n 10`, deliberately NOT `-n auto`** (`test.sh:20`
carries the measurements: `-n auto` pins every core at ~21s, `-n 10` leaves five cores for the
rest of the machine at ~29s, `-n 4` is ~67s). Pass `-n auto` explicitly to buy the difference
back for one run. **CI is deliberately unaffected** — `ci.yml` invokes `pytest -q -n auto`
directly, where pinning every core is the point.

⚠️ **`pytest.ini` sets `--dist loadgroup`, not the default `load`** (#157/PR #158), and it
lives there rather than in `test.sh` because **CI invokes `pytest` directly** (twice), so
`test.sh` is not on every path this must hold for. Scheduling is identical for ungrouped
tests; a test marked `@pytest.mark.xdist_group("scheduler_sweep")` is guaranteed the SAME
worker as everything else in that group. That is the only way to stop two workers running a
**global sweep** simultaneously: `reminders.send_due_reminders()` reads
`SELECT DISTINCT user_id FROM push_subscriptions` with no user filter — correct, it is the
daily job for everybody — so one worker's call also processes every other worker's users, and
its `ON CONFLICT DO NOTHING` claim in `reminder_log` means the neighbour then delivers through
the **wrong process's mocked seam**. ⚠️ **`TEST_PREFIX` cannot help here** — it isolates *rows*,
and this is contention over a global *operation*. FIVE files drive such a sweep
(`test_push_reminders.py`, `test_job_runs.py`, `test_digest.py`, `test_money_agent.py`,
`test_variable_bills.py`) plus the broadcast in `test_release_announce.py`; all carry the group.

🛑 **pytest 9.2.0 with xdist 3.8.0 silently stops grouping (#588).** The sweep tests then land on
every worker and fail at random, with a different set each run, so it looks like a flake. pytest
is held at 9.1.1 until an xdist release after 3.8.0, in `requirements-dev.txt` and
`.github/dependabot.yml`. `test_xdist_grouping.py` runs a real `-n 2` session and fails on this.

🛑 **The group serializes sweeps against EACH OTHER, not against the rest of the suite (#411).**
`materialize_all_users()` posts every due schedule of every user, against the real clock, and
nothing stopped it posting a schedule that an *ungrouped* test in another worker had just made.
`test_month_read`'s bill (due the 16th under a clock frozen at the 15th) failed 2 runs in 10,
**only after the 16th of the real month**, which is why it hid. Here `TEST_PREFIX` *can* help,
because the sweep's result is a list of users: conftest's autouse
`_sweeps_see_only_this_worker` narrows `reminders._users_with_schedules` to this worker's users
(`helpers.only_users_prefixed`), for every test, so a new sweeping test is covered without being
listed. ⚠️ The match rejects a digit after the prefix, because `__pytest__gw1` is a prefix of
`__pytest__gw10…`. ⚠️ **A test that simulates "another worker" must use a prefix that matches no
user** (`test_sweep_scope.NO_SUCH_WORKER`). The first version used `__elsewhere__`, which also
matched the victim the neighbouring test creates, and failed 3 runs in 30 on the test suite's
own rows. behave is unaffected: it runs serially, never beside pytest.

What still holds: the suite's content assertions are the only net for Jinja's
silent-empty-string failure mode, so a global change (a cursor-factory flip, a template-wide
sweep) must be gated on the full suite. And when planning a sweep, grep for the failure SHAPE
(e.g. `\$[0-9]{4}`), not just assertions near the feature — the `|money` sweep broke two
credit-limit assertions the feature-local grep missed.

**`-n0` is the serial escape** — reach for it when you need `pdb`, or when interleaved parallel
output makes a failure hard to read. Any explicit `-n` you pass is respected.

⚠️ **Two superseded claims, recorded so they are not re-derived:** the old
"`test.sh` re-`pip install`s each run (~15s recoverable)" note was simply WRONG — measured, the
install cost ~1.5s and total per-invocation overhead ~2.9s, cut to ~0.8s by #70. And xdist was
predicted to "roughly halve" the run; it actually cut it by ~12×, because the suite is
IO/DB-bound rather than CPU-bound and parallelises far better than a CPU-bound suite would.

⚠️ **The test COUNT is deliberately not recorded here any more.** It was written down and
was wrong five times running (757 against a true 762 on 2026-08-03, 783 against 806 on
2026-08-04, 806 against 843 on 2026-08-10, 906 against 912 on 2026-08-17, 953 against 1084
on 2026-08-19). The drift is structural, not carelessness: the commit that records a count
is itself part of the change that alters it, so the number is stale the moment it is
committed. **Count them instead** — `./test.sh --collect-only -q -n0 | tail -1`.

⚠️ **Two numbers legitimately differ and the gap is not a bug to fix**: the run inside the
shipped image is smaller, because real-file tests skip when `.dockerignore` has stripped
what they read (`**/*.md`, `docs/`, `.claude/`, `test.sh`, `docker-compose*.yml`, `.env.*`).
A handful also skip on the last day of a month (`test_forecast.py`'s date guards). Recount
both rather than quoting either.

⚠️ **That list said `*.md` until #333, and it was wrong in a way no test could see.** Docker's
`*.md` matches **only top-level**, so `docs/` and the entire `.claude/` harness shipped —
while `CLAUDE.md`, the one file anyone would check for, is listed separately and so really
was absent. The belief was written in two places and contradicted by the artifact, which is
why the check that now enforces it (`Excluded paths are absent from the shipped image`, in
the `docker-build` job) interrogates **the built image** rather than the ignore file, and
asserts a positive control first so it cannot pass by looking in the wrong place.

Widening the patterns moved **17 tests** from passing to skipped in the in-image run, and the
count was measured by building both images and diffing the skip report rather than predicted —
the first estimate said 16 and missed one. They are `test_changelog_guard.py`'s 14 (reading
`.claude/hooks/changelog-guard.sh`), two in `test_verify_skill.py` (reading
`.claude/skills/verify/SKILL.md`), and `test_doc_claims.py`'s
`test_every_docs_file_an_agent_is_pointed_at_exists` (reading `docs/`). In-image totals moved
from `1275 passed, 26 skipped` to `1258 passed, 43 skipped`. That is correct rather than a
loss: all three check the dev harness and the docs against each other, which is work for the
host run, not for a production container — and the host total is unchanged at `1297 passed,
4 skipped`.

Cross-cutting patterns: **no real API calls anywhere** — every
`ai.py::_call_*_model` seam (and `mailer.py::_call_resend`) is monkeypatched with canned
`SimpleNamespace` responses; every feature file asserts **user isolation**; route tests assert
anon → 302. What each file covers:

- `test_variable_bills.py` — #191 end to end via the mocked `pusher._call_webpush` seam: the link column (stamped on materialization, NULL for hand-entered rows, surviving a schedule delete), which rows the pass selects (variable only, the 3-day window, per-user scoping), the payload, sending (idempotent per transaction, the `push_enabled()` gate claiming nothing, isolation, `PushGone` deletes vs `PushError` keeps), the daily job, and the form round-trip. ⚠️ **`test_a_bill_posted_by_a_page_load_is_still_alerted` is the load-bearing one** — it materializes the way a page load does, asserts `next_due` has already moved past today, and only then runs the job; it is the test that fails under the rejected schedule-side design. Carries `@pytest.mark.xdist_group("scheduler_sweep")` and builds every endpoint from `TEST_PREFIX`. ⚠️ Known to FAIL without the feature, not merely to pass with it: removing the one-line `schedule_id` stamp turns 11 of its 23 red
- `test_category_colour.py` — #257: `/categories` shows the colour a category is actually drawn in, and the fold cuts at `PALETTE_SIZE` rather than 6. ⚠️ **The load-bearing one is `test_the_swatch_shows_the_DRAWN_slot_not_the_preferred_one`** — every other test in the file also passes against the rejected `creation_index % PALETTE_SIZE` shortcut, which is right until two drawn categories contest a hue and then disagrees with the chart silently. It rebuilds #111's production collision (creation indices 1 and 9 both preferring slot 1, both drawn) and was verified red against the shortcut: *"Cat 8: /categories claims slot 2, chart draws 1"*, 5 of 10 failing. ⚠️ Its seed gives "Cat 8" the SECOND-HIGHEST total deliberately — with plain descending amounts it folds into "Other", the collision never happens, and the test fails on its own setup. Also: the uncharted state claims no hue, the legend appears only when something is uncharted, `test_colour_is_still_not_a_stored_property` guards #111's reversal at the schema, and `test_every_row_swap_carries_the_swatch` catches a render site that forgets `colour_slots` (the partial tolerates it missing so a swap cannot raise, which is exactly what would make it degrade silently)
- `test_session_invalidation.py` — #272 (from #224): a password change signs out every other device. The `get_id()` format, the rotation, and **both** directions of the behaviour — the other device is signed out AND the acting device stays signed in (the second is easy to lose, and losing it logs you out of your own password change). Plus: a rejected change rotates nothing (otherwise the form is a DoS against your own devices), isolation, and login still working afterwards. ⚠️ **`test_the_pre_272_cookie_format_is_rejected` uses a REAL user's id deliberately** — written against a nonexistent id it passes whether or not the bare-id format is rejected, because a missing user returns `None` anyway; it was caught passing vacuously and rewritten. Verified red against the pre-fix app, and the byte-comparison fix verified red against the `str` version separately. ⚠️ No count recorded here on purpose — the follow-up commit that fixed `compare_digest` grew the parametrize lists, which would have made a number written with the first commit wrong within the same branch
- `test_verify_skill.py` — #267: the `verify` skill's teardown cannot silently rot again. It was a hand-maintained copy of `conftest.py::_delete_user`; `sql/36` dropped two tables, `conftest.py` was updated and the copy was not, and under `-v ON_ERROR_STOP=1` the block aborted on the first missing table and **tore down nothing**. ⚠️ **The load-bearing one is `test_the_teardown_only_names_tables_that_exist`** — every table `_delete_user` names must appear in `sql/schema.sql`. Asserted against the schema FILE rather than a live database on purpose: it then fails in the pull request that drops the table, regardless of whether anyone's dev database has had the migration applied. The others hold the shape of the fix (the skill delegates, and carries no runnable `DELETE` list of its own — checked as "fewer than 3 distinct tables", since the prose still mentions the old block to explain why it went away). Verified red both ways: re-adding a dropped table to `_delete_user` fails naming it, and pasting a table list back into the skill fails naming those
- `test_bcrypt_cost.py` — #384: test users are hashed at bcrypt cost 4 (read from the stored hash) and the app still hashes at 12. ⚠️ **The first test is the load-bearing one**: Flask-Bcrypt reads `BCRYPT_LOG_ROUNDS` once in `init_app`, so the obvious fix, setting it in the `app` fixture, is a silent no-op. Verified: that mutant leaves the test red with `$2b$12$`. Its third test guards the override's `tcp_tw_reuse` sysctl (see "Which tests get behave") and skips in the image, where `.dockerignore` drops the override. ⚠️ Mutate it by setting the value to `0`, not by deleting the line: an empty `sysctls:` block fails compose validation, so `./test.sh` never reaches pytest and the "mutant" proves nothing
- `test_criteria_check.py` — #358: `scripts/check_criteria.py` with no network (`run()` is handed the bodies `fetch_from_github()` would return). Carries the `criterion` markers for #358's own three scenarios, and `test_this_repos_own_claims_are_found` proves the collectors read the real tree, since every other test could pass against a scanner that finds nothing here. ⚠️ Each guard was mutated separately; two survived at first, and both were gaps in the test fixtures, not the script. The Gherkin comment in the fixture was indented, so it never looked like a heading either way. And the scenario-tagged case was the LAST scenario, so a leaking tag had nothing to leak onto. Both fixtures now make the failure observable
- `test_behave_harness.py` — #356: the behave wiring, one acceptance criterion per test. ⚠️ **The zero-scenario guards RUN the wrapper** in a subprocess against features written into `tmp_path` (behave's step registry is process-global, so in-process runs would collide), with a positive control first. Verified red, each separately: disabling the zero guard, counting `feature.scenarios` (misses `Rule:` blocks), dropping `exit 1` or the bare-behave ban from `test.sh`, dropping CI's behave step, `set -e` or the shipped-image probe, and borrowing pytest's prefix. Two of those first survived and exposed real defects — the `set -e` check matched its own comment, and `with_rules=True` would have *overcounted* (it adds Rule objects, which have a status)
- `test_lint_local.py` — #264: that `./test.sh` lints before it tests. The **load-bearing ones are the single-pin tests (#426)**: CI reads `requirements-dev.txt` through `version-file:`, the step that checks the version CI ran is executed against three cases, and a sweep fails on any second ruff pin. A bump edits one line and no test. Also: ruff runs BEFORE the `exec` (asserted as two *positions*, since a `ruff check` placed after it would satisfy a substring assertion and never run), a lint failure exits non-zero, `SKIP_LINT=1` exists, the container probe covers ruff and not just pytest, and #206's `flock` is still taken before the lint. ⚠️ Every test SKIPS when its file is absent, naming `.dockerignore` — **`test.sh` is genuinely stripped from the shipped image**, and this change touches `requirements*.txt` and `tests/`, so the in-image run really happens. Verified red: all 7 fail against the pre-fix files
- `test_deploy_pinning.py` — #190: the compose image ref has **no `:-` default of any kind** (the property, not the string) and errors naming `TAG`; `.env.example` carries a `TAG=` line; both workflows rewrite the pin, `chmod 600` **before** the write, and the release pins **before** its first compose command. ⚠️ Every test SKIPS when the file it reads is absent, naming `.dockerignore` — `docker-compose*.yml` and `.env.*` are genuinely excluded from the shipped image (#176). Verified red against the pre-fix compose file
- `test_model_constants.py` — #140: which model each beat runs on, **and the request
  parameters the Sonnet 5 move made load-bearing**. Beyond the two constant scenarios it
  pins `max_tokens >= 4096` and the explicit `effort` at both Sonnet seams, so a later
  "tidy" back to 2048 fails loudly instead of silently reintroducing truncation. It does
  this by stubbing the **client factory** (`anthropic.Anthropic` / `ai._get_ask_client`)
  with a recorder rather than the `_call_*_model` seam itself — one level deeper than the
  usual convention, because the kwargs live *inside* the seam. Also asserts no sampling
  parameter is ever passed (a 400 on Sonnet 5). ⚠️ Its docstring states the ceiling: green
  proves the constants are spelled right and the kwargs are what we intended, and nothing
  about whether real output fits — the live run is the gate
- `test_restore_check.py` — #153: `scripts/restore_check.py`, entirely pure — the tool needs Docker, the suite runs inside an image that has none (the `.dockerignore` trap pointed at a new file), so every judgement is a pure function and everything that shells out is a `_`-seam. Covers dump selection (by the date **in the filename**, never mtime), role extraction, `role_statements()` skipping `COPY` blocks, and `evaluate()`. ⚠️ **Two tests exist to make a REVERSAL loud, the `test_release_announce.py` device:** `test_an_empty_non_core_table_is_not_a_failure` asserts `goal_coach`/`insights` are legitimately 0 (⚠️ `goal_coach` was DROPPED in `sql/36` and the assertion deliberately STAYS: it describes a real dump taken while the table existed, and every retained backup is such a dump. The tool must keep validating them) (the issue's own criterion said every table must be non-empty — false against a real dump), and `test_the_owner_is_not_the_only_role_a_dump_needs` asserts a dump names **both** `admin` and `budget_app`. The fixture `REAL_COUNTS` is the verbatim table from a real restore *because* two of its values are zero. ⚠️ Its docstring states the ceiling: green proves the judgement is right and nothing about whether a real dump restores — only running it against one does that
- `test_release_prep.py` — #154: `scripts/release_prep.py`, all pure except one stubbed seam. The changelog roll (content moved not copied, the fresh empty `[Unreleased]`, link refs derived from the version HEADINGS rather than the stale `[Unreleased]` ref), the strip rewrite (**the prose comes through byte-identical** — the load-bearing one, since the tool rewriting copy would be a defect), the refusals (empty `[Unreleased]`, double-roll), and the env report's **three** states. ⚠️ Three separate traps are stated as tests here, each having actually bitten: `test_the_new_entry_is_spaced_like_the_ones_already_in_the_file` compares the seam against a release ALREADY in the file rather than a literal `\n\n` (#174 — the previous assertion checked contents and never shape); `test_the_tool_is_never_told_which_variables_are_new` asserts the ABSENCE of a `--env-var` flag, the `test_release_announce.py` device; and the two real-file tests **skip when the file is absent** (#176 — see the `.dockerignore` gotcha) and assert the parser copes with the real FORMAT, never with today's contents, because the tool itself replaces those contents
- `test_job_runs.py` — #151: the pure `summarize_job_runs()` state machine (OK/STALE/NEVER/NOT_SCHEDULED boundaries, per-job thresholds, unknown job names filtered out), the writer (**upsert not append**, a swallowed `psycopg2.Error`, the naive-datetime cast), and the route (admin sees the panel, non-admin/anon don't). ⚠️ **`test_every_badge_actually_renders` is the load-bearing one** — every state must render real text, since a Jinja typo in a badge is an empty string rather than an error. Carries `@pytest.mark.xdist_group("scheduler_sweep")` — it drives a global sweep, see the loadgroup gotcha
- `test_integration_status.py` — #139: the pure three-state rule, the placeholder property
  (`github_pat_YOURTOKEN` must not read as configured — stated as the incident so swapping
  the length floor for a format check fails loudly), push needing *both* VAPID keys, the
  scheduler line, and non-admin/anon redirects. ⚠️ **The load-bearing one asserts the value,
  three prefix lengths of it, and the variable names are all absent from the response.**
  ⚠️ Every test sets the environment **explicitly** — the dev container legitimately
  carries a real `ANTHROPIC_API_KEY`, so a test assuming "unset by default" would pass or
  fail depending on whose machine it runs on
- `test_release_announce.py` — #115/#131/#133 via the mocked `pusher._call_webpush` seam: the fixed body, that **only the version varies** between two releases, that the title **does not contain "Budget Buddy"** (#133 — stated as a property, not a string, because every other assertion would read a regression as a mere wording change and the duplicate is only visible on a real device), and — the load-bearing one — that `build_release_notification` **takes exactly one parameter** (`inspect.signature`), so reintroducing release text is a visible regression rather than a quiet reopening of the injection surface; the CLI rejecting `--notes`; the `push_enabled()` gate; **reaching every user's devices** (the not-user-scoped property); `PushGone` deleting vs a transient `PushError` keeping; one bad device not aborting the batch; and the Profile consent copy. ⚠️ Assertions are written against **this worker's own endpoints**, never a global count — see the xdist gotcha above
- `test_feedback.py` — #64 end to end via the mocked `github._call_github` seam: the gate (no token → no UI on /profile and the route creates nothing), happy path + label set (`bug`/`enhancement` **plus `from-app`**), an arbitrary posted kind never becoming a label, validation, the input caps, `GitHubError` → GENERIC_ERROR with **the API text, status code and repo name all absent from the response**, the seam unit tests, anon → 302, and the rate-limit registration (`limiter._marked_for_limiting`, the test_admin_backup.py convention — the limiter is disabled under test). ⚠️ **`test_body_carries_only_what_the_user_typed` is the load-bearing one**: it asserts the username and the seeded account/category/transaction names and amount are all absent. The privacy decision is invisible in the code's shape, so a later change attaching context would look like an improvement and break nothing else
- `test_pending_transactions.py` — #86 end to end: create/badge (content-asserting — `HistoryRow` was positional until #491), the page-scoped pin, several pending rows staying newest-first (the stable-sort property), pinning NOT overriding `?month`, the em-dash balance cell **anchored to the actual `<td>`** (a bare `"—"` also matches the edit selects' "— none —" and passes without the feature), **the walk-guard property** (posted rows' balance cells are character-identical whether a sibling is pending or posted — this fails if anyone moves the pin into SQL), page-1 top balance still equalling the full net, mark-posted (clears only, whole-tbody fragment, returns the row to date order), edit-preserves-the-flag, pending counting in month spending, a pending row still being an Auto-Categorize candidate (i.e. NOT behaving like `is_adjustment`), export + cleanup keeping pure date order, and the isolation/anon set
- `test_seed_dev.py` — `scripts/seed_dev.py` (#69): determinism (same seed+day → identical rows), dates derived from `today` not hardcoded, **the fixture scaling property** (parametrized 2–36 months — a fixed opening debt pays the card off entirely on a long window and a fixed goal target gets overshot), analytics-exclusion coverage, schedule `next_due` always FUTURE, plus a DB round-trip: persistence counts, transfer-pair shape, login + populated dashboard, **loading `/` materializes nothing**, refuse/force/dry-run paths
- `test_push_devices.py` — #437's pure halves (in `services/devices.py` since #489): `device_label()` against REAL User-Agent strings (the Mac Safari one is from the Droplet's Nginx log), token order (Chromium says Safari/, Edge says Chrome/, iPhone says Mac OS X), unrecognisable agents → None, the 64-char bound, and `_seen_phrase()`. The request-driven criteria are in `features/push_devices.feature`. ⚠️ **Two criteria are browser-only** (the opt-out is never undone; a wiped device is prompted and can decline for good) and were verified in a real Chromium (`~/.tools/bb-shots/push437.mjs`). That needs **full Chromium (`channel: 'chromium'`) AND a persistent profile**: the headless shell reports notifications `denied` whatever is granted, and a normal Playwright context is incognito, where Chrome disables the Push API. With both, a real push-service subscription succeeds
- `test_statements.py` / `test_statement_import_routes.py` — #445. The pure parsers and matcher, then the route guards the criteria don't spell out: forged apply lines, another user's category, pending row or account, double apply, the size cap, model failures, and that the CSV model sees 10 rows. The criteria themselves are `features/statement_import.feature`, which builds real OFX/CSV files and submits what the review page actually rendered (`_ReviewForm`). ⚠️ **Every import test stubs BOTH seams** (`_call_csv_mapping_model`, `_call_categorize_model`): the dev container carries a real key, so an unstubbed seam is a real, billed call. ⚠️ A 23-mutant pass found two guards no test could see; both were **duplicates** (the matcher's candidate-list `used` filter, and a suggestion kind filter the template already enforces) and were deleted, not tested. #446's pass found two more (an id-ordered fixture that let a reverse-id sort pass `find_counterpart`'s closest-first rule, now fixed with the closest row at the MIDDLE id; and an apply-side `used` set made redundant by re-reading the account), plus one real gap: the review could promise one entry to two payment lines. #447 adds `features/statement_screenshots.feature` and a third stubbed seam (`_call_screenshot_model`); its 12-mutant pass was caught in full. ⚠️ Writing #447's Feb 29 test found a real bug (a yearless "Feb 29" seen on Jan 1 2029 was dropped), and the "a few days from now" scenario steps past Feb 29 on purpose, because a relative date can still assume a calendar. #454 adds `features/statement_categories.feature` (categories from the user's own history) and `merchant_key`/`history_categories` unit tests. ⚠️ Its 13-mutant pass found that **dropping `user_id` from the history query changed no outcome**: another user's row is discarded later anyway, because its category is not in this user's list. `test_another_users_history_teaches_nothing` now spies on the rows the query returns. Two other mutants (removing the history call, removing the kind check) first looked caught only because ruff flagged the unused name they left behind; re-run with `SKIP_LINT=1`, both are caught by scenarios. #456 adds `features/statement_updates.feature` (update my entry) and route tests for each entry the review never offers. Its 14-mutant pass caught 13. The survivor is dropping `user_id` from `_update_entry`'s lookup, which is also scoped to the import account, already proven the user's own. It stays, per the scoping non-negotiable, like the same pair in `_record_transfer`. **2026-10-07 (#455, #457–#461, #474)** adds `statement_names`, `statement_unlisted`, `statement_review_summary`, `statement_balance`, `statement_pdf`, `statement_account` and `statement_typed_balance` features. ⚠️ PDFs in tests are REAL (`tests/helpers.make_pdf`, pypdf, including password- and owner-locked variants) because the app checks pages and locks itself; their content is what the stubbed seam returns. ⚠️ `_ScreenshotRead`'s new fields default, so older stubs keep working. Across about 100 mutants that day, every survivor was a real untested rule (given a test), a duplicate guard (deleted: the apply-side adjustment filter, the explicit PDF lock check, a backwards-period check), or a `user_id` scope another filter also enforces (kept)
- `test_push_device_columns.py` — #438/`sql/39`: the new columns' defaults and bound, and the REAL migration file run against a temp copy of the pre-39 table inside a rolled-back transaction, which is what fails if the file is "simplified" into one `ADD COLUMN … DEFAULT now()` that stamps every existing row
- `test_push_reminders.py` — #33 end to end via the mocked `pusher._call_webpush` seam: the `push_enabled()` gate, subscribe/unsubscribe routes (upsert on endpoint, payload validation, 503 when unconfigured, cross-user IDOR), the reminder window (honours #32's `end_date`), per-occurrence dedup, dead-subscription (404/410) cleanup vs a KEPT transient failure, per-user isolation, and the two materialization properties — a user who never logs in gets rows, and **materialization still runs with push unconfigured** (the gating trap). Plus the threaded daily-job-vs-page-load `FOR UPDATE` twin
- `test_apr.py` — APR: pure `_parse_apr`/`monthly_interest`, /accounts interest line (independent of the limit bar), ask enrichment, either/or facts, payoff "interest adds" render, edit error-path echo
- `test_goal_projection.py` — pure projection incl. the APR block (apr=None backward-compat, interest pushes pace date, pace ≤ interest → no date + Behind, amortized required/mo, 600-month cap terminates)
- `test_pwa.py` — /sw.js 200 + JS mimetype + anon-accessible, manifest scope "/", five icons, PWA head tags on BOTH shells, remember cookie
- `test_money_filter.py` — `|money` units + a rendered comma on /
- `test_history_balance.py` — running balance: pages connect (page 1 top = true full net), month-filtered continuity, tbody swap carries the seed
- `test_bulk_edit.py` — bulk category/delete: IDOR pair, transfer legs untouchable, garbage ids skipped, filter_qs preserved, page markup (transfer row has no checkbox)
- `test_param_hardening.py` — pure parsers + every pre-fix 500 as a route test, invalid-date errors, bcrypt 72-byte cap, GENERIC_ERROR (never exception text), base/login cache-bust lockstep
- `test_money_agent.py` — the agent loop via the mocked seam (grounding guard, nudge recovery, turn cap), `_normalize_findings`, `recent_transactions` dispatch, `run_money_agent` week-key upsert + isolation, `/agent/run` route, digest integration (cached run reused; agent failure → email still sends)
- `test_credit_limits.py` — pure `credit_utilization`/`_parse_credit_limit` (tier boundaries, over-limit, Decimal), edit error-path echo regression, /accounts bar rendering, ask enrichment, facts + isolation
- `test_budget_history.py` — `record_budget_change` at set/clear/review-apply, no-ops skipped, NULL = cleared, isolation
- `test_dashboard_merge.py` — /analytics redirect, Ask box on /, day-of-week chart, YoY gating, **the tojson regression** (a `</script>` category name arrives escaped); plus #83's colour slots (a new category does not repaint, a month filter does not repaint, per-user) and a **stylesheet** assertion that `--series-1..8` are eight distinct hexes in BOTH mode blocks (the palette is CSS, so no request renders it). Also #108's fold: pure `fold_chart_tail` (short list untouched, tail arithmetic, ranks by total not input order, **only the synthetic row flagged** — a real category named "Other" keeps its hue), route-level (never >7 segments, **total conserved against `SUM(amount)`**, no premature fold, income view folds too, a survivor keeps its colour across months), and `--series-other` being present, unused by any category, and actually neutral in both modes. ⚠️ The slot test seeds **distinct descending amounts** — tied totals leave "which six survive" to SQL tie-breaking, which flakes. Plus #111's distinct-colour set: pure `assign_series_slots` (preferred slot when free, collision broken, never repeats across the drawn set, folded row untouched) and the **production regression** — nine categories where the 1st and 9th created are BOTH in the top six, which is the shape that shipped broken in `0.3.0`
- `test_budget_report.py` — pure grid derivation (grades, streaks, ±10% trend, ordering) + DB loader window (seed dates derived from `_report_months()`, never `timedelta` — no month-boundary flake) + route smoke. Since #36, `budgets_in_effect()`'s edges too (a change at midnight on the 1st, a clear, a change after the window) and the loader's `user_id` scope, tested with another user's log row naming THIS user's category, since one on their own category could never reach the report. The criteria are `features/budget_report.feature`, whose cells are read by their `data-month`/`data-verdict`/`data-budget` attributes. A 7-mutant pass was caught in full
- `test_occurrences.py` — pure walkers in `services/recurrence.py` (`advance_past` stale catch-up, `upcoming_occurrences` start-exclusive/end-INCLUSIVE, weekly multi-occurrence)
- `test_checkin.py` — check-in: one adjustment closes the gap, match = stamp only, **the trust property** (balance moves, month facts unchanged), cross-user 404s
- `test_amounts.py` — `parse_positive_amount`/`parse_signed_amount` + a `"nan"` POST against EVERY amount form asserting nothing written
- `test_digest.py` — digest facts (incl. double-occurrence week), recipient selection, idempotency, per-user try/except, opt-in route; two seams mocked
- `test_budget_review.py` — proposal normalization (snap bounds, unknown dropped), facts, scan/apply write-side guards, banner gating
- `test_autocategorize.py` — suggestion normalization, expense-only candidates, scan filter, apply write-side guards, banner count
- `test_transfer_schedules.py` — paired materialization + catch-up + gates + CRUD validation/IDOR + the FOR UPDATE concurrency twin
- `test_ask.py` — tool dispatch arg validation (`services/ask_tools.py` since #489, imported as `ask_tools`; the route module stays `ask`), per-user scoping, the multi-turn loop (turn cap, tools_used), /ask route
- `test_csp.py` — #403's structural half: no template carries script in an attribute (`on…=`, `hx-on`, an `hx-trigger` `[filter]`, `javascript:`), each pattern proven against a real pre-#403 sample, and every inline `<script>` asks for `csp_nonce()`. The header itself, on every GET page derived from `url_map`, is `content_security_policy.feature`. ⚠️ Neither can tell that a moved behaviour still WORKS: a test client runs no JavaScript, so a change here needs a real-browser pass
- `test_hardening.py` — `_csv_safe` + CSV end-to-end, security headers, cookie flags, constant-bcrypt path; plus #87's `Kind` column — pure `_export_kind()`, the header contract, per-row labelling, that transfer legs/adjustments are still PRESENT (a regression test against "fixing" it by filtering), and **the reconciliation arithmetic** (all rows minus blank-Kind rows == the transfer legs + adjustment exactly)
- `test_month_read.py` (replaced `test_insight.py` in #232) — `compute_month_facts()`, `build_read_facts()` (**the load-bearing one: the read must see BOTH builders**), the `/insights/read` route, **cache-hit (a page load never calls the model)**, the deferred first read (`hx-trigger="load"`, seam not called during GET), graceful failure, isolation, and the absence of the three retired cards + the quick-add
- `test_forecast.py` — now **arithmetic only** (#234 left it no routes and no model seam): pure `project_expenses()` and `compute_forecast()` incl. the end-date gate. Its narration half moved to `test_month_read.py`
- `test_schedules.py` — semimonthly init math, CRUD/IDOR, #32's end-date form handling. What the due-runner *does* (materialize, catch-up, gates, scoping, both FOR UPDATE races) moved to `tests/features/schedule_*.feature` in #395
- `test_recurring.py` — `services/recurrence.py`'s `compute_next_due()`, all 6 frequencies (pure)
- `test_doc_claims.py` also gained a seam-name check in #309: every `_call_*` identifier mentioned anywhere under `app/` or `tests/` must resolve to a real seam, or be listed in `DELIBERATELY_ABSENT_SEAMS` (empty since #396 deleted the Goal Coach tombstone, the only test that named a removed seam). ⚠️ **The first cut failed on its own docstring**, which spelled out an example dangling name — the same self-match that once failed a correct `Dockerfile`. Describe a wrong name, never write one. Verified red by planting a comment naming a seam that does not exist
- `test_history_row_shape.py` — #309, loosened by #491: `history_row()` now builds `HistoryRow` by column NAME, so order is free but the names must still agree — and there are **TWO** feeding queries, the paged one and the page-1 pending pin, so a column added to one alone fails only on pinned rows. Compared as sets. ⚠️ The load-bearing test is `test_both_history_queries_are_found`: without it the others pass vacuously against an empty match list. The pattern is anchored on `t.id, t.amount` because three other queries in that module also read `FROM transactions t` and a looser one matched four. Verified red by a column added to one query; reordering is no longer a failure, by design
- `test_named_rows.py` — #491: every DB row in `app/` is read by name. An AST scan flags `row[1]`-and-up on a row-named variable, a tuple unpack straight off `fetchone()`/`fetchall()`, and a `*row` splat into a call; each shape is proven to fire on a doctored snippet first, since a scan matching nothing passes any tree. A heuristic: a row bound to an unusual name and then indexed gets past it. ⚠️ **#513 widened it**: the unpack shape only matched directly on the call, so `due = cursor.fetchall(); for (sid, …) in due` got past it in BOTH due-runners and in two budgets queries. It now also flags a tuple-target loop, comprehension or assignment over a name the SAME function bound from a fetch — per-function scoping is what keeps `build_budget_report(spend_rows)` and `category_spending()`'s by-name tuples unflagged (both are in the negative snippets)
- `test_module_boundaries.py` — #489: a blueprint imports no other blueprint, and a service (`app/services/`) imports no blueprint, by an AST scan that resolves relative and function-level imports. ⚠️ **Its two allowlists (`ALLOWED_EDGES`, `ALLOWED_LAZY`) are checked in BOTH directions**: a new edge fails, and so does a listed edge that has gone, so the PR that removes an import must delete its line and the list can only shrink. Each detector fires on a doctored snippet first. Mutated separately on 2026-10-24: a new edge, a new `# lazy` and a removed edge each turned exactly one test red. The issue's `criterion` markers are added only when both lists are empty
- `test_month_labels.py` — #309: `recent_months()` (pure). ⚠️ The load-bearing one is `test_every_label_parses_back_as_a_date`, which asserts the PROPERTY — every label is a real month, strictly one step apart — rather than a list of expected strings. The bug it caught (`'2025-00'`, `'2025--10'` past thirteen months) passed both a length check and an ordering check, and no caller asks for a window that long, so it was invisible from every call site. Verified red against the pre-fix arithmetic; the ≤13-month cases stay green, which is what shows the fix moved nothing real
- `test_routes.py` — pages 200 logged-in / 302 anon; login/logout (POST 302, GET 405)
- `test_isolation.py` — A can't touch B's data (all tables); missing/other-user → 404; write-side IDOR
- `test_crud.py` — create/edit/delete happy paths (incl. kind CRUD, flip-clears-budget, credit-limit persist)
- `test_htmx.py` — fragment shape (no `<html>`), isolation 404s, admin 403 gaps
- `test_budget_vs_actual.py` / `test_budget_suggestions.py` — the two budget helpers
- `test_goals.py` — goals routes (payoff snapshot, balance-≥-0 rejection, payoff-edit lock). Transfers moved to `tests/features/transfers.feature` in #389; `test_transfers.py` is gone

Fixtures (`conftest.py`) use the suite's own `budget_test` database (#400) with `__pytest__`-prefixed users. The plain
helpers they call — `_create_user`, `_delete_user`, every `create_*`/`fetch_*` — live in
`tests/helpers.py` since #356, so behave can share them; `conftest.py` keeps only the per-worker
prefix and the seven fixtures. ⚠️ Nothing in `helpers.py` may import pytest or read
`TEST_PREFIX` — a helper takes the username. Users are torn down in
FK-safe order (child rows first — transactions→categories/account are `ON DELETE RESTRICT`).
CSRF + rate limiter disabled under test.

