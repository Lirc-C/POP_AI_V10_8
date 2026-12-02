import csv
import time
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.repositories.neo4j_repo import Neo4jRepository
from app.services.chat import ChatService
from app.schemas import ChatRequest, GraphRelationRequest, GraphNodeRequest, ScaleRequest, ConfigRequest

s = get_settings()
neo = Neo4jRepository()
chat = ChatService(neo)
app = FastAPI(title=s.app_name, version='10.6.0')
app.add_middleware(
    CORSMiddleware,
    allow_origins=s.cors_list,
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=['*'],
)


def load_knowledge_graph():
    p = Path(__file__).resolve().parent / 'data' / 'knowledge_triples.csv'
    if not p.exists():
        return 0
    count = 0
    with p.open(encoding='utf-8-sig') as f:
        for row in csv.DictReader(f):
            source = (row.get('source') or '').strip()
            relation = (row.get('relation') or '').strip()
            target = (row.get('target') or '').strip()
            if source and relation and target:
                neo.upsert_relation(source, relation, target)
                count += 1
    return count


@app.on_event('startup')
def startup():
    # Neo4j may need a few seconds after Docker reports the container as started.
    last_error = None
    for _ in range(8):
        try:
            neo.init_schema()
            load_knowledge_graph()
            return
        except Exception as exc:
            last_error = exc
            time.sleep(2)
    app.state.neo4j_startup_error = str(last_error) if last_error else ''


@app.on_event('shutdown')
def shutdown():
    neo.close()


@app.get('/api/health')
def health():
    ok = True
    error = ''
    try:
        neo.verify()
    except Exception as exc:
        ok = False
        error = str(exc)
    return {
        'status': 'ok' if ok else 'degraded',
        'version': '10.6.0',
        'neo4j': ok,
        'neo4j_error': error,
        'evidence_count': len(chat.ev.items),
        'llm_configured': bool(s.llm_enabled and s.llm_api_key and s.llm_model),
    }


@app.post('/api/chat')
async def chat_route(req: ChatRequest):
    return await chat.ask(req.question, req.session_id, req.language)


@app.get('/api/graph')
def graph(center: str = ''):
    try:
        data = neo.graph(center)
        if data['nodes']:
            return data
    except Exception:
        pass

    # Frontend remains usable even when Neo4j is temporarily unavailable.
    p = Path(__file__).resolve().parent / 'data' / 'knowledge_triples.csv'
    rows = []
    if p.exists():
        with p.open(encoding='utf-8-sig') as f:
            rows = list(csv.DictReader(f))
    if center:
        c = center.lower()
        rows = [
            r for r in rows
            if c in (r.get('source') or '').lower() or c in (r.get('target') or '').lower()
        ]
    rows = rows[:160]
    return Neo4jRepository._normalize_graph(rows)


@app.post('/api/graph/node')
def node(req: GraphNodeRequest):
    return neo.upsert_node(req.name, 'Concept', req.description)


@app.post('/api/graph/relation')
def relation(req: GraphRelationRequest):
    return neo.upsert_relation(req.source, req.relation, req.target)


@app.get('/api/evidence')
def evidence():
    return chat.ev.items


@app.get('/api/edu/get')
def edu(level: str = 'basic'):
    data = {
        'basic': {'title': 'POP基础认知', 'items': ['什么是盆腔脏器脱垂（POP）', '阴道膨出、下坠感和盆腔压力等常见症状', 'POP-Q 的临床用途', '何时考虑专业评估']},
        'conservative': {'title': '保守管理', 'items': ['盆底肌肉训练（PFMT）与规范指导', '阴道子宫托的基本概念', '便秘、慢性咳嗽、体重与负重管理', '症状和生活质量记录']},
        'surgery': {'title': '手术健康教育', 'items': ['手术并非所有患者的必然选择', '共享决策需要考虑症状、功能和个人目标', '不同手术方式及常见术后问题的基本认识', '术前准备、术后恢复与随访'] }
    }
    return data.get(level, data['basic'])


@app.get('/api/edu/resources')
def edu_resources():
    return {
        'tracks': [
            {'id': 'basic', 'title': '认识 POP', 'desc': '建立基本概念：症状、类型、检查与何时需要专业评估', 'duration': '约 25 分钟'},
            {'id': 'conservative', 'title': '保守管理', 'desc': '学习盆底训练、生活方式和子宫托等常见非手术管理方式', 'duration': '约 30 分钟'},
            {'id': 'surgery', 'title': '手术与术后', 'desc': '理解手术决策、术前准备、恢复与随访', 'duration': '约 30 分钟'},
        ],
        'videos': [
            {'id':'cnv1','track':'basic','title':'什么是盆腔器官脱垂？——北京协和医院盆底科普','desc':'来自人卫电子音像出版社的北京协和医院系列科普视频，用动画解释盆腔器官脱垂的基本概念。','duration':'02:55','level':'基础','url':'https://www.bilibili.com/video/BV1rkTazbEdZ/','source':'北京协和医院 / 人卫电子音像出版社','lesson_url':'/education/domestic/07_pumch_pop.html','embed_url':'https://player.bilibili.com/player.html?bvid=BV1rkTazbEdZ&page=1&high_quality=1&danmaku=0','player_mode':'bilibili_cn','china_accessible':True},
            {'id':'cnv2','track':'basic','title':'盆底解剖和生理功能——北京协和医院','desc':'从盆底结构与功能入门，帮助用户理解膀胱、子宫、直肠等器官与盆底支持系统的关系。','duration':'02:37','level':'基础','url':'https://www.bilibili.com/video/BV1VGJbziEz6/','source':'北京协和医院 / 人卫电子音像出版社','lesson_url':'/education/domestic/08_pumch_anatomy.html','embed_url':'https://player.bilibili.com/player.html?bvid=BV1VGJbziEz6&page=1&high_quality=1&danmaku=0','player_mode':'bilibili_cn','china_accessible':True},
            {'id':'cnv3','track':'basic','title':'孕期尿失禁为什么会发生？——北京协和医院','desc':'围绕妊娠期盆底压力和尿失禁开展公众科普，可帮助用户理解相关症状。','duration':'02:35','level':'基础','url':'https://www.bilibili.com/video/BV1fSjvz9EG3/','source':'北京协和医院 / 人卫电子音像出版社','lesson_url':'/education/domestic/09_pumch_urinary.html','embed_url':'https://player.bilibili.com/player.html?bvid=BV1fSjvz9EG3&page=1&high_quality=1&danmaku=0','player_mode':'bilibili_cn','china_accessible':True},
            {'id':'cnv4','track':'conservative','title':'女性必备：凯格尔运动——北京协和医院','desc':'介绍盆底肌收缩训练的基础概念，适合作为规范训练前的健康教育入口。','duration':'05:14','level':'训练','url':'https://www.bilibili.com/video/BV1A4NezhEj7/','source':'北京协和医院 / 人卫电子音像出版社','lesson_url':'/education/domestic/10_pumch_kegel.html','embed_url':'https://player.bilibili.com/player.html?bvid=BV1A4NezhEj7&page=1&high_quality=1&danmaku=0','player_mode':'bilibili_cn','china_accessible':True},
            {'id':'cnv5','track':'conservative','title':'女性阴道哑铃——北京协和医院盆底系列','desc':'介绍盆底训练辅助工具的科普概念。具体使用需结合专业人员建议，不作为自行治疗处方。','duration':'02:48','level':'训练/进阶','url':'https://www.bilibili.com/video/BV1BSKAzMEbF/','source':'北京协和医院 / 人卫电子音像出版社','lesson_url':'/education/domestic/11_pumch_dumbbell.html','embed_url':'https://player.bilibili.com/player.html?bvid=BV1BSKAzMEbF&page=1&high_quality=1&danmaku=0','player_mode':'bilibili_cn','china_accessible':True},
            {'id':'cnv6','track':'conservative','title':'关注女性盆底疾病——上海市第一妇婴保健院','desc':'上海市第一妇婴保健院盆底与泌尿妇科专家参与的健康科普视频直播回放入口。','duration':'视频直播','level':'基础/保守管理','url':'https://www.sohu.com/a/593382687_565194','source':'上海市第一妇婴保健院 / 海上名医','lesson_url':'/education/domestic/12_shanghai_pelvic_health.html','embed_url':None,'player_mode':'external_cn','china_accessible':True},
            {'id':'cnv7','track':'conservative','title':'尿失禁：盆底肌受损的难言之隐——上海市第一妇婴保健院','desc':'围绕盆底肌受损、尿失禁和日常健康管理开展专家科普。','duration':'视频直播','level':'基础/保守管理','url':'https://www.sohu.com/a/719888996_565194','source':'上海市第一妇婴保健院 / 海上名医','lesson_url':'/education/domestic/13_shanghai_incontinence.html','embed_url':None,'player_mode':'external_cn','china_accessible':True},
            {'id':'cnv8','track':'surgery','title':'女性盆底健康：日常症状识别与就医——北京妇产医院','desc':'来自北京市卫生健康委员会发布的北京妇产医院盆底健康科普，可配合术前与就医决策学习。','duration':'在线科普','level':'进阶','url':'https://wjw.beijing.gov.cn/xwzx_20031/jcdt/202607/t20260724_4783501.html','source':'首都医科大学附属北京妇产医院 / 北京市卫生健康委员会','lesson_url':'/education/domestic/14_beijing_obgyn_pop.html','embed_url':None,'player_mode':'external_cn','china_accessible':True}
        ],
        'documents': [
            {'id':'cnd1','track':'basic','title':'盆底功能障碍早筛查、早诊断、早治疗','desc':'北京小汤山医院公开科普，帮助用户认识常见症状、筛查意识和就医评估。','type':'国内科普','level':'基础','url':'https://wjw.beijing.gov.cn/bmfw_20143/jkzs/jksh/202604/t20260423_4606469.html','local_url':'/education/domestic/01_beijing_xiaotangshan.html','source':'北京小汤山医院 / 北京市卫生健康委员会'},
            {'id':'cnd2','track':'basic','title':'北京妇产医院：盆底健康科普','desc':'解释阴道膨出、下坠感、漏尿、排便费力等常见表现与就医方向。','type':'国内科普','level':'基础','url':'https://wjw.beijing.gov.cn/xwzx_20031/jcdt/202607/t20260724_4783501.html','local_url':'/education/domestic/14_beijing_obgyn_pop.html','source':'北京妇产医院 / 北京市卫生健康委员会'},
            {'id':'cnd3','track':'conservative','title':'天坛医院：动一动，让盆底肌恢复吧','desc':'介绍盆底肌结构与功能，以及盆底功能障碍的常见临床表现。','type':'国内科普','level':'训练','url':'https://wjw.beijing.gov.cn/bmfw_20143/jkzs/jksh/202302/t20230216_2918527.html','local_url':'/education/domestic/15_tiantan_pelvic_floor.html','source':'北京天坛医院 / 北京市卫生健康委员会'},
            {'id':'cnd4','track':'conservative','title':'广州市健康科普：产后漏尿与盆底肌修复','desc':'从产后漏尿、盆底肌功能和常见症状出发进行健康教育。','type':'国内科普','level':'训练','url':'https://kepu.wjw.gz.gov.cn/home/jktt/content/post_5413.html','local_url':'/education/domestic/03_guangzhou_pelvic_floor.html','source':'广州市健康科普信息平台'},
            {'id':'cnd5','track':'conservative','title':'济宁健康科普：女性盆底康复治疗健康教育','desc':'介绍盆底支持系统、常见问题和健康教育误区。','type':'国内科普','level':'保守管理','url':'https://dlrk.jining.gov.cn/art/2025/5/26/art_85032_2878809.html','local_url':'/education/domestic/16_jining_pelvic_rehab.html','source':'济宁市人民政府健康科普'},
            {'id':'cnd6','track':'conservative','title':'北京妇产医院：维护盆底健康，从日常点滴做起','desc':'覆盖漏尿、阴道下坠、排便等相关症状和日常健康管理。','type':'国内科普','level':'保守管理','url':'https://wjw.beijing.gov.cn/bmfw_20143/jkzs/jksh/202411/t20241106_3935817.html','local_url':'/education/domestic/17_beijing_daily_floor.html','source':'北京妇产医院 / 北京市卫生健康委员会'},
            {'id':'cnd7','track':'surgery','title':'国家卫生健康委：盆底功能障碍防治知识宣教','desc':'国家卫生健康委公开信息，说明通过科普文章和视频加强盆底疾病防治知识宣教。','type':'政策资料','level':'进阶','url':'https://www.nhc.gov.cn/wjw/jiany/202308/ca07cf75ddf94b03b58af35186c4cd3d.shtml','local_url':'/education/domestic/18_nhc_pelvic_health.html','source':'国家卫生健康委员会'},
            {'id':'cnd8','track':'surgery','title':'北京妇产医院：盆底疾病就医与治疗背景学习单','desc':'整理国内公开医院科普中的症状识别、治疗方向和术前沟通要点。','type':'学习单','level':'进阶','url':'https://wjw.beijing.gov.cn/xwzx_20031/jcdt/202607/t20260724_4783501.html','local_url':'/education/domestic/19_domestic_surgery_learning.html','source':'POP AI 整理 · 国内公开医院科普'}
        ],
        'resource_meta': {
            'video_count': 8, 'document_count': 8, 'domestic_count': 8,
            'player_policy': 'china_first_bilibili_or_domestic_source',
            'fallback_policy': 'always_keep_domestic_source_and_local_lesson',
            'access_policy': 'No VPN-required sources are used in the default resource catalog.'
        },
        'disclaimer': '本模块默认仅收录中国大陆可公开访问的平台或机构资源，优先使用国内政府卫生部门、医院、医学机构和国内视频平台；系统不要求用户使用VPN或其他翻墙工具。外部视频与资料版权归原发布机构所有，本系统仅提供合法学习入口，并提供基于公开资料整理的本地配套讲义，不下载、不镜像、不重新分发外部视频。若某个外部资源因平台策略、地区网络或版权原因临时不可用，用户仍可阅读本地配套讲义。内容用于健康教育和科研原型展示，不替代医生面诊、检查、诊断或个体化治疗建议。'
    }


@app.post('/api/scale')
def scale(req: ScaleRequest):
    values = {
        'functional_impact': req.functional_impact,
        'urinary_impact': req.urinary_impact,
        'bowel_impact': req.bowel_impact,
        'sexual_impact': req.sexual_impact,
    }
    score = sum(values.values())
    level = 'low' if score == 0 else 'mild' if score <= 3 else 'moderate' if score <= 7 else 'high'
    advice = {
        'low': '当前填报的功能影响较低；若症状持续、加重或出现新的排尿/排便问题，仍建议专业评估。',
        'mild': '存在轻度症状或功能影响，可继续健康教育并记录变化，必要时考虑盆底/妇科专业评估。',
        'moderate': '功能影响较明显，建议安排妇科或盆底专科评估，并带上症状持续时间及对日常生活的影响记录。',
        'high': '功能影响明显，建议尽快进行专业评估；若伴明显排尿困难、无法排尿或其他急性异常，应及时就医。',
    }[level]
    return {
        'level': level,
        'score': score,
        'max_score': 12,
        'advice': advice,
        'medical_note': '这是症状/功能影响筛查工具，不是POP-Q分期、疾病诊断或治疗处方。分值越高表示当前自报功能影响越明显。',
        'items': values,
    }


@app.get('/api/config')
def config():
    return {'enabled': s.llm_enabled, 'base_url': s.llm_base_url, 'model': s.llm_model, 'temperature': s.llm_temperature, 'api_key_configured': bool(s.llm_api_key)}


@app.post('/api/config')
def config_update(req: ConfigRequest):
    s.llm_enabled = req.enabled
    s.llm_base_url = req.base_url
    s.llm_model = req.model
    s.llm_temperature = req.temperature
    if req.api_key and req.api_key != '***':
        s.llm_api_key = req.api_key
    return config()


@app.get('/api/graph/search')
def graph_search(q: str):
    return neo.search([q])
