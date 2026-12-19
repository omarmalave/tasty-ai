import unittest

from verify_trace import verify_trace


class OfflineTrace(unittest.TestCase):
    def test_reject_unaccounted_usage(self):
        turns = [dict(turn=i, actions=[dict(kind="chat", status="ok", spans=[])],
                      unknownCharges=0, tokens=0, usd=0) for i in range(1, 6)]
        turns[2]["actions"][0]["spans"] = [dict(replay=False, found=0)]
        verify_trace(turns, False)
        turns[4]["usd"] = .017
        with self.assertRaises(AssertionError):
            verify_trace(turns, False)

    def test_incomplete_session(self):
        with self.assertRaises(AssertionError):
            verify_trace([], False)
