# Module Status

Status definitions: PASS = executed and successful; FAIL = executed and unsuccessful; NOT TESTED = not executed; BLOCKED = execution prevented by missing dependency, configuration, hardware, or permissions.

## AI

- AI package exports: PASS
- AIRouter: PASS for import, mode validation, status, and mock routing
- AIRouter Stage 3: PASS for strict ONLINE/OFFLINE routing and mock internet selection; live provider routing remains externally blocked
- ConversationEngine: PASS for mocked conversation and session-history flow
- ContextManager: PASS
- PromptBuilder: PASS
- TokenManager: PASS
- ResponseHandler: PASS
- AIErrorHandler: PASS for existing suite/import and code inspection
- ModelManager: PASS for import and code inspection
- OnlineLLM: BLOCKED for live provider testing; unconfigured behavior tested successfully
- OfflineLLM: BLOCKED for llama-cpp/model-backed inference
- ReasoningEngine: NOT TESTED with real model; class imports and integration inspected

## Other packages

- TESTS: PASS, 15 automated tests passed
- CONNECTIVITY: PASS for existing construction/status test; live network behavior BLOCKED
- MEMORY: PASS for guest permanent-memory restriction test
- TOOLS: PASS for calculator test and code inspection
- SECURITY: PASS for PIN, wake phrase, and secret-mode tests
- KNOWLEDGE: PASS for document index/retrieve tests
- VOICE: PASS for language, wake detection, and queue tests
- INTERFACE: FAIL before correction due nonexistent `respond()` call; PASS after correction using mocked chat flow
- INTEGRATION: PASS for existing suite initialization and guest-memory tests
- COMMON: PASS for syntax/import verification
- PERSONALITY: PASS for syntax/import verification
- PLATFORM: PASS for syntax/import verification

## Stage 4 re-verification — 2026-12-11

- AIRouter: PASS for online/offline selection, re-evaluation after connectivity changes, explicit missing-configuration errors, and no offline fallback after an online network failure.
- OfflineLLM environment handling: PASS for MODEL_FILE only, MODEL_PATH only, neither configured, invalid path, and a temporary `.gguf`-suffix fixture.
- Offline status reporting: PASS; model-file found, inference runtime installed, model loaded, and operational state are reported separately. Operational remains false before a successful load.
- Real offline inference: NOT TESTED; no genuine GGUF file or `llama-cpp-python` runtime was available. The load-status test uses a mock runtime and does not prove model inference.
- Automated suite: PASS, 27 tests. The requested `.venv`-based commands were unavailable; equivalent system-Python invocations passed.