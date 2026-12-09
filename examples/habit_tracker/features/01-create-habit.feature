Feature: 1. A user creates a habit
  Use case 1 of decisions.md section (a): a user creates a habit with a name, a colour and an
  icon. How often it is due, its tracking mode and its categories are in features 8, 11, 12
  and 13.

  Background:
    Given a signed-in user

  @planned @uc1
  Scenario: A user creates a habit with a name, a colour and an icon
    Given the user has no habits
    When the user creates a habit with the name "Read", the colour green and the icon of a book
    Then "Read" is in the list of today's habits
    And "Read" has the colour green and the icon of a book

  @planned @uc1
  Scenario: A habit just created comes first in the list of today's habits
    Given the user has the habits "Walk" and "Stretch", in that order
    When the user creates a habit with the name "Read"
    Then the list of today's habits shows "Read", "Walk" and "Stretch", in that order

  @planned @uc1
  Scenario: A name is required
    When the user tries to create a habit with no name
    Then no habit is created

  @planned @uc1
  Scenario: A name has up to 50 characters
    When the user creates a habit with a name of 50 characters
    Then that habit is in the list of today's habits
    When the user tries to create a habit with a name of 51 characters
    Then no habit with that name is created

  @planned @uc1
  Scenario: Two habits may have the same name
    Given the user has a habit "Read"
    When the user creates a habit with the name "Read"
    Then the list of today's habits shows two habits named "Read"
