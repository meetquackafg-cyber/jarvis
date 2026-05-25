import asyncio, json, os, sys, time, threading
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import uvicorn
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pathlib import Path
from .assistant import Assistant
from .audio import AudioPipeline

app = FastAPI(title="JARVIS")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

assistant = None
audio = None
start = time.time()

# Root directory (parent of backend/)
ROOT_DIR = Path(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

@app.on_event("startup")
async def startup():
    global assistant, audio
    api_key = os.environ.get("OPENROUTER_API_KEY", "")
    if not api_key:
        p = ROOT_DIR / "config.json"
        if os.path.exists(p):
            import json; c = json.load(open(p)); api_key = c.get("openrouter_api_key", "")
    assistant = Assistant(api_key=api_key)
    audio = AudioPipeline()
    frontend = ROOT_DIR / "frontend"
    if frontend.exists():
        app.mount("/", StaticFiles(directory=str(frontend), html=True), name="frontend")

@app.get("/api/status")
async def get_status():
    return {"status": "online", "speaking": audio.is_speaking if audio else False, "uptime": round(time.time() - start, 1)}

@app.post("/api/speak")
async def api_speak(data: dict):
    if audio: audio.speak(data.get("text", ""))
    return {"status": "ok"}

@app.post("/api/message")
async def handle_message(data: dict):
    if not assistant: return {"response": "Not ready"}
    return {"response": assistant.process_message(data.get("message", ""))}

@app.websocket("/ws")
async def ws(ws: WebSocket):
    await ws.accept()
    await ws.send_json({"type": "status", "message": "Connected to JARVIS"})
    stop = threading.Event()

    async def stream_levels():
        while not stop.is_set():
            try:
                lvl = audio.audio_level if audio else 0.0
                spk = audio.is_speaking if audio else False
                await ws.send_json({"type": "audio_level", "level": lvl, "speaking": spk})
                await asyncio.sleep(0.05)
            except: break

    task = asyncio.create_task(stream_levels())
    try:
        while True:
            data = await ws.receive_json()
            t = data.get("type", "")
            if t == "message":
                text = data.get("text", "")
                if text.strip():
                    resp = assistant.process_message(text)
                    await ws.send_json({"type": "response", "text": resp})
                    if audio: audio.speak(resp)
            elif t == "voice_query":
                if audio:
                    r = audio.listen(timeout=data.get("timeout", 10))
                    heard = r.get("text", "")
                    if heard.strip():
                        resp = assistant.process_message(heard)
                        await ws.send_json({"type": "response", "text": resp})
                        if audio: audio.speak(resp)
                    else:
                        await ws.send_json({"type": "response", "text": "Sorry, I did not catch that."})
    except WebSocketDisconnect: pass
    finally: stop.set(); task.cancel()

def run(host="127.0.0.1", port=8765):
    print(f"JARVIS: http://{host}:{port}")
    uvicorn.run(app, host=host, port=port, log_level="info")

if __name__ == "__main__":
    run()
