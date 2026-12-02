from app.services.entity import EntityExtractor
from app.services.intent import IntentClassifier
from app.services.memory import ConversationMemory
from app.services.answer import AnswerComposer
from app.services.evidence import EvidenceRepository
from app.services.llm import LLMClient
from app.safety import SafetyService
from app.config import get_settings

class ChatService:
    def __init__(self,neo):
        s=get_settings(); self.s=s; self.neo=neo; self.ex=EntityExtractor(); self.intent=IntentClassifier(); self.safe=SafetyService(); self.ev=EvidenceRepository(); self.mem=ConversationMemory(s.max_history_turns); self.composer=AnswerComposer(LLMClient(),self.mem)
    def _plain_text(self, text):
        import re
        text = text or ''
        text = re.sub(r"```[\s\S]*?```", "", text)
        text = re.sub(r"!\[([^]]*)\]\([^)]*\)", r"\1", text)
        text = re.sub(r"\[([^]]+)\]\([^)]*\)", r"\1", text)
        text = re.sub(r"^\s{0,3}#{1,6}\s*", "", text, flags=re.MULTILINE)
        text = re.sub(r"^\s*(?:[-*+] |\d+[.)] )", "", text, flags=re.MULTILINE)
        text = re.sub(r"[*_~`]", "", text)
        text = re.sub(r"^\s*\|.*\|\s*$", "", text, flags=re.MULTILINE)
        text = re.sub(r"\n{3,}", "\n\n", text)
        return text.strip()

    async def ask(self,q,sid='web',lang=None):
        lang=lang or self.ex.language(q); safety=self.safe.classify(q)
        if safety=='urgent': return {'answer':self.safe.urgent_response(lang),'language':lang,'intent':'urgent_triage','entities':self.ex.extract(q),'evidence':[],'graph_facts':[],'safety_level':safety,'follow_up_questions':[],'ai_mode':'safety'}
        entities=self.ex.extract(q); intent=self.intent.classify(q)
        try:
            facts=self.neo.search(entities)
        except Exception:
            facts=[]
        evidence=self.ev.search(q,self.s.max_evidence_items); history=self.mem.get(sid)
        answer,mode=await self.composer.compose(q,lang,intent,entities,facts,evidence,history)
        answer=self._plain_text(answer)
        minlen=self.s.min_answer_en if lang=='en' else self.s.min_answer_zh
        if len(answer)<minlen:
            answer+='\n\n'+('The answer remains educational and should be interpreted with clinical history and examination. POP-Q staging cannot be assigned from chat symptoms alone.' if lang=='en' else '补充说明：以上内容用于医学健康教育，应结合病史和临床检查理解；不能仅凭聊天症状完成POP-Q分期。')
        self.mem.add(sid,'user',q); self.mem.add(sid,'assistant',answer)
        if safety=='medication_boundary': answer+=('\n\nI can discuss general medication evidence but cannot prescribe or choose a dose.' if lang=='en' else '\n\n我可以解释药物的一般医学证据，但不能替个人开具处方或决定具体剂量。')
        if safety=='surgery_boundary': answer+=('\n\nI can explain general surgical options and decision factors, but cannot choose an individual operation.' if lang=='en' else '\n\n我可以解释不同手术的一般原理和共同决策因素，但不能替个人决定具体手术方案。')
        return {'answer':answer,'language':lang,'intent':intent,'entities':entities,'evidence':evidence,'graph_facts':facts[:12],'safety_level':safety,'follow_up_questions':(['How is POP-Q assessed clinically?','What conservative options are supported?'] if lang=='en' else ['POP-Q临床检查主要看什么？','PFMT和子宫托有哪些适用情境？']),'ai_mode':mode}
