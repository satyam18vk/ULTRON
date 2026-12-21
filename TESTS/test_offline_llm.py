import os
import sys
import tempfile
import types
import unittest
from importlib.machinery import ModuleSpec
from pathlib import Path
from unittest.mock import patch

from AI.offline_llm import OfflineLLM


class OfflineLLMTests(unittest.TestCase):
    def test_only_model_file_environment_variable_is_used(self):
        with tempfile.TemporaryDirectory() as directory:
            model_file = str(Path(directory) / "model.gguf")
            with patch.dict(
                os.environ,
                {"ULTRON_OFFLINE_MODEL_FILE": model_file},
                clear=True,
            ):
                offline = OfflineLLM()

            self.assertEqual(offline.model_path, Path(model_file))

    def test_only_model_path_environment_variable_is_used(self):
        with tempfile.TemporaryDirectory() as directory:
            model_path = str(Path(directory) / "model.gguf")
            with patch.dict(
                os.environ,
                {"ULTRON_OFFLINE_MODEL_PATH": model_path},
                clear=True,
            ):
                offline = OfflineLLM()

            self.assertEqual(offline.model_path, Path(model_path))

    def test_neither_environment_variable_leaves_path_unset(self):
        with patch.dict(os.environ, {}, clear=True):
            offline = OfflineLLM()

        self.assertIsNone(offline.model_path)
        self.assertFalse(offline.is_available())

    def test_invalid_model_path_is_unavailable(self):
        with tempfile.TemporaryDirectory() as directory:
            offline = OfflineLLM(
                model_path=str(Path(directory) / "missing.gguf")
            )

            self.assertFalse(offline.is_available())
            self.assertFalse(offline.load())
            self.assertIsNotNone(offline.last_error)

    def test_gguf_path_status_distinguishes_file_runtime_and_load(self):
        with tempfile.TemporaryDirectory() as directory:
            model_file = Path(directory) / "model.gguf"
            model_file.write_bytes(b"test fixture, not a real model")
            fake_runtime = types.ModuleType("llama_cpp")
            fake_runtime.Llama = lambda **options: object()

            offline = OfflineLLM(model_path=str(model_file))
            with patch.dict(sys.modules, {"llama_cpp": fake_runtime}):
                with patch(
                    "AI.offline_llm.importlib.util.find_spec",
                    return_value=ModuleSpec("llama_cpp", loader=None),
                ):
                    before_load = offline.get_status()
                    loaded = offline.load()
                    after_load = offline.get_status()

            self.assertTrue(before_load["model_file_found"])
            self.assertTrue(before_load["runtime_installed"])
            self.assertFalse(before_load["model_loaded"])
            self.assertFalse(before_load["operational"])
            self.assertTrue(loaded)
            self.assertTrue(after_load["model_loaded"])
            self.assertTrue(after_load["operational"])
