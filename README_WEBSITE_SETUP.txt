ULTRON LOCAL WEBSITE — DROP-IN STARTER

This adds a browser interface around your existing AI/conversation_engine.py.
It does not replace main.py or edit your existing AI modules.

INSTALL (from the ULTRON project root, in Windows Terminal):
  python -m pip install fastapi uvicorn

COPY:
  1. Copy web_server.py into the same folder as main.py.
  2. Copy the WEB folder into the same folder as main.py.

RUN (from the ULTRON project root):
  python -m uvicorn web_server:app --host 127.0.0.1 --port 8000

OPEN:
  http://127.0.0.1:8000

IMPORTANT:
- Keep the terminal open while using the website.
- Stop the server with Ctrl+C.
- This first test binds only to your own computer. Phone/Wi-Fi access can be
  enabled after the local version works and appropriate network safeguards are set.
- The website keeps conversation context in the existing ConversationEngine
  memory for the current server process. A browser session ID is stored in
  sessionStorage; it is not a permanent login or secure owner authentication.
- The current uploaded ai_router.py selects Gemini using GEMINI_API_KEY from
  the process environment. It does not read the Android ~/.ultron_key file.
  This website does not change that provider configuration.
- requirements.txt in your uploaded project lists google-genai and pytest,
  but not FastAPI/Uvicorn. Install the two packages above in the same Python
  environment used to run ULTRON.
