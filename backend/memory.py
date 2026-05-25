import json, os

class MemoryStore:
    def __init__(self, path=None):
        if path is None:
            path = os.path.join(os.path.expanduser("~/Desktop/jarvis"), "memory.json")
        self.path = path
        self._data = self._load()

    def _load(self):
        if os.path.exists(self.path):
            try:
                with open(self.path) as f:
                    return json.load(f)
            except:
                return {}
        return {}

    def _save(self):
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        with open(self.path, "w") as f:
            json.dump(self._data, f, indent=2)

    def get(self, key):
        return self._data.get(key)

    def set(self, key, value):
        self._data[key] = value
        self._save()

    def get_all(self):
        return dict(self._data)

    def delete(self, key):
        self._data.pop(key, None)
        self._save()
