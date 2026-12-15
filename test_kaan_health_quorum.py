import unittest
from kaan_health_quorum_bridge import eval_health_quorum

class TestKaanHealthQuorum(unittest.TestCase):
    def test_quorum_voting(self):
        full = eval_health_quorum(137, 650, 55)
        self.assertEqual(full.votes, 3)
        self.assertTrue(full.quorum_met)
        two = eval_health_quorum(137, 139, 55)
        self.assertEqual(two.votes, 2)
        self.assertTrue(two.quorum_met)
        one = eval_health_quorum(137, 139, 10)
        self.assertEqual(one.votes, 1)
        self.assertFalse(one.quorum_met)
        zero = eval_health_quorum(413, 139, 10)
        self.assertEqual(zero.votes, 0)
        self.assertFalse(zero.quorum_met)

if __name__ == "__main__":
    unittest.main()
