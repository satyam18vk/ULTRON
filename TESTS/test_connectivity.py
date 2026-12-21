import unittest
from CONNECTIVITY.connectivity_status import ConnectivityStatus
class ConnectivityTests(unittest.TestCase):
 def test_status_initializes(self): self.assertIsNotNone(ConnectivityStatus())
