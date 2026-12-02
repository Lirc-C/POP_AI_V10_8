import re
URGENT=[r'大出血',r'大量出血',r'剧烈疼痛',r'无法排尿',r'尿不出来',r'晕厥',r'高热不退',r'术后高热',r'heavy bleeding',r'severe pain',r'unable to urinate',r'fainting',r'high fever']
MED=[r'开药',r'处方',r'具体剂量',r'吃什么药',r'prescribe',r'prescription',r'dosage',r'dose']
SURG=[r'替我决定手术',r'我应该做哪种手术',r'which surgery should i have',r'choose my surgery']
class SafetyService:
    def classify(self,text):
        t=text.lower()
        if any(re.search(p,t,re.I) for p in URGENT):return 'urgent'
        if any(re.search(p,t,re.I) for p in MED):return 'medication_boundary'
        if any(re.search(p,t,re.I) for p in SURG):return 'surgery_boundary'
        return 'normal'
    def urgent_response(self,lang):
        return ('The description may require prompt in-person medical assessment. This system is not for emergency diagnosis or management.' if lang=='en' else '你描述的情况可能需要及时线下医学评估。本系统不用于急症诊断或处理，若症状严重或迅速加重，应及时就医。')
