Feature: 5. A user sees a habit's current and best streak
  Use case 5 of decisions.md section (a): a user sees a habit's current and best streak. Also
  rules 3 (when a streak breaks) and 13 (the best streak) of section (c). Streaks of habits due
  per week or per month are in feature 8, and a changed goal in features 8 and 11.

  Background:
    Given a signed-in user
    And the user has a yes-or-no habit "Read" due every day
    And today is Thursday 5 March 2026 in the account's time zone

  @planned @uc5 @rule3
  Scenario: The current streak counts days in a row that end today
    Given "Read" is done on Monday 2 March 2026, Tuesday 3 March 2026, Wednesday 4 March 2026 and today
    Then the current streak of "Read" is 4

  @planned @uc5 @rule3
  Scenario: An unfinished day does not break the streak
    Given "Read" is done on Monday 2 March 2026, Tuesday 3 March 2026 and Wednesday 4 March 2026
    And "Read" is not done today
    Then the current streak of "Read" is 3

  @planned @uc5 @rule3
  Scenario: A day not done before today breaks the streak
    Given "Read" is done on Sunday 1 March 2026, Monday 2 March 2026 and Tuesday 3 March 2026
    And "Read" is not done on Wednesday 4 March 2026 or today
    Then the current streak of "Read" is 0

  @planned @uc5 @rule13
  Scenario: The best streak is shown beside the current streak
    Given "Read" was done every day from Monday 9 February 2026 to Friday 13 February 2026
    And "Read" was not done from Saturday 14 February 2026 to Tuesday 3 March 2026
    And "Read" is done on Wednesday 4 March 2026 and today
    When the user sees the current streak of "Read"
    Then the current streak of "Read" is 2
    And the best streak of "Read", 5, is shown beside it
