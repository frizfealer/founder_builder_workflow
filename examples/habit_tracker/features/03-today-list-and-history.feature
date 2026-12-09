Feature: 3. A user sees today's habits in a list, and each habit's history day by day
  Use case 3 of decisions.md section (a): a user sees today's habits in a list, and each
  habit's history day by day. Also section (b), "Name and look": the first screen is the list
  of today's habits, and the history view shows 90 days of each habit; and section (a): a done
  habit stays in place. Also rules 4 (the history view's days) and 4a (a day that is not due)
  of section (c). A day below its goal is in features 11 and 12.

  Background:
    Given a signed-in user
    And today is Thursday 5 March 2026 in the account's time zone

  @planned @uc3
  Scenario: The first screen is the list of today's habits
    Given the user has the habits "Read", "Walk" and "Water", in that order
    When the user opens the habit tracker
    Then the first thing the user sees is the list of today's habits
    And the list of today's habits shows "Read", "Walk" and "Water", in that order

  @planned @uc3
  Scenario: A done habit stays in place
    Given the user has the habits "Read", "Walk" and "Water", in that order
    And none of them is done today
    When the user taps "Walk" for today
    Then "Walk" is done today
    And the list of today's habits shows "Read", "Walk" and "Water", in that order

  @planned @uc3
  Scenario: The history view shows each habit's history day by day
    Given the user has the habits "Read" and "Walk"
    And "Read" is done on Monday 2 March 2026 and Tuesday 3 March 2026
    And "Walk" is done on Wednesday 4 March 2026
    When the user opens the history view
    Then the history view shows the 90 days ending today for each of "Read" and "Walk"
    And it shows "Read" done on Monday 2 March 2026 and Tuesday 3 March 2026, and not on Wednesday 4 March 2026
    And it shows "Walk" done on Wednesday 4 March 2026, and not on Monday 2 March 2026

  @planned @uc3
  Scenario: A user with no active habit is invited to create one
    Given the user has no active habit
    When the user opens the habit tracker
    Then the user is invited to create a habit

  @planned @uc3 @rule4
  Scenario: The history view steps back 90 days at a time, to one year before today
    Given the user has a yes-or-no habit "Read"
    And "Read" is done on Wednesday 5 March 2025
    When the user opens the history view
    Then the history view shows the 90 days ending today for "Read"
    When the user steps back 90 days at a time until Wednesday 5 March 2025 is shown
    Then the history view shows "Read" done on Wednesday 5 March 2025
    And the history view shows no day before Wednesday 5 March 2025

  @planned @uc3 @uc8 @rule4a
  Scenario: On a day it is not due a habit stays in its place, dimmed and marked as not due today
    Given the user has the habits "Read", "Run" and "Water", in that order
    And "Run" is due on Monday, Wednesday and Friday
    When the user opens the habit tracker
    Then the list of today's habits shows "Read", "Run" and "Water", in that order
    And "Run" is dimmed and marked as not due today
    And "Read" and "Water" are not marked as not due today
