<script setup>
import { ref, computed, onMounted, onBeforeUnmount, nextTick } from 'vue'
import axios from 'axios'
import * as echarts from 'echarts'

const api = axios.create({ baseURL: '/api', timeout: 50000 })
const q = ref('')
const loading = ref(false)
const lang = ref('')
const session = 'v10-' + Math.random().toString(36).slice(2)
const chart = ref(null)
const center = ref('pelvic organ prolapse')
const system = ref({ neo4j: '-', llm: '-', evidence: 0 })
const evidence = ref([])
const messages = ref([
  {
    role: 'ai',
    content: '你好，我是 POP AI 健康教育助手。可以直接自然语言提问：症状、POP-Q、盆底肌训练、子宫托、手术、术后恢复、生活方式或英文问题都可以。'
  }
])
const examples = [
  '盆腔脏器脱垂一定要手术吗？',
  '我最近总感觉下面有东西往下坠，是不是子宫脱垂？',
  'POP-Q 的 C 点是什么意思？',
  'What are conservative treatment options for POP?'
]
const scale = ref({ functional_impact: 0, urinary_impact: 0, bowel_impact: 0, sexual_impact: 0 })
const scaleResult = ref(null)
const edu = ref({ tracks: [], videos: [], documents: [], domestic_resources: [], disclaimer: '' })
const filteredVideos = computed(() => edu.value.videos.filter(x => !x.track || x.track === activeTrack.value))
const filteredDocuments = computed(() => edu.value.documents.filter(x => !x.track || x.track === activeTrack.value))
const filteredDomestic = computed(() => (edu.value.domestic_resources || []).filter(x => !x.track || x.track === activeTrack.value))
const activeTrack = ref('basic')
const player = ref({ open: false, video: null })
const scaleItems = [
  { key: 'functional_impact', name: '日常功能影响', desc: '下坠、膨出或压力感对走路、站立、工作、运动等活动的影响程度。' },
  { key: 'urinary_impact', name: '排尿影响', desc: '尿频、尿急、尿不尽、排尿困难或漏尿等症状对当前生活的影响。' },
  { key: 'bowel_impact', name: '排便影响', desc: '便秘、排便费力、排便不尽或需要辅助排便等问题造成的影响。' },
  { key: 'sexual_impact', name: '性生活影响', desc: '性生活不适、疼痛、异物感或对性生活的顾虑造成的功能影响。' }
]
let chartInstance = null

async function send() {
  if (!q.value.trim() || loading.value) return
  const text = q.value.trim()
  messages.value.push({ role: 'user', content: text })
  q.value = ''
  loading.value = true
  try {
    const { data } = await api.post('/chat', {
      question: text,
      session_id: session,
      language: lang.value || null
    })
    messages.value.push({
      role: 'ai',
      content: data.answer,
      evidence: data.evidence || [],
      mode: data.ai_mode
    })
    evidence.value = data.evidence || []
  } catch (e) {
    messages.value.push({ role: 'ai', content: '后端暂时不可用，请检查 http://localhost:8000/api/health。' })
  } finally {
    loading.value = false
    await nextTick()
    scrollMessagesToBottom()
  }
}

function scrollMessagesToBottom() {
  const el = document.querySelector('.messages')
  if (el) el.scrollTop = el.scrollHeight
}

async function loadEducation() {
  try {
    const { data } = await api.get('/edu/resources')
    edu.value = data
  } catch (e) {
    edu.value = {
      tracks: [
        { id: 'basic', title: '认识 POP', desc: '建立基础概念并了解常见症状', duration: '约 15 分钟' },
        { id: 'conservative', title: '保守管理', desc: '了解盆底训练、生活方式和子宫托', duration: '约 20 分钟' },
        { id: 'surgery', title: '手术与术后', desc: '了解共享决策和术后恢复', duration: '约 20 分钟' }
      ],
      videos: [], documents: [], domestic_resources: [], disclaimer: '健康教育材料用于帮助理解疾病与治疗选项，不替代医生面诊、检查、诊断或个体化治疗建议。'
    }
  }
}

async function health() {
  try {
    const { data } = await api.get('/health')
    system.value = {
      neo4j: data.neo4j ? 'ok' : 'degraded',
      llm: data.llm_configured ? 'configured' : 'fallback',
      evidence: data.evidence_count || 0
    }
  } catch (e) {
    system.value = { neo4j: 'error', llm: 'error', evidence: 0 }
  }
}

async function graph() {
  try {
    const { data } = await api.get('/graph', { params: { center: center.value } })
    const nodes = (data.nodes || []).map(n => ({
      id: n.id || n.name,
      name: n.name || n.id,
      symbolSize: n.name === center.value ? 52 : 30
    }))
    const links = (data.links || []).map(x => ({
      source: x.source,
      target: x.target,
      relation: x.relation,
      label: { show: true, formatter: x.relation }
    }))

    if (!chart.value) return
    if (chartInstance) chartInstance.dispose()
    chartInstance = echarts.init(chart.value)
    chartInstance.setOption({
      animationDuration: 400,
      tooltip: {
        formatter: p => p.dataType === 'edge'
          ? `${p.data.source} → ${p.data.target}<br/>关系：${p.data.relation || ''}`
          : (p.data.name || '')
      },
      series: [{
        type: 'graph',
        layout: 'force',
        roam: true,
        draggable: true,
        data: nodes,
        links,
        force: { repulsion: 220, edgeLength: [90, 160], gravity: 0.08 },
        lineStyle: { width: 1, curveness: 0.05 },
        edgeSymbol: ['none', 'arrow'],
        edgeSymbolSize: [0, 7],
        label: { show: true, color: '#d8e9ff', fontSize: 11 },
        emphasis: { focus: 'adjacency', lineStyle: { width: 2 } }
      }]
    })
  } catch (e) {
    if (chartInstance) chartInstance.clear()
  }
}

async function runScale() {
  const { data } = await api.post('/scale', scale.value)
  scaleResult.value = data
}

function openVideo(video) { player.value = { open: true, video } }
function closeVideo() { player.value = { open: false, video: null } }
function resizeChart() {
  if (chartInstance) chartInstance.resize()
}

onMounted(async () => {
  await health()
  await graph()
  await loadEducation()
  window.addEventListener('resize', resizeChart)
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', resizeChart)
  if (chartInstance) chartInstance.dispose()
})
</script>

<template>
  <div class="page">
    <header>
      <div>
        <div class="brand">POP<span>AI</span></div>
        <small>Pelvic Organ Prolapse · Knowledge Graph · Evidence</small>
      </div>
      <div class="state">Neo4j {{ system.neo4j }} · LLM {{ system.llm }}</div>
    </header>

    <section class="hero">
      <div>
        <label>MEDICAL EDUCATION ASSISTANT</label>
        <h1>盆腔脏器脱垂<br><em>智能问答及健康教育</em></h1>
        <p>自然语言输入 · 中文 / English · Neo4j知识图谱 · 文献证据 · AI综合回答</p>
        <div class="examples">
          <button v-for="x in examples" :key="x" @click="q = x">{{ x }}</button>
        </div>
      </div>
      <div class="stats">
        <b>POP</b><span>Pelvic Organ Prolapse</span>
        <b>POP-Q</b><span>Clinical assessment</span>
        <b>{{ system.evidence }}</b><span>evidence records</span>
      </div>
    </section>

    <main class="layout">
      <section class="card chat">
        <div class="head">
          <div><h2>AI Medical Q&A</h2><small>不是固定问答模板 · 对话区独立滚动</small></div>
          <select v-model="lang">
            <option value="">Auto</option>
            <option value="zh">中文</option>
            <option value="en">English</option>
          </select>
        </div>

        <div class="messages">
          <div v-for="(m, i) in messages" :key="i" :class="['msg', m.role]">
            <div class="avatar">{{ m.role === 'user' ? 'U' : 'AI' }}</div>
            <div class="msg-body">
              <div class="bubble">{{ m.content }}</div>
              <div v-if="m.evidence?.length" class="sources">
                <span v-for="e in m.evidence" :key="e.id">{{ e.id }}</span>
              </div>
            </div>
          </div>
          <div v-if="loading" class="think">AI正在检索知识图谱和证据…</div>
        </div>

        <div class="composer">
          <textarea v-model="q" @keydown.enter.exact.prevent="send" placeholder="直接描述你的问题…"></textarea>
          <button @click="send" :disabled="loading">发送</button>
        </div>
      </section>

      <aside>
        <section class="card">
          <div class="head">
            <div><h2>Knowledge Graph</h2><small>Neo4j + ECharts · 节点与关系分离渲染</small></div>
            <button class="outline" @click="graph">刷新</button>
          </div>
          <input v-model="center" class="field" @keydown.enter="graph">
          <div class="graph" ref="chart"></div>
        </section>

        <section class="card screening-card">
          <div class="head">
            <div><h2>症状影响筛查</h2><small>用于描述当前功能影响，不替代临床诊断</small></div>
          </div>
          <div class="screening-note">每项 0–3 分：0 无/几乎无影响，1 轻度，2 中度，3 明显。请按最近一段时间的实际情况自评。</div>

          <div class="screening-item" v-for="item in scaleItems" :key="item.key">
            <div class="screening-title">
              <div><strong>{{ item.name }}</strong><p>{{ item.desc }}</p></div>
              <input type="number" v-model.number="scale[item.key]" min="0" max="3" aria-label="影响程度">
            </div>
            <div class="scale-hint">0 无影响 · 1 轻度 · 2 中度 · 3 明显</div>
          </div>

          <button class="full" @click="runScale">生成筛查建议</button>

          <div v-if="scaleResult" class="result">
            <b>{{ scaleResult.level }} · {{ scaleResult.score }}/{{ scaleResult.max_score }}</b>
            <p>{{ scaleResult.advice }}</p>
            <small>{{ scaleResult.medical_note }}</small>
          </div>
        </section>
      </aside>
    </main>


    <section class="education card">
      <div class="edu-head">
        <div>
          <label>ONLINE HEALTH EDUCATION</label>
          <h2>健康教育中心</h2>
          <p>把知识图谱和智能问答延伸成可持续学习：先学基础，再看训练视频和权威患者资料。</p>
        </div>
        <div class="edu-badge">国内资源优先 · 视频 + 文档 + 分级学习</div>
      </div>

      <div class="track-grid">
        <button v-for="t in edu.tracks" :key="t.id" :class="['track', { active: activeTrack === t.id }]" @click="activeTrack = t.id">
          <span class="track-index">{{ t.id === 'basic' ? '01' : t.id === 'conservative' ? '02' : '03' }}</span>
          <strong>{{ t.title }}</strong>
          <small>{{ t.desc }}</small>
          <em>{{ t.duration }}</em>
        </button>
      </div>

      <div class="edu-grid">
        <section class="edu-panel">
          <div class="panel-title"><div><h3>科普视频</h3><small>中国大陆可访问资源优先；可嵌入则内置播放，不可嵌入则原站+本地讲义兜底</small></div><span>{{ filteredVideos.length }} 个资源</span></div>
          <div class="resource-list">
            <article v-for="v in filteredVideos" :key="v.id" class="video-card">
              <div class="video-cover"><span>▶</span><small>{{ v.duration }}</small></div>
              <div class="resource-copy"><strong>{{ v.title }}</strong><p>{{ v.desc }}</p><span>{{ v.source }} · {{ v.level }} · 中国大陆资源</span>
                <div class="resource-actions">
                  <button v-if="v.embed_url" class="resource-btn primary" @click="openVideo(v)">内置播放 ▶</button>
                  <a :href="v.url" target="_blank" rel="noopener noreferrer" class="resource-btn">原站观看 ↗</a>
                  <a :href="v.lesson_url" target="_blank" rel="noopener noreferrer" class="resource-btn">配套讲义</a>
                </div>
              </div>
            </article>
          </div>
        </section>

        <section class="edu-panel">
          <div class="panel-title"><h3>在线文档</h3><span>{{ filteredDocuments.length }} 个资源</span></div>
          <div class="resource-list">
            <article v-for="d in filteredDocuments" :key="d.id" class="doc-card">
              <div class="doc-icon">{{ d.type }}</div>
              <div class="resource-copy"><strong>{{ d.title }}</strong><p>{{ d.desc }}</p><span>{{ d.source }} · {{ d.level }}</span>
                <div class="resource-actions">
                  <a :href="d.local_url" target="_blank" rel="noopener noreferrer" class="resource-btn primary">阅读讲义</a>
                  <a :href="d.url" target="_blank" rel="noopener noreferrer" class="resource-btn">查看原始资料 ↗</a>
                </div>
              </div>
            </article>
          </div>
        </section>
      </div>

      <section class="domestic-panel">
        <div class="panel-title"><div><h3>国内权威科普与资料</h3><small>优先收录国内政府卫生部门、医院和医学机构公开资源</small></div><span>{{ filteredDomestic.length }} 个资源</span></div>
        <div class="domestic-grid">
          <article v-for="d in filteredDomestic" :key="d.id" class="doc-card domestic-card">
            <div class="doc-icon">{{ d.type }}</div>
            <div class="resource-copy"><strong>{{ d.title }}</strong><p>{{ d.desc }}</p><span>{{ d.source }}</span>
              <div class="resource-actions">
                <a :href="d.local_url" target="_blank" rel="noopener noreferrer" class="resource-btn primary">阅读配套文件</a>
                <a :href="d.url" target="_blank" rel="noopener noreferrer" class="resource-btn">访问国内原文 ↗</a>
              </div>
            </div>
          </article>
        </div>
      </section>

      <div v-if="player.open && player.video" class="player-overlay" @click.self="closeVideo">
        <div class="player-modal">
          <div class="player-head">
            <div><strong>{{ player.video.title }}</strong><small>{{ player.video.source }}</small></div>
            <button class="outline" @click="closeVideo">关闭</button>
          </div>
          <div class="player-frame">
            <iframe :src="player.video.embed_url" title="POP health education video" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" allowfullscreen loading="lazy"></iframe>
          </div>
          <div class="player-fallback">播放器使用国内平台公开页面，不下载或重新分发视频。若因平台策略临时无法内嵌，请关闭窗口后使用“原站观看”或“配套讲义”。本系统不要求VPN。</div>
        </div>
      </div>

      <div class="edu-note">{{ edu.disclaimer }}</div>
    </section>

    <footer>
      <span>科研/毕业设计原型 · 健康教育用途</span>
      <span>API http://localhost:8000/docs</span>
    </footer>
  </div>
</template>
