# ULTRON Planned Features Checklist

> **Note:** All features below are **planned**. Part 1 covers the creation of the complete project folder and file structure only.

## 1. AI Engine (`AI/`)
- [ ] Online cloud LLM client (`ONLINE` mode)
- [ ] Offline preinstalled local LLM runtime (`OFFLINE` mode)
- [ ] AI router and model lifecycle management
- [ ] Prompt builder with context, personality, memory, and knowledge injection
- [ ] Conversation engine, context windowing, and token budget management
- [ ] Multi-step reasoning workflow and structured response/error handling

## 2. Personality (`PERSONALITY/`)
- [ ] Core identity recognizing Satyam and Virat as equal creators
- [ ] Configurable personality traits, behaviour rules, and communication/response styles
- [ ] Bilingual English and Hindi language management and greetings
- [ ] Persistent personality profile loader

## 3. Memory (`MEMORY/`)
- [ ] Short-term session working memory
- [ ] Long-term persistent personal memory
- [ ] Memory classification and summarization
- [ ] Memory search and context-aware retrieval
- [ ] Memory editing, deletion, and archiving
- [ ] Memory privacy guard (never storing spoken PINs or secrets)

## 4. Knowledge (`KNOWLEDGE/`)
- [ ] Strict isolation between external knowledge and personal memory
- [ ] Document reading and text processing
- [ ] Text chunking and embedding generation
- [ ] Local vector store and semantic retrieval with source tracking
- [ ] Incremental knowledge updates and boundary guard

## 5. Tools (`TOOLS/`)
- [ ] Modular tool registry, selector, and executor
- [ ] Approval manager requiring confirmation for sensitive actions
- [ ] Planned tools: calculator, web search, date/time, file reader, unit converter, task manager

## 6. Security (`SECURITY/`)
- [ ] Three access modes: Normal Mode, Owner Mode, and Secret Mode
- [ ] Secret Mode restricted to Satyam with mandatory second verification step
- [ ] Non-authenticating wake phrase enforcement
- [ ] Spoken PIN privacy protection (never logged or stored in conversation memory)
- [ ] Session timeouts, permission checks, memory access control, and redacted audit logging

## 7. Connectivity (`CONNECTIVITY/`)
- [ ] Dual connectivity mode state (`ONLINE` / `OFFLINE`)
- [ ] Internet detection and ongoing connection monitoring
- [ ] Manual and automatic mode switching (automatic switching planned)
- [ ] Cloud provider health checks, offline runtime checks, retry policies, and sync manager

## 8. Voice (`VOICE/`)
- [ ] Wake word detection (trigger listening only, never authentication)
- [ ] English and Hindi Speech-to-Text (STT)
- [ ] English and Hindi Text-to-Speech (TTS)
- [ ] Audio, microphone, speaker, VAD, and priority speech queue management

## 9. Interface (`INTERFACE/`)
- [ ] Text chat controller and command interface
- [ ] Status, settings, notifications, and event broadcasting
- [ ] API server bridge for future Android application
- [ ] Animated avatar controller
- [ ] ESP32 hardware controller communication bridge

## 10. Integration & Testing (`INTEGRATION/`, `TESTS/`)
- [ ] Deterministic startup and graceful shutdown managers
- [ ] Module loader, dependency manager, configuration validator, and health monitor
- [ ] Internal event bus
- [ ] Comprehensive unit and integration test suites
