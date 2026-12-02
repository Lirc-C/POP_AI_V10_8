import httpx
from app.config import get_settings
class LLMClient:
    async def generate(self,system,prompt):
        s=get_settings()
        if not(s.llm_enabled and s.llm_api_key and s.llm_model): return None
        try:
            async with httpx.AsyncClient(timeout=45) as c:
                r=await c.post(s.llm_base_url.rstrip('/')+'/chat/completions',headers={'Authorization':f'Bearer {s.llm_api_key}'},json={'model':s.llm_model,'temperature':s.llm_temperature,'max_tokens':1600,'messages':[{'role':'system','content':system},{'role':'user','content':prompt}]})
                r.raise_for_status(); return r.json()['choices'][0]['message']['content'].strip()
        except Exception:return None
