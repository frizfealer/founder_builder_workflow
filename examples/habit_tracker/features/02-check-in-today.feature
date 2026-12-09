Feature: 2. A user checks a habit in for today, and undoes it
  Use case 2 of decisions.md section (a): a user checks a habit in for today, and undoes it.
  Also rules 1 (when a day ends), 5 (what is stored), 5b (a tap, yes or no) and 12 (a save
  that fails) of section (c). A tap on a count or a measure habit is in features 11 and 12.

  Background:
    Given a signed-in user
    And the user has a yes-or-no habit "Read"
    And today is Monday 2 March 2026 in the account's time zone

  @planned @uc2 @rule5b
  Scenario: A tap marks the day done
    Given "Read" is not done today
    When the user taps "Read" for today
    Then "Read" is done today

  @planned @uc2 @rule5b
  Scenario: A second tap undoes it
    Given "Read" is done today
    When the user taps "Read" for today
    Then "Read" is not done today

  @planned @uc2 @uc11 @rule5
  Scenario: Two open tabs cannot create two records for one day
    Given the user has a count habit "Water" with a daily goal of 8 and the "on tap" setting "add one"
    And "Water" has 3 today
    And the user has the habit tracker open in two tabs
    When the user taps "Water" for today once in each tab
    Then "Water" has 5 today
    When the user opens the habit tracker again
    Then "Water" has 5 today

  @planned @uc2 @rule5
  Scenario: A tap in a second open tab on a day another tab already marked done keeps it done
    Given the user has the habit tracker open in two tabs, both showing "Read" not done today
    When the user taps "Read" for today in the first tab
    And then the user taps "Read" for today in the second tab
    Then "Read" is done today
    And the second tab shows "Read" done today
    When the user opens the habit tracker again
    Then "Read" is done today

  @planned @uc2 @rule1
  Scenario: A day ends at midnight in the account's time zone
    Given the account's time zone is the time zone of Tokyo
    And it is 23:30 on Monday 2 March 2026 in Tokyo
    When the user taps "Read" for today
    And it becomes 00:10 on Tuesday 3 March 2026 in Tokyo
    Then "Read" is not done today
    And "Read" is done on Monday 2 March 2026

  @planned @uc2 @rule1
  Scenario: A check-in is stored as a date, not a moment
    Given the account's time zone is the time zone of Tokyo
    And "Read" is done on Monday 2 March 2026
    When the user changes the account's time zone to the time zone of New York
    Then "Read" is done on Monday 2 March 2026
    And "Read" is not done on Sunday 1 March 2026

  @planned @uc2 @rule12
  Scenario: A check-in that fails to save returns to its earlier state
    Given "Read" is not done today
    And a check-in cannot be saved just now
    When the user taps "Read" for today
    Then "Read" returns to not done today
    And the user sees a short message that the check-in was not saved and to try again
    And the message goes away by itself
    When the user opens the habit tracker again
    Then "Read" is not done today

  @planned @uc2 @rule12
  Scenario: An undo that fails to save returns to its earlier state
    Given "Read" is done today
    And a check-in cannot be saved just now
    When the user taps "Read" for today
    Then "Read" returns to done today
    And the user sees a short message that the check-in was not saved and to try again
