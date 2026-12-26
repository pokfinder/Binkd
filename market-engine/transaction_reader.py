"""Private, bounded RPC transaction retrieval for the experimental collector."""
import asyncio
import json
import urllib.request
from urllib.parse import urlencode

class TransactionReader:
    def __init__(self,key):
        self.url="https://mainnet.helius-rpc.com/?"+urlencode({"api-key":key})
    def _read(self,signature):
        if not isinstance(signature,str) or not 64<=len(signature)<=90 or any(c not in "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz" for c in signature):
            return None
        payload={"jsonrpc":"2.0","id":1,"method":"getTransaction","params":[signature,{"encoding":"json","commitment":"confirmed","maxSupportedTransactionVersion":0}]}
        try:
            req=urllib.request.Request(self.url,data=json.dumps(payload).encode(),headers={"Content-Type":"application/json"})
            with urllib.request.urlopen(req,timeout=5) as response:
                raw=response.read(2097153)
            if len(raw)>2097152:
                return None
            result=json.loads(raw).get("result")
            if not isinstance(result,dict) or result.get("meta",{}).get("err") is not None:
                return None
            if signature not in result.get("transaction",{}).get("signatures",[]):
                return None
            return result
        except Exception:
            return None
    async def read(self,signature):
        return await asyncio.to_thread(self._read,signature)
