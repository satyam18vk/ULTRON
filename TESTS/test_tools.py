import unittest
from TOOLS.calculator import calculate
class ToolsTests(unittest.TestCase):
 def test_calculator(self): self.assertEqual(calculate("2+3"),5)
