import os, subprocess, threading, queue

class AudioPipeline:
    def __init__(self):
        self._queue = queue.Queue()
        self._speaking = False
        self._audio_level = 0.0
        self._check_deps()
        t = threading.Thread(target=self._worker, daemon=True)
        t.start()

    def _check_deps(self):
        self._pyttsx3 = False
        self._sr = False
        try: import pyttsx3; self._pyttsx3 = True
        except: pass
        try: import speech_recognition; self._sr = True
        except: pass

    @property
    def audio_level(self): return self._audio_level
    @property
    def is_speaking(self): return self._speaking

    def speak(self, text):
        self._queue.put(text)
        return {"speaking": text[:50]}

    def listen(self, timeout=5):
        if not self._sr: return {"text": "", "error": "speech_recognition not installed"}
        import speech_recognition as sr
        r = sr.Recognizer()
        try:
            with sr.Microphone() as source:
                r.adjust_for_ambient_noise(source, 0.5)
                audio = r.listen(source, timeout=timeout, phrase_time_limit=10)
            return {"text": r.recognize_google(audio)}
        except Exception as e: return {"text": "", "error": str(e)}

    def _worker(self):
        try:
            import pyttsx3
            engine = pyttsx3.init()
            engine.setProperty("rate", 180)
            voices = engine.getProperty("voices")
            for v in voices:
                if "david" in v.name.lower(): engine.setProperty("voice", v.id); break
            tts_avail = True
        except: tts_avail = False

        while True:
            text = self._queue.get()
            if text is None: break
            self._speaking = True
            try:
                if tts_avail:
                    import pyttsx3
                    engine = pyttsx3.init()
                    engine.say(text); engine.runAndWait()
                else:
                    ps = 'Add-Type -AssemblyName System.Speech; $s=New-Object System.Speech.Synthesis.SpeechSynthesizer; $s.Speak("'+text+'");'
                    subprocess.run(["powershell", "-Command", ps], timeout=120)
            except: pass
            self._speaking = False
            self._queue.task_done()

    def get_status(self):
        return {"speaking": self._speaking, "pyttsx3": self._pyttsx3, "sr": self._sr}
