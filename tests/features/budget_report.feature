@issue-36
Feature: The budget report grades each month against the budget in effect then
  The report on /budgets grades the last six complete months. Each month is
  judged against the budget that was in effect at its end, read from
  budget_history, rather than against today's amount (#36). A month with no
  budget in effect is not graded at all, because migration 22 seeded a history
  row for every budget that existed, so no row means none had been set yet.

  "N months ago" is a month of the report window: 1 month ago is the last
  complete month. Every budget change and every expense lands on the 15th.

  Scenario: A month is graded against the budget in effect at its end
    Given user A set a $100 budget for "Groceries" 4 months ago
    And user A changed the "Groceries" budget to $300 2 months ago
    And user A spent $200 on "Groceries" 3 months ago
    And user A spent $200 on "Groceries" 2 months ago
    When user A opens the budgets page
    Then "Groceries" 3 months ago is graded over budget against $100
    And "Groceries" 2 months ago is graded under budget against $300

  Scenario: A month before any budget was set is not graded
    Given user A set a $100 budget for "Groceries" 2 months ago
    And user A spent $150 on "Groceries" 4 months ago
    When user A opens the budgets page
    Then "Groceries" 4 months ago is not graded

  Scenario: A month after the budget was cleared is not graded
    Given user A set a $100 budget for "Groceries" 5 months ago
    And user A cleared the "Groceries" budget 3 months ago
    And user A spent $150 on "Groceries" 1 month ago
    When user A opens the budgets page
    Then "Groceries" 1 month ago is not graded

  Scenario: A month judged against a past budget is marked
    Given user A set a $100 budget for "Groceries" 4 months ago
    And user A changed the "Groceries" budget to $300 2 months ago
    And user A spent $50 on "Groceries" 3 months ago
    And user A spent $50 on "Groceries" 1 month ago
    When user A opens the budgets page
    Then "Groceries" 3 months ago is marked as judged against a past budget
    And "Groceries" 1 month ago is not marked as judged against a past budget
