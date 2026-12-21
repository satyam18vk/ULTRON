# Failed Tests

No automated test failures were observed.

## Unresolved limitations

- Real online AI connectivity: NOT TESTED/BLOCKED because no valid provider configuration or API key was supplied.
- Local GGUF inference: NOT TESTED/BLOCKED because a configured llama-cpp runtime and valid local model were not confirmed.
- Hardware voice and ESP32 integration: NOT TESTED because physical hardware was not available to the audit environment.
 - Strict routing implementation: FIXED and locally tested with mocked connectivity.
 - Requirements.txt literal `\n`: FIXED and formatting verified.

## Confirmed defect corrected

- `main.py` and `INTERFACE/chat_controller.py` called a nonexistent `ConversationEngine.respond()` method.
- Corrected to call `ConversationEngine.send_message()`.
- The mocked chat path passed after the correction.

## Stage 4 re-verification

No failures in the 27-test clean suite:

- `verify_project.py` equivalent: 27 passed in 0.95s.
- `pytest -v` equivalent: 27 passed in 0.63s.
- unittest discovery: 27 tests passed.

The first unfiltered pytest run collected three extra tests from the preserved historical test backup (30 passed). The backup was renamed with a `.backup` suffix; the clean rerun collected and passed 27 tests.

## Remaining verification limitations

- The requested `.venv\Scripts\python.exe` invocations were not possible because the executable is absent. Equivalent runs used system Python 3.14.6 and a temporary pytest 9.2.0 installation outside the project.
- Real offline inference remains unverified: no genuine `.gguf` model or `llama-cpp-python` runtime was available. The GGUF-path/load test uses a placeholder file and mocked runtime.
- Real online service behavior remains unverified; request failure was mocked without making a network/API request.
- No paid API request, large model download, or `.venv` modification was made.