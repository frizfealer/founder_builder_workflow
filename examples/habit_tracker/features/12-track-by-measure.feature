Feature: 12. A user tracks a habit by measure
  Use case 12 of decisions.md section (a): a user tracks a habit by measure: an amount with a
  unit the user names, against a daily goal. Also rules 5a (a done day), 5b (a tap, measure)
  5d (a measure) and 6 (a changed goal) of section (c).

  Background:
    Given a signed-in user
    And today is Thursday 5 March 2026 in the account's time zone

  @planned @uc12
  Scenario: A user creates a measure habit with a unit they name and a daily goal
    When the user creates a measure habit "Cycle" with the unit "km" and a daily goal of 10
    Then "Cycle" is a measure habit with the unit "km" and a daily goal of 10

  @planned @uc12 @rule5b @rule5a
  Scenario: A tap opens the editor for the amount, and a day below its goal shows as partly filled
    Given the user has a measure habit "Cycle" with the unit "km" and a daily goal of 10
    When the user taps "Cycle" for today
    Then the editor opens for today's amount of "Cycle"
    When the user enters the amount 5.25
    Then "Cycle" has 5.25 km today
    And today shows as partly filled for "Cycle"
    And "Cycle" is not done today

  @planned @uc12 @rule5a
  Scenario: A day counts as done when its amount reaches the daily goal
    Given the user has a measure habit "Cycle" with the unit "km" and a daily goal of 10
    When the user enters the amount 10 for "Cycle" today
    Then "Cycle" has 10 km today
    And "Cycle" is done today

  @planned @uc12 @rule5b
  Scenario: An amount can be lowered in the editor
    Given the user has a measure habit "Cycle" with the unit "km" and a daily goal of 10
    And "Cycle" has 10 km today
    When the user enters the amount 4 for "Cycle" today
    Then "Cycle" has 4 km today
    And "Cycle" is not done today

  @planned @uc12 @rule5d
  Scenario Outline: A measure accepts a positive number with up to two decimals
    Given the user has a measure habit "Cycle" with the unit "km" and a daily goal of 10
    When the user enters the amount <amount> for "Cycle" today
    Then "Cycle" has <amount> km today

    Examples:
      | amount |
      | 7      |
      | 0.5    |
      | 5.25   |

  @planned @uc12 @rule5d
  Scenario Outline: A measure does not accept a number below 0 or with more than two decimals
    Given the user has a measure habit "Cycle" with the unit "km" and a daily goal of 10
    And "Cycle" has 3 km today
    When the user enters the amount <amount> for "Cycle" today
    Then the amount <amount> is not accepted
    And the user sees a short message, beside where the amount was typed, saying what is accepted
    And "Cycle" has 3 km today

    Examples:
      | amount |
      | 5.125  |
      | -2     |

  @planned @uc12 @rule5d
  Scenario: The unit is free text and nothing is converted
    Given the user has a measure habit "Meditate" with the unit "minutes" and a daily goal of 20
    When the user enters the amount 90 for "Meditate" today
    Then "Meditate" has 90 minutes today

  @planned @uc12 @uc4 @rule5d @rule5b
  Scenario: Entering 0 clears the day
    Given the user has a measure habit "Cycle" with the unit "km" and a daily goal of 10
    And "Cycle" has 3 km today
    When the user enters the amount 0 for "Cycle" today
    Then "Cycle" has nothing today
    And "Cycle" is not done today

  @planned @uc12 @uc6 @rule6
  Scenario: A changed daily goal of a measure counts the whole history again
    Given the user has a measure habit "Cycle" with the unit "km" and a daily goal of 10
    And "Cycle" had 6 km on Monday 2 March 2026, 6 km on Tuesday 3 March 2026 and 10 km on Wednesday 4 March 2026
    And "Cycle" has nothing today
    And the current streak of "Cycle" is 1
    When the user changes the daily goal of "Cycle" to 6
    Then the current streak of "Cycle" is 3
