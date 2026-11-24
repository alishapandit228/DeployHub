"""Run with CADDY_BIN set. Exercise live Caddy using a private loopback test listener."""
import json
import os
import socket
import subprocess
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from types import SimpleNamespace

import httpx
import pytest
from worker.tasks import route


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(str(self.server.server_port).encode())


def free_port():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1",0))
        return sock.getsockname()[1]


@pytest.mark.skipif(not os.getenv("CADDY_BIN"),reason="requires Caddy")
def test_switch_and_remove_real_caddy_route(tmp_path):
    admin,public=free_port(),free_port()
    cfg=json.loads(Path("infrastructure/caddy.json").read_text())
    cfg["admin"]["listen"]=f"127.0.0.1:{admin}"
    cfg["apps"]["http"]["servers"]["main"]["listen"]=[f"127.0.0.1:{public}"]
    cfg["apps"]["http"]["servers"]["main"]["automatic_https"]={"disable":True}
    path=tmp_path/"caddy.json"
    path.write_text(json.dumps(cfg))
    servers=[ThreadingHTTPServer(("127.0.0.1",0),Handler) for _ in range(2)]
    for server in servers:
        threading.Thread(target=server.serve_forever,daemon=True).start()
    proc=subprocess.Popen([os.environ["CADDY_BIN"],"run","--config",str(path)],env={**os.environ,"XDG_CONFIG_HOME":str(tmp_path),"XDG_DATA_HOME":str(tmp_path)})
    class Admin(httpx.HTTPTransport):
        def handle_request(self,request):
            request.url=request.url.copy_with(host="127.0.0.1",port=admin)
            request.headers["Host"]=f"127.0.0.1:{admin}"
            return super().handle_request(request)
    try:
        with httpx.Client(trust_env=False) as client:
            for _ in range(50):
                try:
                    if client.get(f"http://127.0.0.1:{admin}/config/").is_success:
                        break
                except httpx.ConnectError:
                    time.sleep(.1)
            p=SimpleNamespace(id=1,slug="my-app")
            url=f"http://127.0.0.1:{public}/"
            for server in servers:
                host=route(None,p,"127.0.0.1",server.server_port,transport=Admin())
                assert client.get(url,headers={"Host":host}).text==str(server.server_port)
            route(None,p,"",0,remove=True,transport=Admin())
            assert client.get(url,headers={"Host":host}).text!=str(servers[-1].server_port)
    finally:
        proc.terminate()
        proc.wait(timeout=10)
        for server in servers:
            server.shutdown()
            server.server_close()
