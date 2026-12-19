import unittest
from unittest.mock import Mock

from agents import run
from evaluate_sessions import SESSIONS, check_session


class ConversationTests(unittest.TestCase):
    def session(self, lang):
        def find(query, *, under, limit, **filters):
            return [dict(id=i, conflict=False, title=f"Chicken {i}", total_minutes=minutes,
                         ingredients=["1 tomato"], directions=["Chop."])
                    for i, minutes in enumerate([15, 14, 12, 10], 1)
                    if not under or minutes < under][:limit]

        replies, history = [], []
        wrong = "es" if lang == "en" else "en"
        for i, message in enumerate(SESSIONS[lang]):
            action = "second" if i == len(SESSIONS[lang])-1 else "search"
            model = Mock(side_effect=[[wrong, action, "dinner"], ["accept"]])
            reply = run(history + [message], find, model)
            replies.append(reply)
            history = reply["history"]
        check_session(lang, replies)
        return replies

    def test_clarification(self):
        reply = run(["Hello"], Mock(), Mock(return_value=["es", "clarify"]))
        result = run(reply["history"] + ["Pasta"], Mock(return_value=[]),
                     Mock(side_effect=[["es", "search", "pasta"], ["stop"]]))
        self.assertEqual(result["language"], "en")

    def test_english(self):
        replies = self.session("en")
        self.assertIn("second", replies[-2]["text"].lower())
        replies[-1]["recipe"] = replies[-2]["cards"][0]
        with self.assertRaisesRegex(ValueError, "Wrong"):
            check_session("en", replies)

    def test_reject_equal_duration_for_faster_request(self):
        replies = self.session("es")
        replies[1]["cards"][0]["total_minutes"] = 15
        with self.assertRaisesRegex(ValueError, "Time"):
            check_session("es", replies)

    def test_spanish(self):
        replies = self.session("es")
        self.assertIn("segunda", replies[-2]["text"].lower())
        replies[2]["cards"][0] = dict(replies[2]["cards"][0], total_minutes=31)
        with self.assertRaisesRegex(ValueError, "Time"):
            check_session("es", replies)
