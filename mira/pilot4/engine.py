"""Spawn one private loopback llama.cpp process per checkpoint, no external inference."""
import http.client
import json
import os
import secrets
import socket
import subprocess
import time
from contextlib import contextmanager

from mira.pilot2.assets import check, runtime
from .tasks import C

DEVICE = "Vulkan1"
OPTIONS = ["--offline", "--host", "127.0.0.1", "--no-webui", "--no-slots",
           "--no-mmproj", "--jinja", "--no-context-shift", "--no-cache-prompt",
           "-np",str(C["slots"]),"-c",str(2048*C["slots"]),"--device",DEVICE,"-ngl","99","--log-disable"]


@contextmanager
def server(m,path,cpu=False):
    args = list(OPTIONS)
    if cpu:
        args[args.index(DEVICE)] = "none"
        args[args.index("99")] = "0"
        args.extend(["-t","4"])
    check(path,m["sha256"])
    exe = runtime()
    dev = subprocess.check_output([exe,"--list-devices"],stderr=subprocess.STDOUT,text=True)
    if not any(DEVICE+":" in line and "RTX 4050" in line for line in dev.splitlines()):
        raise RuntimeError("Expected Vulkan device not present")
    with socket.socket() as sock:
        sock.bind(("127.0.0.1",0))
        port = sock.getsockname()[1]
    auth = secrets.token_hex(24)
    env = {k:v for k,v in os.environ.items() if not k.startswith(("LLAMA_","GGML_","HF_"))}
    env["LLAMA_API_KEY"] = auth
    proc = subprocess.Popen([exe,"-m",path,"--port",str(port),*args],
                            cwd=exe.parent, env=env, stdin=subprocess.DEVNULL,
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                            creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))

    def request(endpoint, payload=None):
        if proc.poll() is not None:
            raise RuntimeError(f"Local engine exited with {proc.returncode}")
        connection = http.client.HTTPConnection("127.0.0.1",port,timeout=120)
        try:
            connection.request("POST" if payload is not None else "GET", "/"+endpoint,
                               json.dumps(payload) if payload is not None else None,
                               {"Content-Type":"application/json","Authorization":"Bearer "+auth})
            response = connection.getresponse()
            body = response.read()
            if response.status==503 and endpoint=="health":
                return None
            if response.status != 200:
                raise RuntimeError(f"{endpoint} failed: HTTP {response.status}")
            return json.loads(body)
        finally:
            connection.close()

    try:
        for _ in range(240):
            try:
                if request("health"):
                    break
            except ConnectionRefusedError:
                pass
            time.sleep(.25)
        else:
            raise TimeoutError("Local model failed to start")
        props = request("props")
        if not props.get("chat_template") or props.get("model_path") != str(path):
            raise ValueError("Unconfirmed template or model")
        yield request, props
    finally:
        if proc.poll() is None:
            proc.terminate()
            proc.wait(timeout=15)
