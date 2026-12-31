import unittest


class DeliberateFailureTest(unittest.TestCase):
    def test_this_fails_on_purpose(self):
        self.fail("shows that a failing test turns the checks red")
