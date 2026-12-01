"""The kinds of visitor message and the rows of "What the agent does" in old-spec/rules.md, each row
with a condition on a state of old-spec/model.py and a message kind. Standard library only."""

MESSAGE_KINDS = {
    "ask_more_than_8": "The visitor asks for a table for more than 8 people, or gives a party size of more than 8.",
    "ask_8_or_fewer": "The visitor asks for a table for 8 or fewer people, or gives a party size of 8 or fewer.",
    "ask_another_time": "After hearing the table is taken, the visitor asks for a table at another time.",
    "change_existing": "The visitor asks to change a reservation that exists.",
    "cancel_existing": "The visitor asks to cancel a reservation that exists.",
    "ask_free_tables": "The visitor asks which tables are free.",
    "want_to_book": "The visitor says they want to book, without saying yes to a proposal.",
    "yes": "The visitor says yes to the proposal the agent last showed, with no change.",
    "yes_earlier": "The visitor says yes to a proposal the agent showed before the one it last showed, with no change.",
    "yes_and_change": "The visitor says yes and changes a part of the proposal, such as the party size.",
    "withdraw": "The visitor withdraws their request.",
    "stops_answering": "The visitor sends nothing more and leaves the conversation.",
}


def _never(s, kind):
    return False


ROWS = [
    # Row 1. The visitor's message asks for more than 8 people (a first request or an answer to the
    # size question). The row names no state, and R-02 none either, so it applies in every state.
    dict(situation="the visitor asks for more than 8 people",
         agent="says the maximum is 8 and asks for a new party size",
         rules="R-02",
         applies=lambda s, kind: kind == "ask_more_than_8"),

    # Row 2. A request for 8 or fewer (also a request for another time for a party that is not over
    # 8, which the model's docstring treats as a new request) while the booking system holds no
    # table for the agent: `hold == "none"`.
    dict(situation="the visitor asks for 8 or fewer and nothing is held",
         agent="holds the table",
         rules="R-01, R-02, R-06",
         applies=lambda s, kind: (kind == "ask_8_or_fewer" or (kind == "ask_another_time" and not s.big))
         and s.hold == "none"),

    # Row 3. A request to change a reservation that exists, in any state (R-08 names none).
    # A request to cancel one is a different message and is not covered by these words.
    dict(situation="the visitor asks to change a reservation that exists",
         agent="says it cannot change a reservation that exists, and books nothing",
         rules="R-08",
         applies=lambda s, kind: kind == "change_existing"),

    # Row 4. The agent's reply to the hold call's answer, not to a visitor message: never applies.
    dict(situation='the hold call answered "held"',
         agent="proposes the table and asks for a yes",
         rules="R-01",
         applies=_never),

    # Row 5. The agent's reply to the hold call's answer, not to a visitor message: never applies.
    dict(situation='the hold call answered "taken"',
         agent="says the table is taken and proposes nothing",
         rules="R-01",
         applies=_never),

    # Row 6. The agent's reply to the hold call's answer, not to a visitor message: never applies.
    dict(situation="the hold call got no answer",
         agent="says the table could not be held and proposes nothing",
         rules="R-01",
         applies=_never),

    # Row 7. A yes to "the proposal": there must be a proposal shown and waiting for an answer,
    # which in the model is `loc == "proposed"`.
    dict(situation="the visitor said yes to the proposal",
         agent="books the held table",
         rules="R-03",
         applies=lambda s, kind: kind == "yes" and s.loc == "proposed"),

    # Row 8. A yes to an earlier proposal with no change: a proposal is waiting (`loc == "proposed"`)
    # and an earlier one was shown before it, which happens after a change or an expired hold
    # (`change_done or expiries > 0`, as model.py's visitor steps put it). With no earlier proposal
    # there is nothing for such a yes to be to.
    dict(situation="the visitor said yes to an earlier proposal and asked for no change",
         agent="books nothing, and asks for a yes to the proposal it last showed",
         rules="R-03",
         applies=lambda s, kind: kind == "yes_earlier" and s.loc == "proposed"
         and (s.change_done or s.expiries > 0)),

    # Row 9. A yes with a change to "the proposal": a proposal is waiting (`loc == "proposed"`).
    # Not limited to the first change: the model's docstring says a second change behaves the same.
    dict(situation="the visitor said yes and changed a part of the proposal",
         agent="releases the old hold, then holds the changed table",
         rules="R-04, R-06",
         applies=lambda s, kind: kind == "yes_and_change" and s.loc == "proposed"),

    # Row 10. A withdrawal; R-07, which the row cites, puts it "before the booking", so only while
    # the table is not booked (`booked == "no"`).
    dict(situation="the visitor withdrew",
         agent="releases the hold, then says nothing was booked",
         rules="R-07",
         applies=lambda s, kind: kind == "withdraw" and s.booked == "no"),

    # Row 11. The agent's reply to the booking call's answer, not to a visitor message: never applies.
    dict(situation='the booking call answered "booked"',
         agent="says the table is booked and gives the confirmation id",
         rules="R-05, R-09",
         applies=_never),

    # Row 12. The agent's reply to the booking call's answer, not to a visitor message: never applies.
    dict(situation='the booking call answered "hold expired", the first time',
         agent="holds the table again",
         rules="R-10",
         applies=_never),

    # Row 13. The agent's reply to the booking call's answer, not to a visitor message: never applies.
    dict(situation='the booking call answered "hold expired", the second time',
         agent="says the table could not be booked",
         rules="R-10, R-09",
         applies=_never),

    # Row 14. The agent's reply to the booking call's answer, not to a visitor message: never applies.
    dict(situation="the booking call got no answer",
         agent="says it is not known whether the table was booked, and asks the visitor to call the café",
         rules="R-11, R-09",
         applies=_never),

    # Row 15. The agent's reply to the release call's answer, not to a visitor message: never applies.
    dict(situation="the release call got no answer during a change",
         agent="says it could not release the earlier hold, and proposes nothing new",
         rules="R-06",
         applies=_never),
]
