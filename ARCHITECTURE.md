# ULTRON Architecture

This document describes the planned modular architecture of the **ULTRON AI Brain**. All modules currently exist as documented structural placeholders for Part 1.

## High-Level Architecture

```text
[ Android App / CLI / Avatar / ESP32 ]
                  │
                  ▼
            [ INTERFACE ]
                  │
                  ▼
[ INTEGRATION (SystemManager, EventBus, Startup/Shutdown, Health) ]
   ├──► [ SECURITY ]      (Normal / Owner / Secret Mode, PIN & Privacy)
   ├──► [ CONNECTIVITY ]  (ONLINE Cloud / OFFLINE Local Modes)
   ├──► [ VOICE ]         (English & Hindi STT / TTS / Wake Word)
   ├──► [ AI ]            (Router, Online/Offline LLMs, Reasoning)
   ├──► [ PERSONALITY ]   (Identity: Satyam & Virat, English & Hindi)
   ├──► [ MEMORY ]        (Short/Long-Term, Search, Edit, Archive, Privacy)
   ├──► [ KNOWLEDGE ]     (Docs, Chunking, Embeddings, Vector Store)
   └──► [ TOOLS ]         (Modular Tools + Approval Manager)
                  │
                  ▼
      [ COMMON ] & [ STORAGE ]
```

## Module Responsibilities

### 1. `AI/` — AI Engine
- `online_llm.py` / `offline_llm.py`: Cloud model client (`ONLINE`) and local preinstalled model runtime (`OFFLINE`).
- `ai_router.py` & `model_manager.py`: Selects active backend based on connectivity and manages model lifecycles.
- `prompt_builder.py`, `context_manager.py`, `token_manager.py`: Assembles prompts within model token budgets.
- `conversation_engine.py`, `reasoning_engine.py`, `response_handler.py`, `error_handler.py`: Handles turn orchestration, reasoning workflows, response formatting, and error recovery.

### 2. `PERSONALITY/` — Identity & Bilingual Persona
- `identity.py`: Establishes ULTRON's core identity with **Satyam** and **Virat** recognized as equal creators.
- `personality.py`, `behaviour.py`, `communication_style.py`, `response_style.py`: Defines traits, behavioural boundaries, and tone.
- `language_manager.py`, `greeting_manager.py`, `personality_loader.py`: Supports **English** and **Hindi** interaction and loads persona profiles.

### 3. `MEMORY/` — Personal Memory System
- `memory_manager.py`: Coordinates all personal memory operations.
- `short_term_memory.py` & `long_term_memory.py`: Separates session working memory from persistent memory.
- `memory_search.py`, `memory_retrieval.py`, `memory_classifier.py`, `memory_summarizer.py`: Organizes, classifies, summarizes, and retrieves relevant memories.
- `memory_editor.py`, `memory_deletion.py`, `memory_archive.py`, `memory_privacy.py`: Supports editing, deleting, archiving, and strict privacy filtering (never storing spoken PINs).

### 4. `KNOWLEDGE/` — Isolated Document Knowledge Base
- `knowledge_manager.py` & `knowledge_guard.py`: Manages document knowledge while keeping it strictly separate from personal memory.
- `document_reader.py`, `document_processor.py`, `text_chunker.py`: Extracts and chunks document content.
- `embedding_manager.py`, `vector_store.py`, `retrieval_engine.py`, `source_tracker.py`, `knowledge_updater.py`: Handles indexing, semantic retrieval, provenance, and incremental updates.

### 5. `TOOLS/` — Modular Guarded Capabilities
- `tool_manager.py`, `tool_selector.py`, `tool_executor.py`: Discovers, selects, and runs modular tools.
- `approval_manager.py`: Enforces explicit confirmation for sensitive actions.
- Built-in planned tools: `calculator.py`, `web_search.py`, `date_time.py`, `file_reader.py`, `unit_converter.py`, `task_manager.py`.

### 6. `SECURITY/` — Modes, Verification & Privacy
- `mode_manager.py`: Enforces three access modes: **Normal Mode**, **Owner Mode**, and **Secret Mode**.
- `authentication.py` & `pin_manager.py`: Enforces second-step verification for Secret Mode (reserved for **Satyam**). Wake phrases alone never authenticate access, and spoken PINs are never written to logs or conversation memory.
- `permission_manager.py`, `session_manager.py`, `memory_access.py`, `privacy_manager.py`, `audit_logger.py`, `security_settings.py`, `security_manager.py`: Controls permissions, timeouts, redaction, and safe auditing.

### 7. `CONNECTIVITY/` — Dual-Mode Network Management
- `connectivity_manager.py`, `mode_switcher.py`, `connectivity_status.py`: Manages the two connectivity modes (`ONLINE` cloud LLM vs. `OFFLINE` preinstalled local LLM), with automatic switching planned for a later phase.
- `internet_detector.py`, `connection_monitor.py`, `network_manager.py`, `retry_manager.py`, `sync_manager.py`, `cloud_provider_manager.py`, `offline_runtime_manager.py`: Monitors network readiness and manages provider/runtime health.

### 8. `VOICE/` — English & Hindi Voice Pipeline
- `voice_manager.py`, `wake_word.py`, `voice_activity_detector.py`, `speech_queue.py`: Coordinates listening and speech output (wake word only wakes listening, never authenticates).
- `speech_to_text.py`, `text_to_speech.py`, `voice_language.py`, `voice_command_processor.py`, `voice_settings.py`: Supports English and Hindi speech recognition and synthesis.
- `audio_manager.py`, `microphone_manager.py`, `speaker_manager.py`: Hardware audio stream abstractions.

### 9. `INTERFACE/` — App, Avatar & Hardware Bridges
- `interface_manager.py`, `chat_controller.py`, `command_interface.py`, `status_manager.py`, `settings_manager.py`, `notification_manager.py`, `event_manager.py`: Core interface controllers.
- `api_server.py`: Companion API layer for the future Android application.
- `avatar_controller.py`: Drives the animated avatar state.
- `esp32_interface.py`: Communicates with the separate ESP32 hardware controller.

### 10. `INTEGRATION/`, `COMMON/`, `STORAGE/`, `TESTS/`
- `INTEGRATION/`: Coordinates module loading, dependency resolution, event bus, health checks, config validation, startup, and shutdown.
- `COMMON/`: Shared constants, redacted logger, exceptions, validators, data models, time helpers, and file helpers.
- `STORAGE/`: Local runtime folders (`models`, `memory`, `conversations`, `knowledge`, `archives`, `settings`, `logs`, `voice`).
- `TESTS/`: Unit and integration test modules.
