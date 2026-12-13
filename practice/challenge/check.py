"""Run in this directory using Python 3.10+."""
import sys
import unittest
if sys.argv[1:] == ["--answer"]:
    import answer as solution
elif sys.argv[1:]:
    raise SystemExit("Usage: python check.py [--answer]")
else:
    import work as solution


class Clock:
    def __init__(self, *replies):
        self.time = 500
        self.replies = iter(replies)
        self.calls = []

    def now(self):
        return self.time

    def fetch(self, node, limit):
        self.calls.append((node, limit))
        delay, status, value = next(self.replies, (1, 503, None))
        self.time += min(delay, limit)
        if delay > limit:
            raise TimeoutError()
        return status, value


class Budget(unittest.TestCase):
    def request(self, clock, limit=100):
        return solution.lookup(clock.fetch, clock.now, limit)

    def test_second_gets_only_remaining_budget(self):
        c = Clock((80, 503, None), (35, 200, 6))
        self.assertEqual(self.request(c), (503, None))
        self.assertEqual(c.calls, [("A", 100), ("B", 20)])
        self.assertEqual(c.now(), 600)

    def test_failover_can_work(self):
        c = Clock((20, 503, None), (15, 200, 9))
        self.assertEqual(self.request(c), (200, 9))
        self.assertEqual(c.calls, [("A", 100), ("B", 80)])

    def test_business_results_end_attempts(self):
        for result in [(200, 0), (404, None)]:
            with self.subTest(result=result):
                c = Clock((10, *result), (10, 200, 1))
                self.assertEqual(self.request(c), result)
                self.assertEqual(c.calls, [("A", 100)])

    def test_timeout_consumes_budget(self):
        c = Clock((120, 200, 4), (5, 200, 2))
        self.assertEqual(self.request(c), (503, None))
        self.assertEqual(c.calls, [("A", 100)])

    def test_no_budget(self):
        c = Clock()
        self.assertEqual(self.request(c, 0), (503, None))
        self.assertEqual(c.calls, [])


if __name__ == "__main__":
    unittest.main(argv=[sys.argv[0]], verbosity=2)
