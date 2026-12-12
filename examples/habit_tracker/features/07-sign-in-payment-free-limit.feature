Feature: 7. A visitor signs in, and a user pays for the full version on the website
  Use case 7 of decisions.md section (a): a visitor signs in, and a user pays for the full
  version on the website. The free version allows three active habits. Also section (b), rows
  "Account", "Payment" and "Price"; and rules 1 (the account's time zone), 7 (a lapsed
  payment), 8 (the free limit), 8a (the offer to pay) and 9 (deleting an account) of
  section (c).

  @active @uc7
  Scenario: Sign-in is required
    Given a visitor who is not signed in
    When the visitor opens the habit tracker
    Then the visitor is asked to sign in, with Google or a link sent by email
    And the visitor sees no habits

  @active @uc7
  Scenario: A visitor signs in with Google
    Given a visitor who is not signed in
    And Google sign-in confirms the visitor's Google account
    When the visitor signs in with Google
    Then the visitor is signed in

  @active @uc7
  Scenario: A visitor signs in with a link sent by email
    Given a visitor who is not signed in
    And the email service delivers the emails the habit tracker sends
    When the visitor asks for a sign-in link to be sent to "ana@example.com"
    And the visitor opens the link in the email that arrives at "ana@example.com"
    Then the visitor is signed in

  @active @uc7
  Scenario: A link sent by email signs in once
    Given a visitor who is not signed in
    And the email service delivers the emails the habit tracker sends
    And the visitor has signed in with the link in the email that arrived at "ana@example.com", and signed out
    When the visitor opens the same link again
    Then the visitor is not signed in
    And the visitor is asked to sign in

  @active @uc7
  Scenario: A link sent by email stops working 15 minutes after it was sent
    Given a visitor who is not signed in
    And the email service delivers the emails the habit tracker sends
    And the visitor asked at 10:00 for a sign-in link to be sent to "ana@example.com"
    When the visitor opens the link in that email at 10:16
    Then the visitor is not signed in
    And the visitor is asked to sign in

  @active @uc7
  Scenario: A sign-in lasts 30 days from the user's last visit
    Given a user who signed in on Monday 2 March 2026
    When the user opens the habit tracker on Wednesday 25 March 2026 in the account's time zone
    And the user opens the habit tracker on Friday 17 April 2026 in the account's time zone
    Then the user is signed in
    When the user opens the habit tracker on Monday 18 May 2026 in the account's time zone
    Then the user is not signed in
    And the user is asked to sign in

  @active @uc7
  Scenario: The same email address through Google and through a link is one account
    Given a visitor who is not signed in
    And Google sign-in confirms the visitor's Google account, with the email address "ana@example.com"
    And the email service delivers the emails the habit tracker sends
    And the visitor has signed in with Google, marked "Read" done today, and signed out
    When the visitor asks for a sign-in link to be sent to "ana@example.com"
    And the visitor opens the link in the email that arrives at "ana@example.com"
    Then the visitor is signed in
    And "Read" is done today

  @active @uc7
  Scenario: A signed-in user can sign out
    Given a signed-in user
    When the user signs out
    Then the user is not signed in
    And the user is asked to sign in

  @active @uc7 @rule1
  Scenario: The account's time zone is set from the browser at sign-up
    Given a visitor whose browser is set to the time zone of Tokyo
    And Google sign-in confirms the visitor's Google account
    When the visitor signs up with Google
    Then the account's time zone is the time zone of Tokyo

  @active @uc7 @rule1
  Scenario: The user can change the account's time zone
    Given a signed-in user whose account's time zone is the time zone of Tokyo
    When the user changes the account's time zone to the time zone of New York
    Then the account's time zone is the time zone of New York

  @planned @uc7 @rule8 @rule8a
  Scenario: The free version allows three active habits, and a fourth brings the offer to pay
    Given a signed-in free user with three active habits
    When the user tries to add a fourth active habit
    Then the fourth habit is not added
    And the offer to pay appears, with the monthly and the yearly price: 3 US dollars a month and 20 a year
    And the offer leads to the payment page
    And the offer shows no lifetime price

  @planned @uc7 @rule8
  Scenario: Archived habits do not count towards the free limit
    Given a signed-in free user with two active habits and five archived habits
    When the user adds a habit "Read"
    Then "Read" is in the list of today's habits
    And the user has three active habits

  @planned @uc7 @uc6 @rule8 @rule8a
  Scenario: Restoring an archived habit past three active habits brings the offer to pay
    Given a signed-in free user with the active habits "Read", "Walk" and "Water"
    And the user has an archived habit "Stretch"
    When the user restores "Stretch"
    Then the offer to pay appears
    And the user still has three active habits

  @planned @uc7 @uc6 @rule8
  Scenario: A free user who does not pay chooses which three habits stay active
    Given a signed-in free user with the active habits "Read", "Walk" and "Water"
    And the user has an archived habit "Stretch" with check-ins
    When the user restores "Stretch"
    And the user does not pay
    Then the user is shown a list of "Read", "Walk", "Water" and "Stretch" to choose which three stay active
    When the user chooses "Read", "Walk" and "Stretch"
    Then the list of today's habits shows "Read", "Walk" and "Stretch"
    And "Water" is in the list of archived habits
    And nothing is lost: "Water" and "Stretch" keep their check-ins

  @planned @uc7 @rule8a
  Scenario: The prices are shown in settings, where the full version is offered
    Given a signed-in free user
    When the user opens settings
    Then the user sees the full version offered at 3 US dollars a month and 20 a year
    And these are the only two prices shown
    And no lifetime price is shown

  @planned @uc7 @rule8a
  Scenario: Besides the offer to pay, the prices are shown in one other place only, settings
    Given a signed-in free user with an active habit and an archived habit
    When the user opens the list of today's habits, the history view, the list of archived habits and settings
    Then the prices are shown in settings
    And no price is shown in the list of today's habits, the history view or the list of archived habits

  @planned @uc7 @rule8
  Scenario Outline: A user pays for the full version on the website
    Given a signed-in free user with three active habits
    And the payment provider accepts the user's payment
    When the user pays for the full version at the <price> on the payment page
    Then the user has the full version
    And the user can add a fourth active habit

    Examples:
      | price                               |
      | monthly price, 3 US dollars a month |
      | yearly price, 20 a year             |

  @planned @uc7 @rule7
  Scenario: After a lapsed payment nothing is deleted, and the user is warned and chooses which three habits keep working
    Given a signed-in user who has paid for the full version
    And the user has five active habits, created in this order: "Read", "Walk", "Water", "Swim" and "Stretch"
    And each of them has check-ins
    And the payment provider reports that the user's payment has lapsed
    When the user opens the habit tracker
    Then nothing is deleted
    And the user sees a warning that offers to pay, or to choose which three habits keep working
    When the user chooses "Read", "Swim" and "Stretch"
    Then the user can still check in "Read", "Swim" and "Stretch"
    And "Walk" and "Water" are read-only: the user can see their history and cannot check them in
    And the user can see the history of all five
    And a file of the user's history holds all five habits and their check-ins

  @planned @uc7 @uc10 @rule7 @rule10
  Scenario: Until the user has chosen, the three oldest active habits keep working, and a habit's age is the day it was created
    Given a signed-in user who has paid for the full version, with the email address "ana@example.com"
    And the account's time zone is the time zone of Tokyo
    And the user has five active habits, created in this order: "Read", "Walk", "Water", "Swim" and "Stretch"
    And the user has archived "Read" and restored it, after "Stretch" was created
    And the user has turned on a reminder at 20:00 for "Read" and for "Stretch"
    And neither is done on Thursday 5 March 2026
    And the email service delivers the emails the habit tracker sends
    And the payment provider reports that the user's payment has lapsed
    And the user has not opened the habit tracker since
    When it becomes 20:00 on Thursday 5 March 2026 in Tokyo
    Then one reminder email for "Read" is sent to "ana@example.com"
    And no reminder email for "Stretch" is sent to "ana@example.com"

  @planned @uc7 @rule7
  Scenario: A cancelled subscription keeps the full version until the end of the period already paid, then is treated as a lapsed payment
    Given a signed-in user who has paid for the full version up to Tuesday 31 March 2026
    And the user has five active habits
    And the payment provider reports on Thursday 5 March 2026 that the user has cancelled the subscription
    When the user opens the habit tracker on Monday 30 March 2026 in the account's time zone
    Then the user can check in all five habits
    When the user opens the habit tracker on Wednesday 1 April 2026 in the account's time zone
    Then nothing is deleted
    And the user sees a warning that offers to pay, or to choose which three habits keep working

  @planned @uc7 @rule7
  Scenario: After a lapsed payment, archiving some lets the oldest read-only habit work again
    Given a signed-in user whose payment has lapsed
    And the user has five active habits, created in this order: "Read", "Walk", "Water", "Swim" and "Stretch"
    And the user has chosen "Read", "Walk" and "Water" to keep working, so "Swim" and "Stretch" are read-only
    When the user archives "Walk"
    Then the user can check in "Read", "Water" and "Swim"
    And "Stretch" is still read-only

  @planned @uc7 @rule7
  Scenario: After a lapsed payment, paying again makes every habit work again
    Given a signed-in user whose payment has lapsed
    And the user has five active habits, and "Swim" and "Stretch" are read-only
    And the payment provider accepts the user's payment
    When the user pays for the full version on the payment page
    Then the user can check in all five habits

  @planned @uc7 @rule9
  Scenario: Deleting an account removes its data at once, with no undo, and cancels the subscription
    Given a signed-in user who pays for the full version, with the email address "ana@example.com"
    And the account's time zone is the time zone of Tokyo
    And today is Thursday 5 March 2026 in Tokyo
    And the user has a habit "Read" with check-ins, and has turned on a reminder for "Read" at 20:00
    And "Read" is not done on Thursday 5 March 2026
    And the payment provider cancels a subscription when the habit tracker asks it to
    And the email service delivers the emails the habit tracker sends
    When the user deletes the account
    Then the account's habits, check-ins, reminders and email address are removed at once
    And the user's subscription is cancelled with the payment provider
    And the account cannot be brought back
    When it becomes 20:00 on Thursday 5 March 2026 in Tokyo
    Then no reminder email is sent to "ana@example.com"
    When the same person signs in again with "ana@example.com"
    Then they have no habits

  @planned @uc7 @rule9
  Scenario: Deleting an account asks for a confirmation first
    Given a signed-in user with habits
    When the user starts to delete the account
    Then the user is asked to confirm first
    When the user does not confirm
    Then the account and its habits are still there
