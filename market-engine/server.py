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

import asyncio
import threading
import time
import math
from collections import deque
from datetime import datetime
from websockets.asyncio.client import connect

symbols = ("SOL/USD", "BTC/USD", "ETH/USD")
observations = {symbol: deque(maxlen=86400) for symbol in symbols}
lock = threading.Lock()
feed = {"status":"connecting","last_message":0}

async def collect():
    while True:
        try:
            async with connect("wss://ws.kraken.com/v2",open_timeout=10) as ws:
                await ws.send(json.dumps({"method":"subscribe","params":{"channel":"ticker","symbol":list(symbols),"event_trigger":"bbo","snapshot":True}}))
                latest = {}
                deadline = time.monotonic()+1
                last_message = time.monotonic()
                while True:
                    try:
                        msg = json.loads(await asyncio.wait_for(ws.recv(),timeout=max(.001,deadline-time.monotonic())))
                        if msg.get("channel") in ("ticker","heartbeat"):
                            last_message=time.monotonic()
                            with lock:
                                feed.update(status="connected",last_message=time.time())
                        if msg.get("channel")=="ticker":
                            for q in msg.get("data",[]):
                                try:
                                    bid,ask=float(q["bid"]),float(q["ask"])
                                    t=datetime.fromisoformat(q["timestamp"].replace("Z","+00:00")).timestamp()
                                    symbol=q["symbol"]
                                    if symbol in observations and math.isfinite(bid) and math.isfinite(ask) and 0<bid<=ask and abs(time.time()-t)<=3 and (symbol not in latest or t>=latest[symbol][1]):
                                        latest[symbol]=(bid+(ask-bid)/2,t)
                                except (KeyError,ValueError,TypeError):
                                    continue
                    except asyncio.TimeoutError:
                        pass
                    if time.monotonic()>=deadline:
                        if time.monotonic()-last_message>8:
                            raise TimeoutError("stale feed")
                        now=time.time()
                        with lock:
                            for symbol,(price,t) in latest.items():
                                observations[symbol].append((now,price,t))
                        deadline=time.monotonic()+1
        except Exception as exc:
            with lock:
                feed["status"]="reconnecting"
            print("Kraken collector reconnect:",type(exc).__name__,flush=True)
            await asyncio.sleep(5)

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        from urllib.parse import urlsplit
        path = urlsplit(self.path).path.rstrip('/') or '/'
        if path == "/research/status":
            with lock:
                payload={"feed":dict(feed),"counts":{k:len(v) for k,v in observations.items()},"latest":{k:v[-1] if v else None for k,v in observations.items()},"storage":"volatile","method":"receipt-time midpoint samples"}
            body=json.dumps(payload).encode()
            self.send_response(200)
            self.send_header("Content-Type","application/json")
            self.send_header("Cache-Control","no-store")
            self.end_headers()
            self.wfile.write(body)
            return
        if path != "/healthz":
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
    threading.Thread(target=lambda: asyncio.run(collect()),daemon=True).start()
    ThreadingHTTPServer(("0.0.0.0",int(os.environ.get("PORT","10000"))),Handler).serve_forever()
