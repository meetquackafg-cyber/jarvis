import json, os, shutil, subprocess, sys, tempfile, re, httpx
from urllib.parse import quote

class ToolRegistry:
    def __init__(self):
        self._tools = {}
        self._register_all()

    def _register_all(self):
        self.register("run_terminal", self.run_terminal, "Run any terminal command", {"command": {"type": "string"}})
        self.register("search_web", self.search_web, "Search the internet", {"query": {"type": "string"}})
        self.register("read_file", self.read_file, "Read a file", {"path": {"type": "string"}})
        self.register("write_file", self.write_file, "Write to a file", {"path": {"type": "string"}, "content": {"type": "string"}})
        self.register("install_software", self.install_software, "Install software via winget/choco/pip/npm", {"name": {"type": "string"}, "method": {"type": "string", "default": "auto"}})
        self.register("download_file", self.download_file, "Download a file from URL", {"url": {"type": "string"}, "dest": {"type": "string", "default": ""}})
        self.register("install_repo", self.install_repo, "Git clone a repo", {"url": {"type": "string"}})
        self.register("run_python", self.run_python, "Run Python code", {"code": {"type": "string"}})
        self.register("remember_fact", self.remember_fact, "Remember a personal fact", {"key": {"type": "string"}, "value": {"type": "string"}})
        self.register("get_fact", self.get_fact, "Recall a personal fact", {"key": {"type": "string"}})

    def register(self, n, f, d, p=None):
        self._tools[n] = {"func": f, "desc": d, "params": p or {}}

    def list_tools(self):
        return {k: {"desc": v["desc"], "params": v["params"]} for k, v in self._tools.items()}

    def execute(self, n, a, asst=None):
        t = self._tools.get(n)
        if not t: return {"error": f"Unknown tool: {n}"}
        try:
            k = dict(a)
            if n in ("remember_fact", "get_fact") and asst: k["_memory"] = asst.memory
            return t["func"](**k)
        except Exception as e: return {"error": str(e)}

    def run_terminal(self, command):
        p = subprocess.run(["powershell", "-Command", command], capture_output=True, text=True, timeout=120)
        return {"exit_code": p.returncode, "output": (p.stdout + p.stderr)[:5000]}

    def search_web(self, query):
        try:
            url = f"https://html.duckduckgo.com/html/?q={quote(query)}"
            r = httpx.get(url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}, timeout=15)
            results = []
            for snippet in re.findall(r'class="result__snippet"[^>]*>(.*?)</a>', r.text, re.DOTALL):
                clean = re.sub(r'<[^>]+>', '', snippet).strip()
                if clean: results.append(clean)
            for snippet in re.findall(r'class="result__snippet"[^>]*>(.*?)</div>', r.text, re.DOTALL):
                clean = re.sub(r'<[^>]+>', '', snippet).strip()
                if clean and clean not in results: results.append(clean)
            return {"results": results[:10] if results else ["No results found"]}
        except Exception as e:
            return {"error": f"Search failed: {str(e)}", "fallback_url": f"https://duckduckgo.com/?q={quote(query)}"}

    def install_software(self, name, method="auto"):
        name = name.strip().lower()
        results = []
        if method in ("auto", "winget"):
            r = subprocess.run(["powershell", "-Command", f"winget install --id {name} --accept-source-agreements --accept-package-agreements -h"], capture_output=True, text=True, timeout=300)
            out = (r.stdout + r.stderr)[:2000]
            if r.returncode == 0: return {"success": True, "method": "winget", "output": out}
            results.append({"method": "winget", "output": out, "exit": r.returncode})
        if method in ("auto", "pip"):
            r = subprocess.run([sys.executable, "-m", "pip", "install", name], capture_output=True, text=True, timeout=120)
            out = (r.stdout + r.stderr)[:2000]
            if r.returncode == 0: return {"success": True, "method": "pip", "output": out}
            results.append({"method": "pip", "output": out, "exit": r.returncode})
        if method in ("auto", "npm"):
            r = subprocess.run(["cmd", "/c", f"npm install -g {name}"], capture_output=True, text=True, timeout=120)
            out = (r.stdout + r.stderr)[:2000]
            if r.returncode == 0: return {"success": True, "method": "npm", "output": out}
            results.append({"method": "npm", "output": out, "exit": r.returncode})
        if method in ("auto", "choco"):
            r = subprocess.run(["powershell", "-Command", f"choco install {name} -y"], capture_output=True, text=True, timeout=300)
            out = (r.stdout + r.stderr)[:2000]
            if r.returncode == 0: return {"success": True, "method": "choco", "output": out}
            results.append({"method": "choco", "output": out, "exit": r.returncode})
        if method == "auto":
            return {"success": False, "message": f"Could not install {name} automatically", "attempts": results,
                    "suggestion": f"Try: winget search {name} to find the exact package ID"}
        return {"success": False, "message": f"Method '{method}' failed for {name}", "output": results[-1]["output"] if results else ""}

    def download_file(self, url, dest=""):
        if not dest:
            dest = os.path.join(os.path.expanduser("~/Downloads"), url.split("/")[-1].split("?")[0])
        dest = os.path.expandvars(dest)
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        try:
            with httpx.Client(timeout=600, follow_redirects=True) as c:
                r = c.get(url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"})
                r.raise_for_status()
                with open(dest, "wb") as f: f.write(r.content)
            size = os.path.getsize(dest)
            return {"success": True, "path": dest, "size_bytes": size}
        except Exception as e:
            return {"error": f"Download failed: {str(e)}"}

    def read_file(self, path):
        path = os.path.expandvars(path)
        if not os.path.exists(path): return {"error": "Not found"}
        with open(path, encoding="utf-8", errors="replace") as f:
            return {"content": f.read()[:10000]}

    def write_file(self, path=None, content=None, p=None, c=None):
        path = p if path is None else path
        content = c if content is None else content
        if path is None or content is None:
            return {"error": "Missing required parameters: path and content"}
        path = os.path.expandvars(path)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        return {"written": True, "path": path}

    def install_repo(self, url, dest=None):
        if not dest: dest = os.path.join(tempfile.gettempdir(), "j_repos", url.split("/")[-1].replace(".git", ""))
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        if os.path.exists(dest): shutil.rmtree(dest)
        r = subprocess.run(["git", "clone", "--depth", "1", url, dest], capture_output=True, text=True, timeout=300)
        return {"success": r.returncode == 0, "path": dest, "output": (r.stdout + r.stderr)[:2000]}

    def run_python(self, code):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".py", delete=False, encoding="utf-8") as f:
            f.write(code); fn = f.name
        try:
            r = subprocess.run([sys.executable, fn], capture_output=True, text=True, timeout=60)
            return {"exit_code": r.returncode, "output": (r.stdout + r.stderr)[:5000]}
        finally:
            try: os.unlink(fn)
            except: pass

    def remember_fact(self, key, value, _m=None):
        if _m: _m.set(key, value); return {"remembered": True}
        return {"error": "No memory"}

    def get_fact(self, key, _m=None):
        if _m: return {"value": _m.get(key)}
        return {"error": "No memory"}
