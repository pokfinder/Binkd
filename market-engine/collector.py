"""Experimental shared pool event collector. Not a public API or settlement feed."""
import asyncio
import json
from urllib.parse import urlencode
from budget import RequestBudget

class PoolCollector:
    def __init__(self, key, pool, fetch_transaction, on_transaction, budget=None):
        self.url="wss://mainnet.helius-rpc.com/?"+urlencode({"api-key":key})
        self.pool=pool
        self.fetch_transaction=fetch_transaction
        self.on_transaction=on_transaction
        self.budget=budget or RequestBudget()
        self.seen=set()
        self.status="idle"
    async def run(self, seconds=300):
        import websockets
        self.status="connecting"
        try:
            async with asyncio.timeout(min(300,max(1,seconds))):
                async with websockets.connect(self.url,open_timeout=8,close_timeout=2,max_size=262144,max_queue=16) as ws:
                    await ws.send(json.dumps({"jsonrpc":"2.0","id":1,"method":"logsSubscribe","params":[{"mentions":[self.pool]},{"commitment":"confirmed"}]}))
                    reply=json.loads(await asyncio.wait_for(ws.recv(),8))
                    sub=reply.get("result")
                    if type(sub) is not int:
                        self.status="rejected"
                        return
                    self.status="collecting"
                    async for raw in ws:
                        m=json.loads(raw)
                        if m.get("method")!="logsNotification":
                            continue
                        params=m.get("params",{})
                        if params.get("subscription")!=sub:
                            continue
                        value=params.get("result",{}).get("value",{})
                        sig=value.get("signature")
                        if not isinstance(sig,str) or not sig or value.get("err") is not None or sig in self.seen:
                            continue
                        if not self.budget.reserve():
                            self.status="budget_paused"
                            return
                        self.seen.add(sig)
                        tx=await asyncio.wait_for(self.fetch_transaction(sig),8)
                        if tx is not None:
                            await self.on_transaction(sig,tx)
        except TimeoutError:
            self.status="ended_or_timeout"
        except Exception:
            self.status="offline"
        finally:
            if self.status=="collecting":
                self.status="ended"
