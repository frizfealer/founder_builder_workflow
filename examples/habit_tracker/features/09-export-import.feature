Feature: 9. A user downloads their history as a file and loads such a file back
  Use case 9 of decisions.md section (a): a user downloads their history as a file and loads
  such a file back. Import reads our own export file only. Both are free. Also rule 11 (an
  import) of section (c). Export after a lapsed payment is in feature 7, and after deleting a
  habit in feature 6.

  Background:
    Given a signed-in free user
    And today is Thursday 5 March 2026 in the account's time zone

  @planned @uc9
  Scenario: A free user downloads their history as a file
    Given the user has a yes-or-no habit "Read"
    And "Read" is done on Monday 2 March 2026 and Tuesday 3 March 2026
    When the user downloads their history as a file
    Then the file holds "Read" with its check-ins on Monday 2 March 2026 and Tuesday 3 March 2026

  @planned @uc9
  Scenario: The downloaded file holds archived habits too
    Given the user has an archived habit "Stretch"
    And "Stretch" is done on Monday 2 March 2026
    When the user downloads their history as a file
    Then the file holds "Stretch" with its check-in on Monday 2 March 2026

  @planned @uc9 @rule11
  Scenario: A free user loads a file back, and the import adds habits and check-ins and removes none
    Given a file the user downloaded from the habit tracker, holding a yes-or-no habit "Read" done on Monday 2 March 2026
    And the user has since archived and deleted "Read"
    And the user has a yes-or-no habit "Walk" done on Tuesday 3 March 2026 that is not in the file
    When the user loads the file
    Then the user has the habits "Read" and "Walk"
    And "Read" is done on Monday 2 March 2026
    And "Walk" is done on Tuesday 3 March 2026

  @planned @uc9 @uc11 @rule11
  Scenario Outline: Where a day is in both the file and the account, the larger amount is kept
    Given the user has a count habit "Water" with a daily goal of 8
    And a file the user downloaded from the habit tracker when "Water" had <in file> on Monday 2 March 2026
    And "Water" now has <in account> on Monday 2 March 2026
    When the user loads the file
    Then "Water" has <kept> on Monday 2 March 2026

    Examples:
      | in file | in account | kept |
      | 7       | 5          | 7    |
      | 5       | 7          | 7    |

  @planned @uc9 @rule11
  Scenario: Importing the same file twice creates no duplicate
    Given the user has a yes-or-no habit "Read" done on Monday 2 March 2026
    And a file the user downloaded from the habit tracker, holding "Read"
    When the user loads the file
    And the user loads the same file again
    Then the user has one habit named "Read"
    And "Read" is done on Monday 2 March 2026
    And a file of the user's history downloaded after that holds "Read" with one check-in on Monday 2 March 2026

  @planned @uc9
  Scenario: A file that is not our own export file is not read
    Given a file that the habit tracker did not export
    When the user loads the file
    Then nothing is added to the user's habits or check-ins
    And the user sees a short message that the file is not a habit tracker export

  @planned @uc9 @uc6 @rule11
  Scenario: A habit renamed since the file was made is the same habit
    Given the user has a yes-or-no habit "Read" done on Monday 2 March 2026
    And a file the user downloaded from the habit tracker, holding "Read"
    And the user has since changed the name of "Read" to "Read a book"
    And "Read a book" is done on Tuesday 3 March 2026
    When the user loads the file
    Then the user has one habit, named "Read a book"
    And "Read a book" is done on Monday 2 March 2026 and Tuesday 3 March 2026

  @planned @uc9 @rule11
  Scenario: A file downloaded from another account adds its habits once
    Given the user has a yes-or-no habit "Read"
    And a file another account downloaded from the habit tracker, holding a yes-or-no habit "Swim" done on Monday 2 March 2026
    When the user loads the file
    Then the user has the habits "Read" and "Swim"
    And "Swim" is done on Monday 2 March 2026
    When the user loads the same file again
    Then the user has one habit named "Swim"

  @planned @uc9 @uc7 @rule8 @rule11
  Scenario: An import past three active habits brings the offer to pay, and a user who does not pay chooses which three stay active
    Given the user has the active habits "Read", "Walk" and "Water"
    And a file another account downloaded from the habit tracker, holding the habits "Swim" and "Piano", each with check-ins
    When the user loads the file
    Then the offer to pay appears
    When the user does not pay
    Then the user is shown a list of "Read", "Walk", "Water", "Swim" and "Piano" to choose which three stay active
    When the user chooses "Read", "Walk" and "Swim"
    Then the list of today's habits shows "Read", "Walk" and "Swim"
    And "Water" and "Piano" are in the list of archived habits
    And nothing is lost: "Water", "Swim" and "Piano" keep their check-ins
