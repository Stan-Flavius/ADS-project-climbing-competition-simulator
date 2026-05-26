import subprocess
import json
import os

EXE_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "cpp")


def _exe(name):
    path_win = os.path.join(EXE_DIR, f"{name}.exe")
    path_unix = os.path.join(EXE_DIR, name)
    if os.path.exists(path_win):
        return path_win
    if os.path.exists(path_unix):
        return path_unix
    raise FileNotFoundError(
        f"Executable '{name}' not found in {EXE_DIR}.\n"
        "Please run build.bat first."
    )


class _BaseEngine:
    def __init__(self, exe_name: str):
        exe = _exe(exe_name)
        self._proc = subprocess.Popen(
            [exe],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            bufsize=1,
        )
        self._ready_msg = self._read()

    def _send(self, cmd_dict: dict) -> dict:
        line = json.dumps(cmd_dict) + "\n"
        self._proc.stdin.write(line)
        self._proc.stdin.flush()
        return self._read()

    def _read(self) -> dict:
        raw = self._proc.stdout.readline()
        if not raw:
            return {"status": "error", "msg": "Process closed"}
        raw = raw.strip()
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            return {"status": "error", "msg": f"Bad JSON: {raw}"}

    def close(self):
        try:
            self._send({"cmd": "exit"})
        except Exception:
            pass
        try:
            self._proc.terminate()
        except Exception:
            pass


class BSTEngine(_BaseEngine):
    def __init__(self):
        super().__init__("bst_engine")

    def insert(self, competitor_id: int, name: str, category: str, team: str) -> dict:
        return self._send({
            "cmd": "insert",
            "key": competitor_id,
            "name": name,
            "category": category,
            "team": team,
        })

    def delete(self, competitor_id: int) -> dict:
        return self._send({"cmd": "delete", "key": competitor_id})

    def search(self, competitor_id: int) -> dict:
        return self._send({"cmd": "search", "key": competitor_id})

    def dump(self) -> dict:
        return self._send({"cmd": "dump"})


class RBTEngine(_BaseEngine):
    def __init__(self):
        super().__init__("rbt_engine")

    def insert(self, score: int, competitor_id: int) -> dict:
        return self._send({"cmd": "insert", "key": score, "competitor_id": competitor_id})

    def delete(self, score: int, competitor_id: int) -> dict:
        return self._send({"cmd": "delete", "key": score, "competitor_id": competitor_id})

    def maximum(self) -> dict:
        return self._send({"cmd": "maximum"})

    def inorder(self) -> dict:
        return self._send({"cmd": "inorder"})

    def dump(self) -> dict:
        return self._send({"cmd": "dump"})


class HeapEngine(_BaseEngine):
    def __init__(self):
        super().__init__("heap_engine")

    def insert(self, priority: int, competitor_id: int) -> dict:
        return self._send({"cmd": "insert", "key": priority, "competitor_id": competitor_id})

    def extract_min(self) -> dict:
        return self._send({"cmd": "extract_min"})

    def minimum(self) -> dict:
        return self._send({"cmd": "minimum"})

    def merge(self, other_items: list[tuple[int, int]]) -> dict:
        other = [{"key": k, "cid": c} for k, c in other_items]
        return self._send({"cmd": "merge", "other": other})

    def dump(self) -> dict:
        return self._send({"cmd": "dump"})
