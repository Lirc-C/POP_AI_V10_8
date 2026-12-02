from collections import defaultdict,deque
import time
class ConversationMemory:
    def __init__(self,max_turns=8,ttl=3600): self.d=defaultdict(lambda:deque(maxlen=max_turns*2)); self.t={}; self.max=max_turns; self.ttl=ttl
    def add(self,sid,role,content): self.d[sid].append({'role':role,'content':content}); self.t[sid]=time.time(); self.cleanup()
    def get(self,sid): return list(self.d.get(sid,[]))
    def cleanup(self):
        now=time.time()
        for sid,t in list(self.t.items()):
            if now-t>self.ttl:self.d.pop(sid,None); self.t.pop(sid,None)
