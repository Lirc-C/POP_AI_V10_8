import json
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

class EvidenceRepository:
    def __init__(self):
        p=Path(__file__).resolve().parent.parent/'data'/'evidence.json'
        self.items=json.loads(p.read_text(encoding='utf-8'))
        corpus=[x['title']+' '+x['abstract']+' '+' '.join(x.get('keywords',[])) for x in self.items]
        self.v=TfidfVectorizer(ngram_range=(1,2),sublinear_tf=True); self.m=self.v.fit_transform(corpus)
    def search(self,q,k=8):
        s=cosine_similarity(self.v.transform([q]),self.m)[0]; idx=s.argsort()[::-1][:k]
        return [{**self.items[i],'score':round(float(s[i]),4)} for i in idx if s[i]>0]
