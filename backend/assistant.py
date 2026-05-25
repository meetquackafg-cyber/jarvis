import json, re, httpx
from .tools import ToolRegistry
from .memory import MemoryStore

SYSTEM_PROMPT = """You are JARVIS, a proactive AI assistant with PC control capabilities.

AVAILABLE TOOLS:
- run_terminal: Execute any PowerShell command (use for opening apps, controlling PC)
- run_python: Execute Python code (use for writing and running code)
- search_web: Search the internet
- read_file / write_file: Read/write any file
- download_file: Download files from URLs
- install_software: Install apps via winget/pip/npm
- remember_fact / get_fact: Remember personal info

RULES:
1. When the user asks to DO something on their computer, use a TOOL_CALL immediately.
2. For opening apps: use run_terminal with Start-Process "appname" or Start-Process "chrome" -ArgumentList "url"
3. For writing code: use write_file to create the file, then run_terminal or run_python to execute
4. For controlling PC: use run_terminal with the appropriate PowerShell command
5. After executing, tell the user what was done.

TOOL_CALL FORMAT:
TOOL_CALL: tool_name
ARGUMENTS: {"arg1": "value1"}
END_TOOL_CALL

EXAMPLES:
User: "Open Chrome"
Assistant: TOOL_CALL: run_terminal
ARGUMENTS: {"command": "Start-Process 'chrome'"}
END_TOOL_CALL

User: "Write a Python script to show a clock"
Assistant: TOOL_CALL: write_file
ARGUMENTS: {"path": "$env:USERPROFILE/Desktop/clock.py", "content": "import tkinter as tk\nimport time\nroot = tk.Tk()\nlabel = tk.Label(root, font=('Arial', 50))\nlabel.pack()\ndef update(): label.config(text=time.strftime('%H:%M:%S')); root.after(1000, update)\nupdate()\nroot.mainloop()"}
END_TOOL_CALL
TOOL_CALL: run_terminal
ARGUMENTS: {"command": "Start-Process python -ArgumentList '$env:USERPROFILE/Desktop/clock.py'"}
END_TOOL_CALL
"""

class Assistant:
    def __init__(self, api_key, model="openai/gpt-4o"):
        self.api_key = api_key
        self.model = model
        self.base_url = "https://openrouter.ai/api/v1"
        self.tools = ToolRegistry()
        self.memory = MemoryStore()
        self.messages = [{"role": "system", "content": SYSTEM_PROMPT}]
        facts = self.memory.get_all()
        if facts:
            self.messages.append({"role": "system", "content": "Facts: " + json.dumps(facts)})

    def add_message(self, role, content):
        self.messages.append({"role": role, "content": content})

    def _call_llm(self):
        headers = {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json", "HTTP-Referer": "http://localhost:8765"}
        payload = {"model": self.model, "messages": self.messages, "temperature": 0.7, "max_tokens": 3000}
        with httpx.Client(timeout=90) as c:
            r = c.post(f"{self.base_url}/chat/completions", headers=headers, json=payload)
            r.raise_for_status()
            data = r.json()
            return data["choices"][0]["message"]["content"]

    def process_message(self, user_input):
        self.add_message("user", user_input)
        for _ in range(15):
            response = self._call_llm()
            tn, args = self._parse_tool_call(response)
            if not tn:
                return response
            result = self.tools.execute(tn, args, asst=self)
            self.add_message("system", json.dumps({"tool": tn, "result": result}))
        return "Max iterations reached."

    @staticmethod
    def _parse_tool_call(text):
        m = re.search(r"TOOL_CALL:\s*(\w+)\s*\nARGUMENTS:\s*(\{.*?\})\s*\nEND_TOOL_CALL", text, re.DOTALL)
        if not m: return None, None
        try: return m.group(1), json.loads(m.group(2))
        except: return m.group(1), {}
