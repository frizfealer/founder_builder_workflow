Feature: 11. A user tracks a habit by count
  Use case 11 of decisions.md section (a): a user tracks a habit by count: a daily goal such as
  8, reached by adding one at a time or by entering the total. Also rules 5a (a done day),
  5b (a tap, count) and 6 (a changed goal) of section (c).

  Background:
    Given a signed-in user
    And today is Thursday 5 March 2026 in the account's time zone

  @planned @uc11 @rule5b
  Scenario: A count habit's "on tap" setting is chosen when the habit is created
    When the user creates a count habit "Water" with a daily goal of 8 and the "on tap" setting "add one"
    Then "Water" is a count habit with a daily goal of 8
    And the "on tap" setting of "Water" is "add one"

  @planned @uc11 @rule5b @rule5a
  Scenario: With "add one", a tap adds one to today's total, and a day below its goal shows as partly filled
    Given the user has a count habit "Water" with a daily goal of 8 and the "on tap" setting "add one"
    And "Water" has 3 today
    When the user taps "Water" for today
    Then "Water" has 4 today
    And today shows as partly filled for "Water"
    And "Water" is not done today

  @planned @uc11 @rule5a
  Scenario: A day counts as done when its amount reaches the daily goal
    Given the user has a count habit "Water" with a daily goal of 8 and the "on tap" setting "add one"
    And "Water" has 7 today
    When the user taps "Water" for today
    Then "Water" has 8 today
    And "Water" is done today

  @planned @uc11 @rule5b @rule5a
  Scenario: With "enter total", a tap opens the editor to type the total
    Given the user has a count habit "Water" with a daily goal of 8 and the "on tap" setting "enter total"
    When the user taps "Water" for today
    Then the editor opens for today's total of "Water"
    When the user types the total 6
    Then "Water" has 6 today
    And today shows as partly filled for "Water"

  @planned @uc11 @uc6 @rule5b
  Scenario: The "on tap" setting can be changed later
    Given the user has a count habit "Water" with a daily goal of 8 and the "on tap" setting "add one"
    When the user changes the "on tap" setting of "Water" to "enter total"
    And the user taps "Water" for today
    Then the editor opens for today's total of "Water"

  @planned @uc11 @rule5b @rule5a
  Scenario: The editor is always reachable, so an amount can be lowered
    Given the user has a count habit "Water" with a daily goal of 8 and the "on tap" setting "add one"
    And "Water" has 8 today
    When the user opens the editor for today's total of "Water"
    And the user types the total 5
    Then "Water" has 5 today
    And "Water" is not done today
    And today shows as partly filled for "Water"

  @planned @uc11 @uc5 @rule5a
  Scenario: Streaks use done days only
    Given the user has a count habit "Water" with a daily goal of 8
    And "Water" had 5 on Monday 2 March 2026, 8 on Tuesday 3 March 2026 and 8 on Wednesday 4 March 2026
    And "Water" has nothing today
    Then the current streak of "Water" is 2

  @planned @uc11 @uc6 @rule6
  Scenario: A changed daily goal counts the whole history again, so the streak number can jump
    Given the user has a count habit "Water" with a daily goal of 8
    And "Water" had 6 on Monday 2 March 2026, 6 on Tuesday 3 March 2026 and 8 on Wednesday 4 March 2026
    And "Water" has nothing today
    And the current streak of "Water" is 1
    When the user changes the daily goal of "Water" to 6
    Then the current streak of "Water" is 3

  @planned @uc11 @rule5b @rule5a
  Scenario: With "add one", a tap after the daily goal is reached still adds one, and the amount above the goal is kept
    Given the user has a count habit "Water" with a daily goal of 8 and the "on tap" setting "add one"
    And "Water" has 8 today
    When the user taps "Water" for today
    Then "Water" has 9 today
    And "Water" is done today
    When the user opens the habit tracker again
    Then "Water" has 9 today

  @planned @uc11 @rule5b
  Scenario: Typing the total 0 clears the day
    Given the user has a count habit "Water" with a daily goal of 8
    And "Water" has 5 today
    When the user opens the editor for today's total of "Water"
    And the user types the total 0
    Then "Water" has nothing today
    And "Water" is not done today

  @planned @uc11 @rule5b
  Scenario: In the editor the user can choose "minus one" or "return to 0"
    Given the user has a count habit "Water" with a daily goal of 8
    And "Water" has 5 today
    When the user opens the editor for today's total of "Water"
    And the user chooses "minus one"
    Then "Water" has 4 today
    When the user chooses "return to 0"
    Then "Water" has nothing today
    And "Water" is not done today

  @planned @uc11 @rule5b
  Scenario Outline: A count's total is a whole number, 0 or more
    Given the user has a count habit "Water" with a daily goal of 8
    And "Water" has 3 today
    When the user opens the editor for today's total of "Water"
    And the user types the total <total>
    Then the total <total> is not accepted
    And "Water" has 3 today

    Examples:
      | total |
      | 2.5   |
      | -1    |
