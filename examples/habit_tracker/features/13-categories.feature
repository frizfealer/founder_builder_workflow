Feature: 13. A user puts a habit in one or several categories
  Use case 13 of decisions.md section (a): a user puts a habit in one or several categories,
  from a ready-made list or ones they create, as the reference app does. The ready-made list
  has twelve categories, and choosing a category shows only the habits in it.

  Background:
    Given a signed-in user
    And the user has a yes-or-no habit "Read"

  @planned @uc13
  Scenario: A user puts a habit in a category from the ready-made list
    When the user puts "Read" in the category "study" from the ready-made list
    Then "Read" is in "study"

  @planned @uc13
  Scenario: The ready-made list has twelve categories
    When the user chooses a category for "Read"
    Then the ready-made list offers fitness, art, study, health, social, finances, work, nutrition, other, morning, day and evening

  @planned @uc13
  Scenario: A user creates a category and puts a habit in it
    When the user creates the category "Languages"
    And the user puts "Read" in "Languages"
    Then "Read" is in "Languages"

  @planned @uc13
  Scenario: A habit can be in several categories
    Given the user has created the category "Languages"
    When the user puts "Read" in "Languages" and in the category "evening" from the ready-made list
    Then "Read" is in both categories

  @planned @uc13
  Scenario: Choosing a category shows only the habits in it
    Given the user also has the habits "Walk" and "Water"
    And only "Read" is in the category "Languages"
    When the user chooses "Languages" in the list of today's habits
    Then the list of today's habits shows "Read" only
