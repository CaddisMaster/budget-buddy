"""Steps for account_checkin.feature (#610): a credit card check-in takes the
amount owed. Balances are read straight from the ledger (`account_balance`),
and adjustments are counted by the check-in's own description on that account.

⚠️ Types and `_user` come from `tests/features/support.py`, imported before any
step below is defined. See that module for why the import order matters.
"""
from datetime import date

from behave import given, register_type, then, when

from tests.features.support import HX, _pattern, _user
from tests.helpers import _connection, _login, account_balance, create_account, create_transaction

CHECKIN = "Balance check-in"


@_pattern(r'"[^"]+"')
def _name(text):
    return text.strip('"')


@_pattern(r"\d+\.\d{2}")
def _cash(text):
    return float(text)


register_type(Name=_name, Cash=_cash)


def _open(context, who, name, kind, opening):
    """An account whose ledger balance is `opening` (negative for a debt)."""
    user = _user(context, who)
    aid = create_account(user["id"], name, account_type=kind)
    create_transaction(user["id"], aid, abs(opening), date.today().isoformat(),
                       transaction_type="income" if opening > 0 else "expense")
    if not hasattr(context, "checkin_accounts"):
        context.checkin_accounts = {}
    context.checkin_accounts[name] = aid


@given('user {who:Who} has a credit card {name:Name} owing ${owed:Cash}')
def given_card(context, who, name, owed):
    _open(context, who, name, "Credit Card", -owed)


@given('user {who:Who} has a bank account {name:Name} holding ${held:Cash}')
def given_bank(context, who, name, held):
    _open(context, who, name, "Bank Account", held)


@when('user {who:Who} checks in {name:Name} with "{typed}"')
def when_checks_in(context, who, name, typed):
    client = context.app.test_client()
    _login(client, _user(context, who)["username"])
    aid = context.checkin_accounts[name]
    response = client.post(f"/accounts/{aid}/checkin", headers=HX,
                           data={"actual_balance": typed})
    assert response.status_code == 200, response.status_code
    assert "inline-error" not in response.get_data(as_text=True), "the check-in was refused"


def _adjustments(context, name):
    conn = _connection()
    cur = conn.cursor()
    cur.execute("SELECT amount FROM transactions WHERE account_id = %s AND description = %s "
                "AND is_adjustment", (context.checkin_accounts[name], CHECKIN))
    rows = [float(r[0]) for r in cur.fetchall()]
    cur.close()
    conn.close()
    return rows


@then('{name:Name} owes ${owed:Cash}')
def then_owes(context, name, owed):
    assert account_balance(context.checkin_accounts[name]) == -owed


@then('{name:Name} holds ${held:Cash}')
def then_holds(context, name, held):
    assert account_balance(context.checkin_accounts[name]) == held


@then('one adjustment of ${amount:Cash} was recorded on {name:Name}')
def then_one_adjustment(context, amount, name):
    assert _adjustments(context, name) == [amount]


@then('no adjustment was recorded on {name:Name}')
def then_no_adjustment(context, name):
    assert _adjustments(context, name) == []
