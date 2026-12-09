Feature: 4. A user marks or clears a past day
  Use case 4 of decisions.md section (a): a user marks or clears a past day. Also rules 4
  (which days can be changed) and 4a (a day that is not due) of section (c).

  Background:
    Given a signed-in user
    And today is Thursday 5 March 2026 in the account's time zone

  @planned @uc4
  Scenario: A user marks a past day
    Given the user has a yes-or-no habit "Read"
    And "Read" is not done on Monday 2 March 2026
    When the user marks Monday 2 March 2026 done for "Read"
    Then "Read" is done on Monday 2 March 2026

  @planned @uc4
  Scenario: A user clears a past day
    Given the user has a yes-or-no habit "Read"
    And "Read" is done on Monday 2 March 2026
    When the user clears Monday 2 March 2026 for "Read"
    Then "Read" is not done on Monday 2 March 2026

  @planned @uc4 @uc5 @rule3
  Scenario: A marked past day counts in the streak
    Given the user has a yes-or-no habit "Read"
    And "Read" is done on Monday 2 March 2026 and Wednesday 4 March 2026
    And "Read" is not done on Tuesday 3 March 2026 or today
    And the current streak of "Read" is 1
    When the user marks Tuesday 3 March 2026 done for "Read"
    Then the current streak of "Read" is 3

  @planned @uc4 @rule4
  Scenario: A day one year before today can be changed
    Given the user has a yes-or-no habit "Read"
    When the user marks Wednesday 5 March 2025 done for "Read"
    Then "Read" is done on Wednesday 5 March 2025

  @planned @uc4 @rule4
  Scenario: A day more than one year before today cannot be changed
    Given the user has a yes-or-no habit "Read"
    When the user tries to mark Tuesday 4 March 2025 done for "Read"
    Then the user cannot mark Tuesday 4 March 2025
    And "Read" is not done on Tuesday 4 March 2025

  @planned @uc4 @rule4
  Scenario: When today is 29 February, the oldest day that can be changed is 28 February of the year before
    Given the user has a yes-or-no habit "Read"
    And the day has become Tuesday 29 February 2028 in the account's time zone
    When the user marks Sunday 28 February 2027 done for "Read"
    Then "Read" is done on Sunday 28 February 2027
    When the user tries to mark Saturday 27 February 2027 done for "Read"
    Then the user cannot mark Saturday 27 February 2027

  @planned @uc4 @rule4
  Scenario: A day before the habit was created can be changed
    Given the user created a yes-or-no habit "Read" today
    When the user marks Monday 2 March 2026 done for "Read"
    Then "Read" is done on Monday 2 March 2026

  @planned @uc4 @rule4
  Scenario: No future day can be changed
    Given the user has a yes-or-no habit "Read"
    When the user tries to mark Friday 6 March 2026 done for "Read"
    Then the user cannot mark Friday 6 March 2026
    And "Read" is not done on Friday 6 March 2026

  @planned @uc4 @uc8 @rule4a
  Scenario: A check-in on a past day that is not due is allowed and shown, and neither extends nor breaks the streak
    Given the user has a yes-or-no habit "Run" due on Monday, Wednesday and Friday
    And "Run" is done on Monday 2 March 2026 and Wednesday 4 March 2026
    And the current streak of "Run" is 2
    When the user marks Tuesday 3 March 2026 done for "Run"
    Then "Run" is done on Tuesday 3 March 2026
    And the check-in neither extends nor breaks the streak: the current streak of "Run" is still 2

  @planned @uc2 @uc8 @rule4a
  Scenario: A check-in today on a day that is not due is allowed and shown, and neither extends nor breaks the streak
    Given the user has a yes-or-no habit "Run" due on Monday, Wednesday and Friday
    And "Run" is done on Monday 2 March 2026 and Wednesday 4 March 2026
    And the current streak of "Run" is 2
    When the user taps "Run" for today
    Then "Run" is done today
    And the check-in neither extends nor breaks the streak: the current streak of "Run" is still 2
