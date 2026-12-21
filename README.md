# ULTRON — Modular AI Assistant Foundation

This is a clean, independent project copy based on the uploaded ULTRON folder structure.
It preserves the original package names and existing working modules, and fills the previously
unfinished SECURITY, KNOWLEDGE, VOICE, INTERFACE, INTEGRATION, startup, and test modules.

## Current verified state

- Python modules compile successfully.
- Package modules import successfully in the build environment.
- Automated test suite: 15 tests passed.
- SECURITY has hashed PIN verification, deny-by-default permissions, Normal/Owner/Secret mode controls,
  redaction, expiring in-memory sessions, and a memory authorization facade.
- Secret Mode is disabled by default. A wake phrase alone never authenticates.
- Knowledge indexing is a lightweight local lexical baseline, not a neural vector database.
- Voice, API, and ESP32 modules are adapter boundaries; they do not activate hardware/network services automatically.
- The application can start its CLI, but meaningful AI responses require a configured online provider or compatible local model.

## Creators and identity

ULTRON recognizes Satyam and Virat as equal creators.

## Modes

- `ONLINE`: cloud model path; requires provider configuration.
- `OFFLINE`: local model path; requires a compatible model and runtime.
- `AUTO`: AI routing policy, not a third connectivity mode.
- Access modes: `Normal`, `Owner`, and `Secret`. Secret mode is disabled by default.

PINs, API keys, passwords, and other credentials must never be pasted into chat transcripts, logs, or committed files.
The PIN manager stores only a salted scrypt verifier when its exported verifier is deliberately saved by the application.

## Folder layout

The original package structure is retained: `AI`, `PERSONALITY`, `MEMORY`, `KNOWLEDGE`, `TOOLS`,
`SECURITY`, `CONNECTIVITY`, `VOICE`, `INTERFACE`, `INTEGRATION`, `COMMON`, `PLATFORM`, `STORAGE`, and `TESTS`.

## Setup on Windows

1. Install a supported Python 3 version.
2. Open this folder in VS Code.
3. In a terminal, run:

   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   python -m pip install -r requirements.txt
   python -m pytest -q TESTS
   python main.py
   ```

If PowerShell blocks activation, run `python -m pip` commands using `.venv\Scripts\python.exe` directly.

## Important limitations

This is a functional software foundation, not a finished autonomous AI product. It does not include a trained LLM,
an offline model file, a cloud API key, Android APK packaging, ESP32 firmware, physical voice drivers, or a hologram renderer.
Those are separate integration stages and must be configured and tested on the target devices.
