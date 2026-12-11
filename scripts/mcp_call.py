"""直连 Blender MCP 插件（127.0.0.1:9876）的本地调用助手。
用法:
  python mcp_call.py execute_code code.py
  python mcp_call.py get_scene_info
  python mcp_call.py list_scene_items '{"verbose": true}'
"""
import socket, json, sys, time

def call(cmd_type, params, timeout=120):
    s = socket.create_connection(("127.0.0.1", 9876), timeout=timeout)
    s.sendall(json.dumps({"type": cmd_type, "params": params}).encode("utf-8"))
    buf = b""
    s.settimeout(6)
    while True:
        try:
            chunk = s.recv(65536)
            if not chunk:
                break
            buf += chunk
            try:
                json.loads(buf.decode("utf-8"))
                break
            except Exception:
                continue
        except socket.timeout:
            break
    s.close()
    return json.loads(buf.decode("utf-8"))

if __name__ == "__main__":
    t = sys.argv[1]
    if t == "execute_code":
        code = open(sys.argv[2], encoding="utf-8").read()
        res = call(t, {"code": code})
    elif len(sys.argv) > 2:
        res = call(t, json.loads(sys.argv[2]))
    else:
        res = call(t, {})
    out = json.dumps(res, ensure_ascii=False, indent=2)
    print(out[:8000])
