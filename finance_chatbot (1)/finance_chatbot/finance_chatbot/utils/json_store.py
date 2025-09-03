import json
import threading

_LOCKS = {}

def _get_lock(path):
    """ Ensure a per-file lock for atomicity """
    if path not in _LOCKS:
        _LOCKS[path] = threading.Lock()
    return _LOCKS[path]

def load_json(path):
    lock = _get_lock(path)
    with lock:
        try:
            with open(path, 'r') as f:
                return json.load(f)
        except:
            return {}

def save_json(path, data):
    lock = _get_lock(path)
    with lock:
        with open(path, 'w') as f:
            json.dump(data, f, indent=2)
