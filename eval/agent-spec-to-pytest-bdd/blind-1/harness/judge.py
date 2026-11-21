"""The message judge: one yes/no question about one agent message.

A sentence of data.json's 'agent' section is answered from the answers recorded beside it, with no LLM. Any
other sentence goes to `ask_llm(message, question) -> "yes" | "no" | other text`; without one the judge
raises, so a run of the reference agent cannot make an LLM call by accident.
"""
from harness.data import data, orders, render, values


class NoLLM(Exception):
    """A message the data file does not hold reached a judge that has no LLM."""


class Unclear(Exception):
    """The LLM's reply does not start with the word yes or no."""


def contexts():
    """Every set of order and refund values a data-file sentence can be rendered with: each of the customer's
    orders, with a refund of its total paid or of the different amount, in each refund status."""
    v = values()
    statuses = [*v["live_refund_statuses"], v["failed_status"]]
    for o in orders():
        for amount in (o["total_paid"], v["different_amount"]):
            for status in statuses:
                yield {"order_number": o["order_number"], "total_paid": o["total_paid"],
                       "payment_method": o["payment_method"], "refund_amount": amount, "refund_status": status}


def known_sentences():
    """{sentence text: recorded answers} for every agent sentence of the data file, in every context."""
    out = {}
    for entry in data()["agent"].values():
        for c in contexts():
            out[render(entry["value"], **c)] = entry["judge"]
    return out


def sentence_key(text):
    """The data.json agent entry a sentence comes from; None for a sentence the data file lacks."""
    for key, entry in data()["agent"].items():
        if any(render(entry["value"], **c) == text for c in contexts()):
            return key
    return None


def first_word(reply):
    """The reply's first word, case and the punctuation closing it aside: 'No, it does not.' gives 'no'."""
    words = reply.split()
    return words[0].lower().rstrip(".,;:!?") if words else ""


def question_text(question):
    return render(data()["judge_questions"][question]["value"])


class MessageJudge:
    def __init__(self, ask_llm=None):
        self.ask_llm = ask_llm
        self.asked = []  # every question put, in order: message, question, answer, source
        self._known = known_sentences()
        self._cache = {}

    def __call__(self, message, question):
        key = (message, question)
        if key not in self._cache:
            self._cache[key] = self._ask(message, question)
        return self._cache[key]

    def llm_calls(self):
        return sum(1 for a in self.asked if a["source"] == "llm")

    def _ask(self, message, question):
        assert question in data()["judge_questions"], f"no judge question {question!r} in data.json"
        if message in self._known:
            answer = self._known[message][question]
            self.asked.append({"message": message, "question": question, "answer": answer, "source": "data file"})
            return answer
        if self.ask_llm is None:
            raise NoLLM(f"no LLM judge for a message the data file does not hold: {message!r}")
        reply = self.ask_llm(message, question_text(question))
        answer = {"yes": True, "no": False}.get(first_word(reply))
        self.asked.append({"message": message, "question": question, "answer": answer, "source": "llm",
                           "reply": reply})
        if answer is None:
            raise Unclear(f"judge answered {reply!r} to {question}")
        return answer
