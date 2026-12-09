Feature: 8. A user sets how often a habit is due
  Use case 8 of decisions.md section (a): a user sets how often a habit is due: every day,
  chosen days of the week (any of the seven), a number per week, or a number per month. The
  streak counts the periods in which the goal was met. Also rules 2 (when a week starts),
  3 (when a streak breaks) and 6 (a changed goal) of section (c). A check-in on a day that is
  not due (rule 4a) is in feature 4.

  Background:
    Given a signed-in user

  @planned @uc8
  Scenario: A new habit is due every day unless the user chooses otherwise
    When the user creates a yes-or-no habit "Read" without choosing how often it is due
    Then "Read" is due every day

  @planned @uc8
  Scenario Outline: A habit can be due on any chosen days of the week
    When the user creates a yes-or-no habit "Run" due on <days>
    Then "Run" is due on <days>

    Examples:
      | days                         |
      | Monday, Wednesday and Friday |
      | Saturday and Sunday          |
      | Tuesday                      |
      | Thursday                     |

  @planned @uc8 @uc5 @rule3
  Scenario: For chosen days of the week each chosen day is a period, and the streak counts chosen days done in a row
    Given the user has a yes-or-no habit "Run" due on Monday, Wednesday and Friday
    And "Run" was done on Monday 23 February 2026, Wednesday 25 February 2026, Friday 27 February 2026 and Monday 2 March 2026
    And "Run" was done on no other day
    And today is Wednesday 4 March 2026 in the account's time zone
    And "Run" is not done today
    Then the current streak of "Run" is 4

  @planned @uc8 @uc5 @rule3
  Scenario: A chosen day not done breaks the streak
    Given the user has a yes-or-no habit "Run" due on Monday, Wednesday and Friday
    And "Run" was done on Monday 23 February 2026, Wednesday 25 February 2026 and Monday 2 March 2026 only
    And today is Tuesday 3 March 2026 in the account's time zone
    Then the current streak of "Run" is 1

  @planned @uc8 @rule3
  Scenario: A habit due a number per week counts the weeks in which the goal was met, and an unfinished week does not break it
    Given the user has a yes-or-no habit "Swim" due 2 per week
    And "Swim" was done on Tuesday 17 February 2026 and Thursday 19 February 2026
    And "Swim" was done on Wednesday 25 February 2026 and Saturday 28 February 2026
    And today is Wednesday 4 March 2026 in the account's time zone
    And "Swim" is not done yet in this week
    Then the current streak of "Swim" is 2

  @planned @uc8 @rule3
  Scenario: A week before this one in which the goal was not met breaks the streak
    Given the user has a yes-or-no habit "Swim" due 2 per week
    And "Swim" was done on Tuesday 17 February 2026 and Thursday 19 February 2026
    And "Swim" was done on Wednesday 25 February 2026 only, in the week from Monday 23 February 2026 to Sunday 1 March 2026
    And today is Wednesday 4 March 2026 in the account's time zone
    Then the current streak of "Swim" is 0

  @planned @uc8 @rule2
  Scenario: A week starts on Monday
    Given the user has a yes-or-no habit "Swim" due 2 per week
    And "Swim" was done on Saturday 28 February 2026 and Sunday 1 March 2026 only
    And today is Monday 2 March 2026 in the account's time zone
    Then the current streak of "Swim" is 1

  @planned @uc8 @rule3
  Scenario: A habit due a number per month counts the months in which the goal was met, and an unfinished month does not break it
    Given the user has a yes-or-no habit "Piano" due 10 per month
    And "Piano" was done on 10 days of January 2026 and on 10 days of February 2026
    And "Piano" was done on Sunday 1 March 2026 and Monday 2 March 2026 only, in March 2026
    And today is Thursday 5 March 2026 in the account's time zone
    Then the current streak of "Piano" is 2

  @planned @uc8 @uc6 @rule6
  Scenario: A changed number per week counts the whole history again
    Given the user has a yes-or-no habit "Swim" due 3 per week
    And "Swim" was done on Tuesday 17 February 2026 and Thursday 19 February 2026
    And "Swim" was done on Wednesday 25 February 2026 and Saturday 28 February 2026
    And today is Wednesday 4 March 2026 in the account's time zone
    And the current streak of "Swim" is 0
    When the user changes "Swim" to be due 2 per week
    Then the current streak of "Swim" is 2

  @planned @uc8 @uc6 @rule6
  Scenario: Other chosen days of the week count the whole history again
    Given the user has a yes-or-no habit "Run" due on Monday, Wednesday and Friday
    And "Run" was done on Monday 23 February 2026, Wednesday 25 February 2026 and Monday 2 March 2026 only
    And today is Tuesday 3 March 2026 in the account's time zone
    And the current streak of "Run" is 1
    When the user changes "Run" to be due on Monday and Wednesday
    Then the current streak of "Run" is 3

  @planned @uc8 @uc6 @rule6
  Scenario: A change from one kind of how often a habit is due to another counts the whole history again
    Given the user has a yes-or-no habit "Swim" due every day
    And "Swim" was done on Tuesday 17 February 2026 and Thursday 19 February 2026
    And "Swim" was done on Wednesday 25 February 2026 and Saturday 28 February 2026
    And "Swim" was done on no other day
    And today is Wednesday 4 March 2026 in the account's time zone
    And the current streak of "Swim" is 0
    When the user changes "Swim" to be due 2 per week
    Then the current streak of "Swim" is 2
