import unittest
from PERSONALITY.identity import get_identity
class PersonalityTests(unittest.TestCase):
 def test_equal_creators(self): self.assertEqual(get_identity()["creators"],("Satyam","Virat"))
