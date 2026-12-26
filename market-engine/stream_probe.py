import asyncio
import json
import os
from urllib.parse import urlencode

async def probe(key):
    if not key:
        return "key_required"
    try:
        import websockets
        url = "wss://mainnet.helius-rpc.com/?" + urlencode({"api-key":key})
        async with websockets.connect(url, open_timeout=8, close_timeout=2, max_size=65536) as ws:
            await ws.send(json.dumps({"jsonrpc":"2.0","id":1,"method":"slotSubscribe"}))
            reply=json.loads(await asyncio.wait_for(ws.recv(),8))
            sub=reply.get("result")
            if not isinstance(sub,int):
                return "subscription_rejected"
            event=json.loads(await asyncio.wait_for(ws.recv(),8))
            valid=event.get("method")=="slotNotification" and event.get("params",{}).get("subscription")==sub
            await ws.send(json.dumps({"jsonrpc":"2.0","id":2,"method":"slotUnsubscribe","params":[sub]}))
            return "event_verified" if valid else "event_unverified"
    except Exception:
        return "unavailable"
