Feature: 10. A user turns on an email reminder for a habit
  Use case 10 of decisions.md section (a): a user turns on an email reminder for a habit.
  Reminders are off until turned on. Also rule 10 (a reminder email) of section (c).

  Background:
    Given a signed-in free user with the email address "ana@example.com"
    And the account's time zone is the time zone of Tokyo
    And the email service delivers the emails the habit tracker sends
    And the user has a yes-or-no habit "Read"

  @planned @uc10
  Scenario: Reminders are off until turned on
    Given the user has not turned on a reminder for "Read"
    And "Read" is not done on Monday 2 March 2026
    When the whole of Monday 2 March 2026 passes in Tokyo
    Then no reminder email for "Read" is sent to "ana@example.com"

  @planned @uc10 @rule10
  Scenario: A reminder email is sent at the chosen time in the account's time zone when the habit is not yet done
    Given the user has turned on a reminder for "Read" at 20:00
    And "Read" is not done on Monday 2 March 2026
    When it becomes 20:00 on Monday 2 March 2026 in Tokyo
    Then one reminder email for "Read" is sent to "ana@example.com"

  @planned @uc10 @rule10
  Scenario: No reminder email is sent when the habit is already done that day
    Given the user has turned on a reminder for "Read" at 20:00
    And "Read" is done on Monday 2 March 2026
    When it becomes 20:00 on Monday 2 March 2026 in Tokyo
    Then no reminder email for "Read" is sent to "ana@example.com"

  @planned @uc10 @uc11 @rule10 @rule5a
  Scenario: A reminder email is sent when a count habit is below its daily goal
    Given the user has a count habit "Water" with a daily goal of 8
    And the user has turned on a reminder for "Water" at 20:00
    And "Water" has 5 on Monday 2 March 2026
    When it becomes 20:00 on Monday 2 March 2026 in Tokyo
    Then one reminder email for "Water" is sent to "ana@example.com"

  @planned @uc10 @rule10
  Scenario: Every reminder email turns the reminder off in one click
    Given the user has turned on a reminder for "Read" at 20:00
    And a reminder email for "Read" has arrived at "ana@example.com" on Monday 2 March 2026
    And "Read" is not done on Tuesday 3 March 2026
    And the user has signed out of the habit tracker
    When the user clicks the link in that email once, and does nothing more
    Then the reminder for "Read" is off
    When it becomes 20:00 on Tuesday 3 March 2026 in Tokyo
    Then no reminder email for "Read" is sent to "ana@example.com"

  @planned @uc10 @rule10
  Scenario: A habit has one reminder, so at most one email a day
    Given the user has turned on a reminder for "Read" at 20:00
    And "Read" is not done on Monday 2 March 2026
    Then the user cannot add a second reminder for "Read"
    When the whole of Monday 2 March 2026 passes in Tokyo
    Then exactly one reminder email for "Read" is sent to "ana@example.com" that day

  @planned @uc10 @rule10
  Scenario: The reminder time is chosen in whole hours
    When the user turns on a reminder for "Read"
    Then the user can choose 20:00 as its time
    And the user cannot choose 20:30 as its time

  @planned @uc10 @rule10
  Scenario: Reminders are free
    Given the user has not paid for the full version
    When the user turns on a reminder for "Read" at 20:00
    Then the reminder for "Read" is on

  @planned @uc10 @uc8 @rule10 @rule4a
  Scenario: No reminder email is sent on a day the habit is not due
    Given the user has a yes-or-no habit "Run" due on Monday, Wednesday and Friday
    And the user has turned on a reminder for "Run" at 20:00
    And "Run" is not done on Tuesday 3 March 2026 or Wednesday 4 March 2026
    When it becomes 20:00 on Tuesday 3 March 2026 in Tokyo
    Then no reminder email for "Run" is sent to "ana@example.com"
    When it becomes 20:00 on Wednesday 4 March 2026 in Tokyo
    Then one reminder email for "Run" is sent to "ana@example.com"

  @planned @uc10 @uc6 @rule10
  Scenario: No reminder email is sent for an archived habit
    Given the user has turned on a reminder for "Read" at 20:00
    And "Read" is not done on Monday 2 March 2026
    And the user has archived "Read"
    When it becomes 20:00 on Monday 2 March 2026 in Tokyo
    Then no reminder email for "Read" is sent to "ana@example.com"

  @planned @uc10 @uc7 @rule10 @rule7
  Scenario: No reminder email is sent for a habit that is read-only after a lapsed payment
    Given the user's payment has lapsed
    And the user has a read-only habit "Stretch" with a reminder turned on at 20:00
    And "Stretch" is not done on Monday 2 March 2026
    When it becomes 20:00 on Monday 2 March 2026 in Tokyo
    Then no reminder email for "Stretch" is sent to "ana@example.com"

  @planned @uc10 @uc8 @rule10
  Scenario: A habit due a number per week gets a reminder on each day it is not done, until the week's goal is met
    Given the user has a yes-or-no habit "Swim" due 2 per week
    And the user has turned on a reminder for "Swim" at 20:00
    And "Swim" is done on Monday 2 March 2026
    And "Swim" is not done on Tuesday 3 March 2026
    When it becomes 20:00 on Tuesday 3 March 2026 in Tokyo
    Then one reminder email for "Swim" is sent to "ana@example.com"
    When it becomes 10:00 on Wednesday 4 March 2026 in Tokyo
    And the user marks Wednesday 4 March 2026 done for "Swim"
    And it becomes 20:00 on Thursday 5 March 2026 in Tokyo
    Then no reminder email for "Swim" is sent to "ana@example.com" on Thursday 5 March 2026
