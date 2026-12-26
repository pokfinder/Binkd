import unittest
from budget import RequestBudget
class BudgetTests(unittest.TestCase):
    def test_limits(self):
        t=[0]
        b=RequestBudget(2,3,lambda:t[0])
        self.assertTrue(b.reserve())
        self.assertTrue(b.reserve())
        self.assertFalse(b.reserve())
        t[0]=60
        self.assertTrue(b.reserve())
        t[0]=120
        self.assertFalse(b.reserve())
