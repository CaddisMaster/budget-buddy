"""Steps for budget_report.feature (#36): past months graded against the budget
in effect at their end.

A budget change can't be backdated through the app (`changed_at` defaults to
now()), so the Given steps write what `record_budget_change()` and the upsert
would have written, stamped on the 15th of the named report month: a
budget_history row, and the budgets row it leaves behind.

The Then steps read the rendered grid, one <td data-month> per cell. Each one
first asserts the cell is there and shows the month's spend, so "not graded"
can't pass on a page that never drew the row.

⚠️ Types and `_user` come from `tests/features/support.py`, imported before any
step below is defined. See that module for why the import order matters.
"""
import re
from datetime import datetime
from html.parser import HTMLParser

from behave import given, register_type, then, when

from app.blueprints.budgets import _report_months
from tests.features.support import _pattern, _user
from tests.helpers import _connection, _login, create_category, create_transaction


@_pattern(r"\d+ months? ago")
def _months_ago(text):
    """'N months ago' -> that month of the report window, as 'YYYY-MM'."""
    count = int(text.split()[0])
    return _report_months()[-count]


@_pattern(r"\d+(?:\.\d{2})?")
def _dollars(text):
    return float(text)


@_pattern(r'"[^"]+"')
def _quoted(text):
    return text.strip('"')


@_pattern(r"under|over")
def _side(text):
    return text


register_type(Ago=_months_ago, Dollars=_dollars, Quoted=_quoted, Side=_side)


def _category(context, who, name):
    """The scenario's category by name, created on first mention."""
    if not hasattr(context, "report_categories"):
        context.report_categories = {}
    cats = context.report_categories
    key = (who, name)
    if key not in cats:
        cats[key] = create_category(_user(context, who)["id"], name)
    return cats[key]


def _record(context, who, name, month, amount):
    """One budget change on the 15th of `month`: the history row, then the
    budgets row it leaves (upserted, or deleted when cleared)."""
    user_id = _user(context, who)["id"]
    category_id = _category(context, who, name)
    changed_at = datetime.strptime(f"{month}-15", "%Y-%m-%d")
    conn = _connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO budget_history (category_id, amount, changed_at, user_id) "
        "VALUES (%s, %s, %s, %s)",
        (category_id, amount, changed_at, user_id))
    cur.execute("DELETE FROM budgets WHERE category_id = %s AND user_id = %s",
                (category_id, user_id))
    if amount is not None:
        cur.execute("INSERT INTO budgets (category_id, amount, user_id) VALUES (%s, %s, %s)",
                    (category_id, amount, user_id))
    conn.commit()
    cur.close()
    conn.close()


@given('user {who:Who} set a ${amount:Dollars} budget for {name:Quoted} {month:Ago}')
def given_set_budget(context, who, amount, name, month):
    _record(context, who, name, month, amount)


@given('user {who:Who} changed the {name:Quoted} budget to ${amount:Dollars} {month:Ago}')
def given_changed_budget(context, who, name, amount, month):
    _record(context, who, name, month, amount)


@given('user {who:Who} cleared the {name:Quoted} budget {month:Ago}')
def given_cleared_budget(context, who, name, month):
    _record(context, who, name, month, None)


@given('user {who:Who} spent ${amount:Dollars} on {name:Quoted} {month:Ago}')
def given_spent(context, who, amount, name, month):
    user = _user(context, who)
    create_transaction(user["id"], user["account_id"], amount, f"{month}-15",
                       category_id=_category(context, who, name))
    if not hasattr(context, "report_spend"):
        context.report_spend = {}
    context.report_spend[(name, month)] = amount


@when("user {who:Who} opens the budgets page")
def when_opens_budgets(context, who):
    client = context.app.test_client()
    _login(client, _user(context, who)["username"])
    response = client.get("/budgets")
    assert response.status_code == 200
    context.report = _ReportGrid.read(response.get_data(as_text=True))


class _ReportGrid(HTMLParser):
    """{category name: {month: {"attrs": {...}, "text": str, "marked": bool}}}
    from the report's <table class="budget-report">. A row's first <td> is its
    category name; each month is a <td data-month>."""

    def __init__(self):
        super().__init__()
        self.rows = {}
        self._in_table = False
        self._row = None      # {month: cell} while inside a body <tr>
        self._td = -1         # index of the open <td> in that row, -1 outside one
        self._name = ""
        self._cell = None

    @classmethod
    def read(cls, html):
        parser = cls()
        parser.feed(html)
        assert parser.rows, "the page drew no budget report rows"
        return parser.rows

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        css = attrs.get("class") or ""
        if tag == "table" and "budget-report" in css.split():
            self._in_table = True
        elif not self._in_table:
            return
        elif tag == "tr":
            self._row, self._name, self._count = {}, "", -1
        elif tag == "td" and self._row is not None:
            self._count += 1
            self._td = self._count
            if "data-month" in attrs:
                self._cell = {"attrs": attrs, "text": "", "marked": False}
                self._row[attrs["data-month"]] = self._cell
        elif self._cell is not None and "past-budget-mark" in css.split():
            self._cell["marked"] = True

    def handle_endtag(self, tag):
        if tag == "table":
            self._in_table = False
        elif tag == "td":
            self._td, self._cell = -1, None
        elif tag == "tr" and self._row is not None:
            if self._name.strip():
                self.rows[self._name.strip()] = self._row
            self._row = None

    def handle_data(self, data):
        if self._cell is not None:
            self._cell["text"] += data
        elif self._row is not None and self._td == 0:
            self._name += data


def _cell(context, name, month):
    row = context.report.get(name)
    assert row is not None, f"no report row for {name!r}: {sorted(context.report)}"
    cell = row.get(month)
    assert cell is not None, f"no {month} cell for {name!r}"
    spent = getattr(context, "report_spend", {}).get((name, month))
    if spent is not None:
        assert f"${spent:,.2f}" in cell["text"], (
            f"the {month} cell does not show ${spent:,.2f}: {cell['text']!r}")
    return cell


@then('{name:Quoted} {month:Ago} is graded {side:Side} budget against ${amount:Dollars}')
def then_graded(context, name, month, side, amount):
    cell = _cell(context, name, month)
    assert cell["attrs"].get("data-verdict") == ("hit" if side == "under" else "miss"), cell
    assert float(cell["attrs"]["data-budget"]) == amount, cell
    assert re.search(rf"vs \${amount:,.0f} budget", cell["attrs"].get("title", "")), cell


@then('{name:Quoted} {month:Ago} is not graded')
def then_not_graded(context, name, month):
    cell = _cell(context, name, month)
    assert "data-verdict" not in cell["attrs"], cell
    assert "data-budget" not in cell["attrs"], cell
    assert "✓" not in cell["text"] and "!" not in cell["text"], cell


@then('{name:Quoted} {month:Ago} is marked as judged against a past budget')
def then_marked(context, name, month):
    cell = _cell(context, name, month)
    assert cell["marked"], cell
    assert cell["attrs"].get("title", "").endswith("budget then"), cell


@then('{name:Quoted} {month:Ago} is not marked as judged against a past budget')
def then_not_marked(context, name, month):
    cell = _cell(context, name, month)
    assert "data-verdict" in cell["attrs"], f"{month} isn't graded, so 'not marked' says nothing: {cell}"
    assert not cell["marked"], cell
    assert not cell["attrs"].get("title", "").endswith("budget then"), cell
