import os
import unittest
import urllib.error
from unittest.mock import patch

from AI.ai_router import AIRouter
from AI.online_llm import OnlineLLM


class FakeOnlineClient:
 def __init__(self, configured=True, error=None, response="online response"):
  self.configured=configured
  self.error=error
  self.response=response
  self.calls=0

 def is_configured(self):
  return self.configured

 def generate(self, messages, temperature, max_tokens):
  self.calls += 1
  if self.error:
   raise self.error
  return self.response


class FakeOfflineClient:
 def __init__(self, available=True, response="offline response"):
  self.available=available
  self.response=response
  self.calls=0

 def is_available(self):
  return self.available

 def get_status(self):
  return {
   "model_file_found": self.available,
   "runtime_installed": False,
   "model_loaded": False,
   "operational": False,
  }

 def generate(self, messages, temperature, max_tokens):
  self.calls += 1
  return self.response


class AIEngineTests(unittest.TestCase):
 def test_router_rejects_manual_mode_selection(self):
  for forced_mode in ("ONLINE", "OFFLINE", "AUTO"):
   with self.subTest(mode=forced_mode):
    with self.assertRaisesRegex(ValueError, "Manual mode selection is disabled"):
     AIRouter(mode=forced_mode, connectivity_check=lambda: True)

 def test_environment_modes_cannot_override_connectivity(self):
  cases = (
   ({"ULTRON_CONNECTIVITY_MODE": "OFFLINE"}, True, "ONLINE"),
   ({"ULTRON_AI_MODE": "OFFLINE"}, True, "ONLINE"),
   ({"ULTRON_CONNECTIVITY_MODE": "ONLINE"}, False, "OFFLINE"),
   ({"ULTRON_AI_MODE": "ONLINE"}, False, "OFFLINE"),
  )

  for environment, connected, expected_mode in cases:
   with self.subTest(environment=environment):
    with patch.dict(os.environ, environment):
     router=AIRouter(connectivity_check=lambda: connected)
    self.assertEqual(router.mode, expected_mode)

 def test_manual_set_mode_is_rejected(self):
  router=AIRouter(connectivity_check=lambda: True)

  with self.assertRaisesRegex(ValueError, "Manual mode selection is disabled"):
   router.set_mode("OFFLINE")

  self.assertEqual(router.mode, "ONLINE")

 def test_router_selects_online_when_internet_is_available(self):
  router=AIRouter(connectivity_check=lambda: True)
  self.assertEqual(router.mode,"ONLINE")

 def test_router_selects_offline_when_internet_is_unavailable(self):
  router=AIRouter(connectivity_check=lambda: False)
  self.assertEqual(router.mode,"OFFLINE")

 def test_connectivity_check_network_error_selects_offline(self):
  def check_connection():
   raise urllib.error.URLError("network unavailable")

  offline=FakeOfflineClient()
  router=AIRouter(
   online_client=FakeOnlineClient(),
   offline_client=offline,
   connectivity_check=check_connection,
  )

  self.assertEqual(router.mode, "OFFLINE")
  self.assertEqual(router.generate([{"role":"user","content":"hello"}]),"offline response")
  self.assertEqual(router.mode, "OFFLINE")
  self.assertEqual(offline.calls, 1)

 def test_router_refreshes_connectivity_after_initialization(self):
  connectivity=iter((True, False))
  online=FakeOnlineClient()
  offline=FakeOfflineClient()
  router=AIRouter(
   online_client=online,
   offline_client=offline,
   connectivity_check=lambda: next(connectivity),
  )

  self.assertEqual(router.mode,"ONLINE")
  self.assertEqual(router.generate([{"role":"user","content":"hello"}]),"offline response")
  self.assertEqual(router.mode,"OFFLINE")
  self.assertEqual(online.calls,0)
  self.assertEqual(offline.calls,1)

 def test_router_rejects_missing_online_configuration(self):
  router=AIRouter(
   online_client=FakeOnlineClient(configured=False),
   offline_client=FakeOfflineClient(),
   connectivity_check=lambda: True,
  )

  with self.assertRaisesRegex(RuntimeError, "online AI is not configured"):
   router.generate([{"role":"user","content":"hello"}])

 def test_router_rejects_missing_offline_model(self):
  router=AIRouter(
   online_client=FakeOnlineClient(),
   offline_client=FakeOfflineClient(available=False),
   connectivity_check=lambda: False,
  )

  with self.assertRaisesRegex(RuntimeError, "no local model is available"):
   router.generate([{"role":"user","content":"hello"}])

 def test_online_request_failure_does_not_fall_back_offline(self):
  connectivity=iter((True, True))
  online=OnlineLLM(
   base_url="https://example.invalid",
   api_key="test-key",
   model="test-model",
  )
  offline=FakeOfflineClient()
  router=AIRouter(
   online_client=online,
   offline_client=offline,
   connectivity_check=lambda: next(connectivity),
  )

  with patch(
   "AI.online_llm.urllib.request.urlopen",
   side_effect=urllib.error.URLError("network unavailable"),
  ):
   with self.assertRaisesRegex(RuntimeError, "Could not connect"):
    router.generate([{"role":"user","content":"hello"}])

  self.assertEqual(router.mode,"OFFLINE")
  self.assertEqual(offline.calls,0)
  self.assertEqual(router.last_provider,"none")

 def test_empty_provider_response_is_not_reported_as_success(self):
  router=AIRouter(
   online_client=FakeOnlineClient(response=" "),
   offline_client=FakeOfflineClient(),
   connectivity_check=lambda: True,
  )

  with self.assertRaisesRegex(RuntimeError, "empty or invalid response"):
   router.generate([{"role":"user","content":"hello"}])

  self.assertEqual(router.last_provider, "none")

 def test_status_does_not_call_a_model_file_operational(self):
  router=AIRouter(
   online_client=FakeOnlineClient(),
   offline_client=FakeOfflineClient(available=True),
   connectivity_check=lambda: False,
  )

  status=router.get_status()

  self.assertTrue(status["offline_model_file_found"])
  self.assertFalse(status["offline_model_loaded"])
  self.assertFalse(status["offline_operational"])
  self.assertFalse(status["offline_available"])
