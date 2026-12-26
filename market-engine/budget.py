"""Process-local request guard. Counts requests, not provider-billed credits."""
from collections import deque
from threading import Lock
from time import monotonic

class RequestBudget:
    def __init__(self, per_minute=30, per_session=150, clock=monotonic):
        self.per_minute=per_minute
        self.per_session=per_session
        self.clock=clock
        self.events=deque()
        self.total=0
        self.lock=Lock()
    def reserve(self):
        with self.lock:
            now=self.clock()
            while self.events and now-self.events[0]>=60:
                self.events.popleft()
            if self.total>=self.per_session or len(self.events)>=self.per_minute:
                return False
            self.events.append(now)
            self.total+=1
            return True
