# Test History

## 2026-12-10

- Project structure and `.venv` existence verified.
- `TESTS/` confirmed present.
- Command: `.venv\Scripts\python.exe verify_project.py`
- Result: `15 passed in 0.43s`
- Confirmed defect: `main.py` and `INTERFACE/chat_controller.py` called nonexistent `ConversationEngine.respond()`.
- Created backups before modification.
- Applied the smallest interface correction to call `send_message()`.
- Reran verification: `15 passed in 0.43s`
- Reran mocked AI functional checks: `AI_FUNCTIONAL_MOCK_CHECKS=PASS`
- Live online and offline model inference remain blocked by missing external configuration/model resources.

## 2026-12-11 — Stage 4 corrections and re-verification

- Backed up all pre-existing files before editing them under `TESTING_REPORTS\backups\stage4_corrections_20261211_154646\`.
- Fixed `OfflineLLM` to resolve either offline model environment variable independently.
- Added distinct model-file, runtime-installed, model-loaded, and operational status; the router now reports operational only after a successful load.
- Updated auto-selected routing to recheck connectivity before each request while retaining only ONLINE/OFFLINE modes. An ONLINE request failure raises an error and does not fall back.
- Added focused offline environment/load-status and routing/configuration/network-failure tests.
- System Python test results: `verify_project.py` equivalent: `27 passed in 0.95s`; `pytest -v` equivalent: `27 passed in 0.63s`; unittest discovery: 27 tests passed.
- The requested `.venv\Scripts\python.exe` commands were unavailable because the interpreter does not exist in this workspace. Pytest 9.2.0 was used from a temporary target directory; `.venv` was not created or modified.
- A first root-level pytest run collected a historical backup test file (30 instead of 27); the backup was retained as `.py.backup`, and the clean rerun collected 27 tests.
- No genuine GGUF file or llama-cpp runtime was available. No live AI inference, paid API request, or model download was performed.