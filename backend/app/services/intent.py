class IntentClassifier:
    RULES={'definition':['什么是','是什么','what is','definition'],'symptom':['症状','感觉','下坠','异物感','bulge','pressure','symptom','漏尿','urinary'],'assessment':['POP-Q','分期','stage','检查','exam','assessment'],'conservative':['盆底肌','凯格尔','PFMT','pessary','子宫托','保守','exercise'],'surgery':['手术','surgery','hysterectomy','hysteropexy','sacrocolpopexy','mesh'],'lifestyle':['便秘','咳嗽','体重','lifting','constipation','weight'],'postoperative':['术后','恢复','复发','postoperative','recovery','recurrence'],'quality_of_life':['生活质量','quality of life'],'myth':['误区','真假','谣言','myth']}
    def classify(self,text):
        t=text.lower(); scores={k:sum(1 for x in v if x.lower() in t) for k,v in self.RULES.items()}; best=max(scores,key=scores.get)
        return best if scores[best] else 'general'
