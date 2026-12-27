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

import uuid
pending = deque(maxlen=18000)
storage = {"status":"waiting","saved_this_run":0,"dropped":0,"last_saved":None}
def persist():
    url=os.environ.get("SUPABASE_URL","").rstrip("/")
    key=os.environ.get("SUPABASE_SECRET_KEY","")
    if not url.startswith("https://") or not key:
        with lock:
            storage["status"]="configuration_required"
        return
    batch=None
    # Conservative row ceiling, not a measurement of physical database size.
    cap=10000
    endpoint=url+"/rest/v1/research_batches"
    def read(query, count=False):
        headers={"apikey":key}
        if count: headers.update({"Prefer":"count=exact","Range":"0-0"})
        with urllib.request.urlopen(urllib.request.Request(endpoint+query,headers=headers),timeout=10) as response:
            rows=json.load(response)
            if count:
                return int(response.headers["Content-Range"].split("/")[-1])
            return rows
    while True:
        time.sleep(30)
        if batch is None:
            with lock:
                if not pending: continue
                rows=[pending.popleft() for _ in range(min(900,len(pending)))]
            batch={"batch_id":str(uuid.uuid4()),"sample_count":len(rows),"samples":rows}
        try:
            existing=read("?batch_id=eq."+batch["batch_id"]+"&select=batch_id,sample_count,samples")
            if not existing:
                count=read("?select=batch_id",count=True)
                with lock: storage.update(batch_count=count,batch_limit=cap)
                if count>=cap:
                    with lock: storage["status"]="budget_paused"
                    continue
            req=urllib.request.Request(url+"/rest/v1/research_batches?on_conflict=batch_id",data=json.dumps(batch,separators=(",",":")).encode(),headers={"apikey":key,"Content-Type":"application/json","Prefer":"resolution=ignore-duplicates,return=minimal"},method="POST")
            with urllib.request.urlopen(req,timeout=10) as response:
                if not 200<=response.status<300: raise RuntimeError("write failed")
            verified=read("?batch_id=eq."+batch["batch_id"]+"&select=batch_id,sample_count,samples")
            if len(verified)!=1 or verified[0]["sample_count"]!=batch["sample_count"] or verified[0]["samples"]!=batch["samples"]:
                raise RuntimeError("readback mismatch")
            with lock:
                storage["readback_verified"]=True
                storage.update(status="connected",saved_this_run=storage["saved_this_run"]+batch["sample_count"],last_saved=time.time())
            print("Research batch saved:",batch["sample_count"],flush=True)
            batch=None
        except Exception as exc:
            with lock:
                storage["status"]="retrying"
            print("Research storage retry:",type(exc).__name__,getattr(exc,"code",""),flush=True)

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
                                if not 0<=now-t<=3: continue
                                observations[symbol].append((now,price,t))
                                if len(pending)==pending.maxlen: storage["dropped"]+=1
                                pending.append([symbol,now,price,t])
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
                payload={"feed":dict(feed),"counts":{k:len(v) for k,v in observations.items()},"latest":{k:v[-1] if v else None for k,v in observations.items()},"storage":dict(storage),"pending":len(pending),"method":"receipt-time midpoint samples"}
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
    threading.Thread(target=persist,daemon=True).start()
    threading.Thread(target=lambda: asyncio.run(collect()),daemon=True).start()
    ThreadingHTTPServer(("0.0.0.0",int(os.environ.get("PORT","10000"))),Handler).serve_forever()
