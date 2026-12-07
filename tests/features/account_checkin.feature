@issue-610
Feature: A credit card check-in takes the amount owed
  On /accounts, a check-in records what the bank says an account holds and
  adds one adjustment that closes the gap. On a credit card the bank shows
  what you owe as a plain number, so a number typed there is the amount owed,
  with or without a minus sign (#610). Other accounts read it as typed.

  Scenario: A bare number on a credit card is what I owe
    Given user A has a credit card "Visa" owing $500.00
    When user A checks in "Visa" with "450"
    Then "Visa" owes $450.00
    And one adjustment of $50.00 was recorded on "Visa"

  Scenario: A minus sign on a credit card still means what I owe
    Given user A has a credit card "Visa" owing $500.00
    When user A checks in "Visa" with "-450"
    Then "Visa" owes $450.00

  Scenario: A matching credit card check-in records nothing
    Given user A has a credit card "Visa" owing $500.00
    When user A checks in "Visa" with "500"
    Then no adjustment was recorded on "Visa"

  Scenario: A bank account reads the number as typed
    Given user A has a bank account "Checking" holding $200.00
    When user A checks in "Checking" with "120"
    Then "Checking" holds $120.00
