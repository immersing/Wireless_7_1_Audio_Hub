import sys
import json
import urllib.request
import urllib.error

BRIDGE_URL = "http://127.0.0.1:49620"

def get_health():
    req = urllib.request.Request(f"{BRIDGE_URL}/health")
    with urllib.request.urlopen(req) as resp:
        return json.loads(resp.read().decode('utf-8'))

def get_windows():
    req = urllib.request.Request(f"{BRIDGE_URL}/eda-windows")
    with urllib.request.urlopen(req) as resp:
        return json.loads(resp.read().decode('utf-8'))

def execute(code: str, timeout: float = 60):
    data = json.dumps({"code": code}).encode('utf-8')
    req = urllib.request.Request(
        f"{BRIDGE_URL}/execute",
        data=data,
        headers={"Content-Type": "application/json"}
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode('utf-8'))
    except urllib.error.HTTPError as e:
        err_body = e.read().decode('utf-8')
        raise RuntimeError(f"HTTP {e.code}: {err_body}") from e


if __name__ == "__main__":
    if len(sys.argv) > 1:
        cmd = sys.argv[1]
        if cmd == "health":
            print(json.dumps(get_health(), indent=2, ensure_ascii=False))
        elif cmd == "windows":
            print(json.dumps(get_windows(), indent=2, ensure_ascii=False))
        elif cmd == "exec":
            code = sys.argv[2] if len(sys.argv) > 2 else sys.stdin.read()
            res = execute(code)
            print(json.dumps(res, indent=2, ensure_ascii=False))
        else:
            code = " ".join(sys.argv[1:])
            res = execute(code)
            print(json.dumps(res, indent=2, ensure_ascii=False))
    else:
        print(json.dumps(get_health(), indent=2, ensure_ascii=False))
