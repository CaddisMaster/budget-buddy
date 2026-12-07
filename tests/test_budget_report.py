"""v10.9 tests — Budget report (the last-6-complete-months hit/miss grid on /budgets).

Since #36 each month is graded against the budget in effect at its end, read
from budget_history. The criteria live in features/budget_report.feature; this
file holds the pure resolver's edges and the grid rules around them. `_build`
keeps the older grid tests readable: one budget in effect for every month.

The pure derivation (build_budget_report) is tested with explicit month lists —
no clock dependence. DB-backed load_budget_report tests derive their seed dates
from _report_months() (the 15th of a labelled month), NOT timedelta arithmetic,
so they can't flake near a month boundary. The conftest `users` fixture seeds
only a today-dated transaction, which is OUTSIDE the report window — so a bare
client doubles as the hidden-section case.
"""
from datetime import date, datetime

from app.blueprints.budgets import (
    _report_months,
    budgets_in_effect,
    build_budget_report,
    load_budget_report,
)
from app.helpers import recent_months
from tests.helpers import (
    _connection,
    create_budget,
    create_category,
    create_transaction,
    create_transfer,
)

MONTHS = ['2026-01', '2026-02', '2026-03', '2026-04', '2026-05', '2026-06']


def _row(report, name):
    return next((r for r in report["rows"] if r["name"] == name), None)


def _build(months, spend_rows, budgets):
    """The grid with each budget in `budgets` in effect for every month."""
    flat = {cid: dict.fromkeys(months, float(amt)) for cid, amt in budgets.items()}
    return build_budget_report(months, spend_rows, budgets, flat)


def _spend(cid, name, month_amounts):
    """Sparse spend rows for one category: {month: amount}."""
    return [(cid, name, m, amt) for m, amt in month_amounts.items()]


# --- _report_months (pure window helper) ------------------------------------

def test_report_months_excludes_current_oldest_first():
    assert _report_months(today=date(2026, 7, 5)) == MONTHS


def test_report_months_across_year_boundary():
    assert _report_months(today=date(2026, 2, 10)) == [
        '2025-08', '2025-09', '2025-10', '2025-11', '2025-12', '2026-01']


# --- build_budget_report (pure) ----------------------------------------------

def test_cells_align_to_months_and_zero_fill():
    report = _build(
        MONTHS, _spend(1, 'Groceries', {'2026-02': 120.0, '2026-05': 80.0}), {})
    row = _row(report, 'Groceries')
    assert [c["month"] for c in row["cells"]] == MONTHS
    assert [c["spent"] for c in row["cells"]] == [0.0, 120.0, 0.0, 0.0, 80.0, 0.0]
    assert row["total"] == 200.0


def test_boundary_equal_and_zero_spend_grade_hit():
    report = _build(
        MONTHS, _spend(1, 'Gas', {'2026-01': 100.0, '2026-03': 100.01}),
        {1: 100})
    verdicts = [c["verdict"] for c in _row(report, 'Gas')["cells"]]
    # Exactly-on-budget is a hit, zero-spend months are hits, over is a miss.
    assert verdicts == ['hit', 'hit', 'miss', 'hit', 'hit', 'hit']


def test_ungraded_row_no_verdicts_no_streak_trend_present():
    report = _build(
        MONTHS, _spend(1, 'Hobbies', {'2026-04': 50.0}), {})
    row = _row(report, 'Hobbies')
    assert row["budget"] is None
    assert all(c["verdict"] is None for c in row["cells"])
    assert row["streak"] is None
    assert row["trend"]["direction"] in ('rising', 'easing', 'steady')


def test_streak_counts_consecutive_recent_months():
    # miss, then five hits -> "5 mo under" (the old miss doesn't reach back).
    report = _build(
        MONTHS,
        _spend(1, 'Dining', {'2026-01': 200.0, '2026-02': 50.0, '2026-03': 50.0,
                             '2026-04': 50.0, '2026-05': 50.0, '2026-06': 50.0}),
        {1: 100})
    assert _row(report, 'Dining')["streak"] == {"kind": "under", "length": 5}


def test_streak_over_and_full_window():
    report = _build(
        MONTHS,
        _spend(1, 'Dining', {'2026-05': 150.0, '2026-06': 160.0}) +
        _spend(2, 'Rent', dict.fromkeys(MONTHS, 999.0)),
        {1: 100, 2: 500})
    # Dining: four zero-hit months then two misses -> 2 mo over.
    assert _row(report, 'Dining')["streak"] == {"kind": "over", "length": 2}
    # Rent: over in all six -> the full window.
    assert _row(report, 'Rent')["streak"] == {"kind": "over", "length": 6}


def test_trend_thresholds():
    def direction(recent_each):
        report = _build(
            MONTHS,
            _spend(1, 'X', {'2026-01': 100.0, '2026-02': 100.0, '2026-03': 100.0,
                            '2026-04': recent_each, '2026-05': recent_each,
                            '2026-06': recent_each}),
            {})
        return _row(report, 'X')["trend"]["direction"]

    assert direction(110.0) == 'steady'   # exactly +10% is steady
    assert direction(111.0) == 'rising'
    assert direction(90.0) == 'steady'    # exactly -10% is steady
    assert direction(89.0) == 'easing'


def test_trend_zero_halves():
    # All spend in the recent half: prior avg 0 -> rising.
    report = _build(MONTHS, _spend(1, 'New', {'2026-06': 60.0}), {})
    assert _row(report, 'New')["trend"]["direction"] == 'rising'
    # All spend in the prior half: recent avg 0 -> easing.
    report = _build(MONTHS, _spend(1, 'Old', {'2026-01': 60.0}), {})
    assert _row(report, 'Old')["trend"]["direction"] == 'easing'
    # Degenerate zero-total row: both halves 0 -> steady, and grades all hits.
    report = _build(MONTHS, _spend(1, 'Zero', {'2026-03': 0.0}), {1: 50})
    assert _row(report, 'Zero')["trend"]["direction"] == 'steady'
    assert _row(report, 'Zero')["streak"] == {"kind": "under", "length": 6}


def test_ordering_graded_first_then_total_desc_name_tiebreak():
    report = _build(
        MONTHS,
        _spend(1, 'small-graded', {'2026-06': 10.0}) +
        _spend(2, 'big-ungraded', {'2026-06': 900.0}) +
        _spend(3, 'big-graded', {'2026-06': 500.0}) +
        _spend(4, 'bbb-tie', {'2026-06': 900.0}) +
        _spend(5, 'aaa-tie', {'2026-06': 900.0}),
        {1: 100, 3: 100})
    names = [r["name"] for r in report["rows"]]
    assert names == ['big-graded', 'small-graded',   # graded block, total desc
                     'aaa-tie', 'bbb-tie', 'big-ungraded']  # then ungraded


def test_dormant_budget_dropped_and_empty_input():
    report = _build(MONTHS, [], {42: 300})
    assert report["rows"] == []
    report = _build(
        MONTHS, _spend(1, 'Active', {'2026-06': 5.0}), {1: 100, 42: 300})
    assert [r["name"] for r in report["rows"]] == ['Active']


def test_month_labels_short_names_across_year_boundary():
    report = _build(
        ['2025-08', '2025-09', '2025-10', '2025-11', '2025-12', '2026-01'], [], {})
    assert report["month_labels"] == ['Aug', 'Sep', 'Oct', 'Nov', 'Dec', 'Jan']


# --- budgets_in_effect (pure, #36) -------------------------------------------

def _at(day):
    return datetime.strptime(day, '%Y-%m-%d %H:%M')


def test_a_month_takes_the_budget_in_effect_at_its_end():
    history = [(1, 100, _at('2026-02-15 09:00')), (1, 300, _at('2026-04-20 09:00'))]
    assert budgets_in_effect(MONTHS, history)[1] == {
        '2026-01': None,   # before any budget: not graded
        '2026-02': 100.0,  # set mid-month: grades the whole month
        '2026-03': 100.0,
        '2026-04': 300.0,
        '2026-05': 300.0,
        '2026-06': 300.0,
    }


def test_the_last_change_inside_a_month_wins():
    history = [(1, 100, _at('2026-03-02 09:00')), (1, 250, _at('2026-03-30 23:59'))]
    assert budgets_in_effect(MONTHS, history)[1]['2026-03'] == 250.0


def test_a_change_at_midnight_on_the_first_belongs_to_the_new_month():
    history = [(1, 100, _at('2026-01-10 09:00')), (1, 400, _at('2026-04-01 00:00'))]
    in_effect = budgets_in_effect(MONTHS, history)[1]
    assert in_effect['2026-03'] == 100.0
    assert in_effect['2026-04'] == 400.0


def test_a_cleared_budget_grades_nothing_until_it_is_set_again():
    history = [(1, 100, _at('2026-01-05 09:00')), (1, None, _at('2026-02-10 09:00')),
               (1, 80, _at('2026-05-10 09:00'))]
    assert list(budgets_in_effect(MONTHS, history)[1].values()) == [
        100.0, None, None, None, 80.0, 80.0]


def test_a_change_before_the_window_carries_into_it():
    history = [(1, 75, _at('2025-06-01 09:00'))]
    assert set(budgets_in_effect(MONTHS, history)[1].values()) == {75.0}


def test_a_change_after_the_window_regrades_nothing():
    # Today's budget changed this month: the window's months keep the old one.
    history = [(1, 100, _at('2026-01-05 09:00')), (1, 900, _at('2026-07-03 09:00'))]
    assert set(budgets_in_effect(MONTHS, history)[1].values()) == {100.0}


def test_categories_resolve_independently():
    history = [(1, 100, _at('2026-01-05 09:00')), (2, 50, _at('2026-05-05 09:00'))]
    in_effect = budgets_in_effect(MONTHS, history)
    assert in_effect[1]['2026-02'] == 100.0
    assert in_effect[2]['2026-02'] is None


# --- grading against the budget in effect (pure, #36) ------------------------

def test_each_month_is_graded_against_its_own_budget():
    report = build_budget_report(
        MONTHS, _spend(1, 'Food', dict.fromkeys(MONTHS, 200.0)), {1: 300},
        {1: {'2026-01': None, '2026-02': 100, '2026-03': 100,
             '2026-04': 300, '2026-05': 300, '2026-06': 300}})
    cells = _row(report, 'Food')["cells"]
    assert [c["verdict"] for c in cells] == [None, 'miss', 'miss', 'hit', 'hit', 'hit']
    assert [c["budget"] for c in cells] == [None, 100, 100, 300, 300, 300]
    assert [c["past_budget"] for c in cells] == [False, True, True, False, False, False]


def test_a_streak_runs_across_a_budget_change():
    report = build_budget_report(
        MONTHS, _spend(1, 'Food', dict.fromkeys(MONTHS, 90.0)), {1: 300},
        {1: {'2026-01': 50, '2026-02': 100, '2026-03': 100,
             '2026-04': 300, '2026-05': 300, '2026-06': 300}})
    assert _row(report, 'Food')["streak"] == {"kind": "under", "length": 5}


def test_a_month_with_no_budget_ends_a_streak():
    report = build_budget_report(
        MONTHS, _spend(1, 'Food', dict.fromkeys(MONTHS, 90.0)), {1: 100},
        {1: {'2026-01': 100, '2026-02': 100, '2026-03': None,
             '2026-04': 100, '2026-05': 100, '2026-06': 100}})
    assert _row(report, 'Food')["streak"] == {"kind": "under", "length": 3}


def test_no_streak_when_the_latest_month_had_no_budget():
    # Graded earlier, then cleared: the row is still graded, with no streak.
    report = build_budget_report(
        MONTHS, _spend(1, 'Food', dict.fromkeys(MONTHS, 90.0)), {},
        {1: {'2026-01': 100, '2026-02': 100, '2026-03': 100,
             '2026-04': None, '2026-05': None, '2026-06': None}})
    row = _row(report, 'Food')
    assert row["streak"] is None
    assert row["budget"] is None and row["graded"] is True
    # A cleared budget means every graded month was judged against a past one.
    assert [c["past_budget"] for c in row["cells"]][:3] == [True, True, True]


def test_a_row_graded_only_in_the_past_sorts_with_the_graded_rows():
    report = build_budget_report(
        MONTHS,
        _spend(1, 'was-budgeted', {'2026-01': 10.0}) + _spend(2, 'never', {'2026-01': 999.0}),
        {}, {1: dict.fromkeys(MONTHS, 50.0)})
    assert [r["name"] for r in report["rows"]] == ['was-budgeted', 'never']


def test_a_budget_set_this_month_grades_no_past_month():
    # A saved budget with no history row in the window grades nothing.
    report = build_budget_report(
        MONTHS, _spend(1, 'Food', {'2026-06': 90.0}), {1: 100}, {})
    row = _row(report, 'Food')
    assert row["budget"] == 100.0
    assert all(c["verdict"] is None for c in row["cells"])
    assert row["graded"] is False and row["streak"] is None


# --- load_budget_report (DB-backed) ------------------------------------------

def test_window_excludes_current_month_and_seventh_month_back(users):
    a = users["a"]
    months = _report_months()
    seventh_back = recent_months(8)[7]  # one month older than the window
    create_transaction(a["id"], a["account_id"], 111.0, date.today().isoformat(),
                       category_id=a["category_id"])
    create_transaction(a["id"], a["account_id"], 222.0, f"{months[-1]}-15",
                       category_id=a["category_id"])
    create_transaction(a["id"], a["account_id"], 333.0, f"{seventh_back}-15",
                       category_id=a["category_id"])
    report = load_budget_report(a["id"])
    row = _row(report, 'cat-A')
    assert row["total"] == 222.0
    assert row["cells"][-1]["spent"] == 222.0


def test_excludes_income_adjustments_and_transfers(users):
    a = users["a"]
    month = _report_months()[-1]
    create_transaction(a["id"], a["account_id"], 50.0, f"{month}-10",
                       category_id=a["category_id"])
    create_transaction(a["id"], a["account_id"], 500.0, f"{month}-11",
                       transaction_type="income", category_id=a["category_id"])
    create_transaction(a["id"], a["account_id"], 70.0, f"{month}-12",
                       category_id=a["category_id"], is_adjustment=True)
    create_transfer(a["id"], a["account_id"], a["account_id"], 90.0, f"{month}-13")
    report = load_budget_report(a["id"])
    assert _row(report, 'cat-A')["total"] == 50.0


def test_user_isolation(users):
    a, b = users["a"], users["b"]
    month = _report_months()[-1]
    create_transaction(b["id"], b["account_id"], 640.0, f"{month}-15",
                       category_id=b["category_id"])
    report = load_budget_report(a["id"])
    assert _row(report, 'cat-B') is None
    assert all(r["total"] != 640.0 for r in report["rows"])


def _log_budget(user_id, category_id, amount, changed_at):
    """A budget_history row, backdated: what record_budget_change() would have
    written then. The budgets row is the test's own business."""
    conn = _connection()
    cur = conn.cursor()
    cur.execute("INSERT INTO budget_history (category_id, amount, changed_at, user_id) "
                "VALUES (%s, %s, %s, %s)", (category_id, amount, changed_at, user_id))
    conn.commit()
    cur.close()
    conn.close()


def _before_window():
    return datetime.strptime(f"{recent_months(8)[7]}-15", '%Y-%m-%d')


def test_graded_vs_ungraded_rows_from_db(users):
    a = users["a"]
    month = _report_months()[-1]
    other_cid = create_category(a["id"], "unbudgeted-cat")
    create_transaction(a["id"], a["account_id"], 80.0, f"{month}-15",
                       category_id=a["category_id"])
    create_transaction(a["id"], a["account_id"], 30.0, f"{month}-16",
                       category_id=other_cid)
    create_budget(a["id"], a["category_id"], 100)
    _log_budget(a["id"], a["category_id"], 100, _before_window())
    report = load_budget_report(a["id"])
    graded, ungraded = _row(report, 'cat-A'), _row(report, 'unbudgeted-cat')
    assert graded["budget"] == 100.0
    assert graded["cells"][-1]["verdict"] == 'hit'
    assert graded["streak"] == {"kind": "under", "length": 6}
    assert ungraded["budget"] is None and ungraded["streak"] is None


def test_the_loader_grades_against_the_log_not_todays_budget(users):
    """Today's budget was raised THIS month: last month keeps the old one. And
    another user's log row can't reach this report, even one naming this
    category, which only the query's user_id scope prevents."""
    a, b = users["a"], users["b"]
    month = _report_months()[-1]
    create_transaction(a["id"], a["account_id"], 150.0, f"{month}-15",
                       category_id=a["category_id"])
    create_budget(a["id"], a["category_id"], 500)
    _log_budget(a["id"], a["category_id"], 100, _before_window())
    _log_budget(a["id"], a["category_id"], 500, datetime.now())
    _log_budget(b["id"], a["category_id"], 1, datetime.strptime(f"{month}-01", '%Y-%m-%d'))
    cell = _row(load_budget_report(a["id"]), 'cat-A')["cells"][-1]
    assert cell["verdict"] == 'miss'
    assert cell["budget"] == 100.0 and cell["past_budget"] is True


# --- /budgets route ----------------------------------------------------------

def test_budgets_page_renders_report_section(client_a, users):
    a = users["a"]
    month = _report_months()[-1]
    create_transaction(a["id"], a["account_id"], 80.0, f"{month}-15",
                       category_id=a["category_id"])
    create_budget(a["id"], a["category_id"], 100)
    _log_budget(a["id"], a["category_id"], 100, _before_window())
    body = client_a.get("/budgets").get_data(as_text=True)
    assert "Budget report" in body
    assert "mo under" in body
    assert "budget in effect that month" in body  # the honesty label, #36


def test_report_hidden_without_window_spend(client_a):
    # The fixture's only transaction is dated today — outside the window.
    body = client_a.get("/budgets").get_data(as_text=True)
    assert "Budget report" not in body


def test_budgets_anon_redirects(anon_client):
    assert anon_client.get("/budgets").status_code == 302
