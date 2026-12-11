# Aicademy 360 – My First AI Integration Project

## Project files
- `app.py` – FastAPI backend. Receives text/audio and communicates with the AI.
- `voice_chatbot.py` – Streamlit client. Provides a text field, Ask AI button, and microphone recorder.
- `requirements.txt` – Python packages.
- `.env.example` – Example environment settings. Put your real Groq key in a private `.env` file.

## 1. Open the project in VS Code
Open this folder in VS Code and open its terminal.

## 2. Create and activate a virtual environment (recommended)
Windows:
```powershell
py -m venv .venv
.venv\Scripts\activate
```

## 3. Install packages
```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## 4. Add your Groq API key
Make a copy of `.env.example`, name the copy `.env`, and replace the placeholder with your own Groq API key.
Do not share `.env`, upload it to GitHub, or put the key in the Streamlit client.

## 5. Start the FastAPI backend
Open Terminal 1:
```powershell
python -m uvicorn app:app --reload --host 127.0.0.1 --port 8999
```
Open http://127.0.0.1:8999/docs to test the API.
You can also open http://127.0.0.1:8999/health to check the server.

## 6. Start the Streamlit client
Keep Terminal 1 running. Open Terminal 2 in the same folder:
```powershell
python -m streamlit run voice_chatbot.py
```
The client normally opens at http://localhost:8501.

## 7. Test
1. Type a question and click **Ask AI**.
2. Confirm the answer appears in the chat.
3. Record a short voice question and click **Send voice question**.
4. The first microphone request may take longer because faster-whisper downloads its small model.

## How it works
Text: Streamlit client -> POST `/chat` -> FastAPI -> Groq -> JSON reply -> Streamlit.
Voice: Microphone -> Streamlit -> POST `/voice` -> FastAPI -> Whisper transcription -> Groq -> JSON reply -> Streamlit.

## Important
- Run the backend and client in two separate terminals.
- If port 8999 is busy, stop the other server or choose another port and update the client URL.
- Microphone recording works in a modern browser. Allow microphone permission when prompted.
- Internet is needed for Groq and the first Whisper model download.
- This is a local educational project. Do not deploy it publicly without authentication, HTTPS, rate limits, and privacy protections.
