import random
class AnswerComposer:
    def __init__(self,llm,memory): self.llm=llm; self.memory=memory
    async def compose(self,q,lang,intent,entities,facts,evidence,history):
        system=('''You are a specialized health-education AI for Pelvic Organ Prolapse (POP). Answer the user's actual question, not a fixed FAQ. Use only supplied graph facts and evidence. Do not invent citations. Do not diagnose, prescribe, or assign POP-Q stage from symptoms alone. For treatment questions explain options, indications and decision factors; do not choose an individual's operation. Complex medical questions should be substantive and structured. Same facts may be phrased differently on repeat questions, but factual claims and sources must remain stable.''')
        prompt=f'''Question: {q}\nLanguage: {lang}\nIntent: {intent}\nEntities: {entities}\nKnowledge graph: {facts[:12]}\nEvidence: {evidence[:8]}\nHistory: {history[-8:]}\nAnswer in the user's language. Output plain text only. Do not use Markdown, bullet markers, numbered lists, headings with #, tables, code fences, bold, italics, or Markdown links. Use short paragraphs separated by blank lines. Do not create a separate Evidence section; evidence IDs will be shown by the interface.'''
        result=await self.llm.generate(system,prompt)
        return (result or self.fallback(q,lang,intent,entities,facts,evidence), 'llm' if result else 'grounded-fallback')
    def fallback(self,q,lang,intent,entities,facts,evidence):
        if lang=='en':
            lead=random.choice(['This question is best understood through symptoms, clinical assessment and management goals.','A useful way to approach this question is to separate what the symptom suggests from what examination can confirm.','This is not a one-line yes/no issue; POP decisions depend on anatomy, symptoms, function and patient goals.'])
            body=[
                'Pelvic organ prolapse (POP) can be associated with vaginal bulge or pressure and with urinary, bowel or sexual symptoms. A symptom alone does not establish a specific compartment or POP-Q stage.',
                'Clinical assessment usually combines history with pelvic examination, and POP-Q is used to document anatomical extent. Treatment discussions depend on symptom burden, quality of life, prior treatment, comorbidities and preferences.',
                'For selected symptomatic patients, conservative options such as supervised pelvic floor muscle training and vaginal pessary can be discussed. Surgery is not automatically required and should be considered through shared decision-making when appropriate.',
                'If you provide the main symptom, duration, urinary/bowel impact and whether a clinician has examined you, the system can give a more focused educational explanation.'
            ]
        else:
            lead=random.choice(['这个问题不能简单用一句“是”或“不是”回答，更适合从症状、临床评估和管理目标三个层面理解。','从POP知识框架来看，需要把症状提示与临床检查能够确认的事实分开。','POP相关问题往往不是单一答案，症状、解剖部位、功能影响和患者目标需要综合考虑。'])
            body=[
                '盆腔脏器脱垂（Pelvic Organ Prolapse, POP）可表现为阴道异物感、膨出感、盆腔下坠或压迫感，也可能伴随排尿、排便或性生活相关症状。单独一个症状并不能完成诊断。',
                '正式评估通常结合病史与盆腔检查，POP-Q（Pelvic Organ Prolapse Quantification）用于规范化描述脱垂解剖程度，因此不应根据聊天内容自行判断I、II、III或IV期。',
                '对于合适的有症状患者，可以讨论观察、生活方式管理、监督下盆底肌训练（PFMT）和子宫托（vaginal pessary）等非手术方案。是否需要手术需要结合症状负担、生活质量、脱垂部位、既往治疗和患者偏好共同决定。',
                '如果继续描述主要症状、持续时间、是否影响排尿或排便、是否有阴道膨出以及是否做过盆腔检查，我可以进一步解释相关医学知识和需要与医生讨论的问题。'
            ]
        src=('Sources: ' if lang=='en' else '参考资料：')+'、'.join(x['id'] for x in evidence[:4]) if evidence else ''
        return lead+'\n\n'+'\n\n'.join(body)+(('\n\n'+src) if src else '')
