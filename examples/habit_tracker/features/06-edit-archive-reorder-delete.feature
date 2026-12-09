Feature: 6. A user edits, archives and restores a habit, and drags habits into the order they want
  Use case 6 of decisions.md section (a): a user edits, archives and restores a habit, and drags
  habits into the order they want. Archiving hides a habit and keeps its history. An archived
  habit can be deleted (rule 14). Also rules 5c (the tracking mode) and 14 (deleting a habit)
  of section (c). A changed goal (rule 6) is in features 8 and 11.

  Background:
    Given a signed-in user
    And today is Thursday 5 March 2026 in the account's time zone

  @planned @uc6
  Scenario: A user edits a habit's name and colour
    Given the user has a yes-or-no habit "Read" with the colour green
    When the user changes the name of "Read" to "Read a book" and its colour to blue
    Then "Read a book" is in the list of today's habits with the colour blue
    And no habit named "Read" is in the list of today's habits

  @planned @uc6 @rule5c
  Scenario: The tracking mode is fixed when the habit is created
    Given the user has a yes-or-no habit "Read"
    When the user edits "Read"
    Then the user cannot change the tracking mode of "Read"
    And "Read" is still a yes-or-no habit

  @planned @uc6
  Scenario: Archiving hides a habit and keeps its history
    Given the user has the habits "Read" and "Stretch"
    And "Stretch" is done on Monday 2 March 2026
    When the user archives "Stretch"
    Then "Stretch" is not in the list of today's habits
    And "Stretch" is not in the history view
    And "Stretch" is in the list of archived habits
    When the user restores "Stretch"
    Then "Stretch" is in the list of today's habits
    And "Stretch" is in the history view, done on Monday 2 March 2026

  @planned @uc6
  Scenario: A user drags habits into the order they want
    Given the user has the habits "Read", "Walk" and "Water", in that order
    When the user drags "Water" to the top of the list of today's habits
    Then the list of today's habits shows "Water", "Read" and "Walk", in that order
    When the user opens the habit tracker again
    Then the list of today's habits shows "Water", "Read" and "Walk", in that order

  @planned @uc6 @rule14
  Scenario: An archived habit is deleted after a confirmation, with its check-ins
    Given the user has an archived habit "Stretch"
    And "Stretch" is done on Monday 2 March 2026
    When the user deletes "Stretch" from the list of archived habits
    And the user confirms
    Then "Stretch" is not in the list of archived habits
    And "Stretch" is not in the list of today's habits
    And the deletion has no undo: "Stretch" cannot be restored
    And a file of the user's history downloaded after that holds no "Stretch"

  @planned @uc6 @rule14
  Scenario: Without a confirmation nothing is deleted
    Given the user has an archived habit "Stretch"
    When the user deletes "Stretch" from the list of archived habits
    And the user does not confirm
    Then "Stretch" is in the list of archived habits

  @planned @uc6 @rule14
  Scenario: A habit that is not archived cannot be deleted
    Given the user has a yes-or-no habit "Read" that is not archived
    Then the user cannot delete "Read"
