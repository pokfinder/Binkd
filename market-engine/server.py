import os
import json
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

def rpc_health(key):
    if not key:
        return "key_required"
    try:
        from urllib.parse import urlencode
        url = "https://mainnet.helius-rpc.com/?" + urlencode({"api-key": key})
        request = urllib.request.Request(url, data=json.dumps({"jsonrpc":"2.0","id":1,"method":"getHealth"}).encode(), headers={"Content-Type":"application/json"})
        with urllib.request.urlopen(request, timeout=5) as response:
            result = json.load(response)
        return "connected" if result.get("result") == "ok" else "rpc_unavailable"
    except Exception:
        return "rpc_unavailable"

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != "/healthz":
            self.send_error(404)
            return
        body = json.dumps({"service":"binkd-market-engine","status":"ready","key_configured":bool(os.environ.get("HELIUS_API_KEY")),"stream":"not_enabled"}).encode()
        self.send_response(200)
        self.send_header("Content-Type","application/json")
        self.send_header("Cache-Control","no-store")
        self.send_header("Content-Length",str(len(body)))
        self.end_headers()
        self.wfile.write(body)

if __name__ == "__main__":
    print("Helius RPC startup status:", rpc_health(os.environ.get("HELIUS_API_KEY")), flush=True)
    import asyncio
    from stream_probe import probe
    print("Helius WebSocket probe:", asyncio.run(probe(os.environ.get("HELIUS_API_KEY"))), flush=True)
    ThreadingHTTPServer(("0.0.0.0",int(os.environ.get("PORT","10000"))),Handler).serve_forever()
