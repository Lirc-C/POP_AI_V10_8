from pathlib import Path
import jieba,re
from app.utils import detect_language

class EntityExtractor:
    def __init__(self):
        p=Path(__file__).resolve().parent.parent/'data'/'pop_terms.txt'; self.terms=[]
        if p.exists():
            for t in p.read_text(encoding='utf-8').splitlines():
                if t.strip(): self.terms.append(t.strip()); jieba.add_word(t.strip())
        self.aliases={'盆腔脏器脱垂':'pelvic organ prolapse','脱垂':'pelvic organ prolapse','子宫下垂':'uterine prolapse','子宫脱垂':'uterine prolapse','阴道前壁膨出':'anterior vaginal wall prolapse','阴道后壁膨出':'posterior vaginal wall prolapse','阴道有东西':'vaginal bulge','下面有东西':'vaginal bulge','下坠感':'pelvic pressure','坠胀':'pelvic pressure','漏尿':'urinary incontinence','压力性漏尿':'stress urinary incontinence','排尿困难':'voiding dysfunction','尿潴留':'urinary retention','便秘':'constipation','排便困难':'obstructed defecation','凯格尔':'pelvic floor muscle training','盆底肌训练':'pelvic floor muscle training','子宫托':'pessary','顺产':'vaginal delivery','多胎':'parity','肥胖':'obesity','慢性咳嗽':'chronic cough'}
    def extract(self,text):
        low=text.lower(); out=[]
        for a,b in self.aliases.items():
            if a.lower() in low: out.append(b)
        for t in self.terms:
            if t.lower() in low: out.append(t)
        return list(dict.fromkeys(out))
    def language(self,text): return detect_language(text)
