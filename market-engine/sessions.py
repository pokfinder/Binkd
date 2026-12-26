"""Internal shared session registry. No public access until pool verification."""
import asyncio
from budget import RequestBudget
from collector import PoolCollector
from transaction_reader import TransactionReader

class Sessions:
    def __init__(self,key):
        self.key=key
        self.reader=TransactionReader(key)
        self.budget=RequestBudget(30,150)
        self.active={}
        self.lock=asyncio.Lock()
    async def join(self,pool,callback):
        async with self.lock:
            entry=self.active.get(pool)
            if entry and not entry["task"].done():
                entry["listeners"].add(callback)
                return
            if any(not e["task"].done() for e in self.active.values()):
                raise RuntimeError("Experimental limit: one active pool")
            listeners={callback}
            async def dispatch(sig,tx):
                for listener in tuple(listeners):
                    try:
                        await asyncio.wait_for(listener(sig,tx),1)
                    except Exception:
                        listeners.discard(listener)
            collector=PoolCollector(self.key,pool,self.reader.read,dispatch,self.budget)
            self.active={pool:{"listeners":listeners,"task":asyncio.create_task(collector.run()),"collector":collector}}
    async def leave(self,pool,callback):
        async with self.lock:
            entry=self.active.get(pool)
            if not entry:
                return
            entry["listeners"].discard(callback)
            if not entry["listeners"]:
                entry["task"].cancel()
                await asyncio.gather(entry["task"],return_exceptions=True)
                self.active.pop(pool,None)
