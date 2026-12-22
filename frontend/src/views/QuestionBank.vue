<template>
  <div class="bank-page">
    <div class="page-header">
      <h2>题库</h2>
      <p class="page-desc">共 {{ total }} 道题目</p>
    </div>

    <!-- 筛选区 -->
    <div class="filter-section card">
      <div class="filter-row">
        <el-input
          v-model="filters.keyword"
          placeholder="搜索题目内容..."
          size="small"
          clearable
          style="width: 240px"
          @clear="handleFilter"
          @keyup.enter="handleFilter"
        >
          <template #prefix>
            <el-icon><Search /></el-icon>
          </template>
        </el-input>
        <div class="filter-group" style="margin-left: auto;">
          <span class="filter-label">科目：</span>
          <el-radio-group v-model="filters.subject" size="small" @change="handleFilter">
            <el-radio-button value="">全部</el-radio-button>
            <el-radio-button v-for="sub in SUBJECT_LIST" :key="sub.code" :value="sub.code">
              {{ sub.name }}
            </el-radio-button>
          </el-radio-group>
        </div>
      </div>
      <div class="filter-row" style="margin-top: 12px;">
        <div class="filter-group">
          <span class="filter-label">难度：</span>
          <el-select v-model="filters.difficulty" placeholder="全部" size="small" clearable style="width: 120px" @change="handleFilter">
            <el-option v-for="d in DIFFICULTY_LIST" :key="d.value" :label="d.label" :value="d.value" />
          </el-select>
        </div>
        <div class="filter-group">
          <span class="filter-label">题型：</span>
          <el-select v-model="filters.type" placeholder="全部" size="small" clearable style="width: 120px" @change="handleFilter">
            <el-option v-for="t in QUESTION_TYPE_LIST" :key="t.value" :label="t.label" :value="t.value" />
          </el-select>
        </div>
        <div class="filter-group">
          <span class="filter-label">来源：</span>
          <el-select v-model="filters.source" placeholder="全部" size="small" clearable style="width: 120px" @change="handleFilter">
            <el-option v-for="s in SOURCE_TYPE_LIST" :key="s.value" :label="s.label" :value="s.value" />
          </el-select>
        </div>
      </div>
    </div>

    <!-- 题目列表 -->
    <div v-loading="loading" class="question-list">
      <div
        v-for="(q, idx) in list"
        :key="q.id"
        class="question-item card"
        @click="goToPractice(q, idx)"
      >
        <div class="question-meta">
          <span class="question-num-tag">{{ (currentPage - 1) * pageSize + idx + 1 }}</span>
          <span class="subject-tag" :class="q.subject_name ? getSubjectCode(q.subject_name) : ''">
            {{ q.subject_name }}
          </span>
          <span class="difficulty-tag" :class="getDifficultyTag(q.difficulty)">
            {{ q.difficulty_display }}
          </span>
          <span class="type-badge">{{ q.question_type_display }}</span>
          <span v-if="q.source_year" class="source-year">{{ q.source_year }}年</span>
          <el-tag v-if="!q.is_free" type="warning" size="small" effect="dark">VIP</el-tag>
        </div>
        <div class="question-content">
          {{ q.content }}
        </div>
        <div class="question-footer">
          <span class="chapter-name">{{ q.chapter_name }}</span>
          <span class="correct-rate" v-if="q.correct_rate != null">
            正确率 {{ formatPercent(q.correct_rate) }}
          </span>
        </div>
      </div>

      <!-- 空状态 -->
      <el-empty v-if="!loading && list.length === 0" description="暂无题目" />
    </div>

    <!-- 分页 -->
    <div class="pagination-section">
      <el-pagination
        v-model:current-page="currentPage"
        v-model:page-size="pageSize"
        :page-sizes="[10, 20, 50]"
        :total="total"
        layout="total, sizes, prev, pager, next"
        background
        @current-change="handlePageChange"
        @size-change="handleSizeChange"
      />
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, onBeforeUnmount } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { getQuestions } from '@/api/questions'
import { Search } from '@element-plus/icons-vue'
import { SUBJECTS, SUBJECT_LIST, DIFFICULTY_LIST, QUESTION_TYPE_LIST, SOURCE_TYPE_LIST } from '@/utils/constants'
import { formatPercent } from '@/utils/format'

const route = useRoute()
const router = useRouter()

const list = ref([])
const total = ref(0)
const loading = ref(false)
const currentPage = ref(1)
const pageSize = ref(20)

const filters = reactive({
  subject: route.params.subject || '',
  difficulty: '',
  type: '',
  source: '',
  keyword: '',
})

const SESSION_KEY = '__qb_state__'

// ── 会话级状态持久化：从 Practice 返回时恢复 ──
function _saveState() {
  sessionStorage.setItem(SESSION_KEY, JSON.stringify({
    page:     currentPage.value,
    pageSize: pageSize.value,
    filters:  { ...filters },
  }))
}

function _restoreState() {
  const raw = sessionStorage.getItem(SESSION_KEY)
  if (!raw) return false
  try {
    const s = JSON.parse(raw)
    currentPage.value = s.page     || 1
    pageSize.value   = s.pageSize || 20
    filters.subject    = s.filters?.subject    || ''
    filters.difficulty = s.filters?.difficulty || ''
    filters.type       = s.filters?.type       || ''
    filters.source     = s.filters?.source     || ''
    filters.keyword    = s.filters?.keyword    || ''
    return true
  } catch {
    return false
  }
}

function getSubjectCode(name) {
  for (const [, s] of Object.entries(SUBJECTS)) {
    if (name && name.includes(s.name.substring(0, 4))) return s.code
  }
  return 'ds'
}

function getDifficultyTag(difficulty) {
  const map = { 1: 'easy', 2: 'medium', 3: 'hard', 4: 'extreme' }
  return map[difficulty] || 'medium'
}

async function fetchQuestions() {
  loading.value = true
  try {
    const params = {}
    if (filters.subject) params.subject = filters.subject
    if (filters.difficulty) params.difficulty = filters.difficulty
    if (filters.type) params.type = filters.type
    if (filters.source) params.source = filters.source
    if (filters.keyword) params.keyword = filters.keyword
    params.page = currentPage.value

    params.ordering = 'display_number'
    params.page_size = pageSize.value
    const res = await getQuestions(params)
    list.value = res.results || []
    total.value = res.total || 0
  } catch {
    list.value = []
  } finally {
    loading.value = false
  }
}

function handleFilter() {
  // 用户主动切换筛选 → 清除保存状态，从头开始
  sessionStorage.removeItem(SESSION_KEY)
  currentPage.value = 1
  fetchQuestions()
}

function handlePageChange(page) {
  currentPage.value = page
  fetchQuestions()
}

function handleSizeChange(size) {
  // 用户主动切换 pageSize → 清除保存状态
  sessionStorage.removeItem(SESSION_KEY)
  pageSize.value = size
  currentPage.value = 1
  fetchQuestions()
}

function goToPractice(question, localIndex) {
  router.push({
    name: 'Practice',
    params: { id: question.id },
    query: {
      // page：QuestionBank 当前第几页（Practice 据此加载对应页）
      page:        String(currentPage.value),
      // localIndex：题目在当前页内的索引（Practice 直接用此值定位，不用全局索引）
      localIndex: String(localIndex),
      // 以下筛选参数需与 Practice 加载的完全一致
      subject:    filters.subject    || '',
      difficulty: filters.difficulty || '',
      type:       filters.type       || '',
      source:     filters.source     || '',
      keyword:    filters.keyword    || '',
    },
  })
}

onMounted(async () => {
  const restored = _restoreState()
  await fetchQuestions()
})

// 离开前保存状态（兜底，确保刷新/关闭Tab前状态不丢）
onBeforeUnmount(() => {
  _saveState()
})
</script>

<style scoped>
.bank-page {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-md);
}

.page-header {
  display: flex;
  align-items: baseline;
  gap: var(--spacing-sm);
}

.page-header h2 {
  font-size: var(--font-size-xxl);
}

.page-desc {
  color: var(--color-text-secondary);
  font-size: var(--font-size-sm);
}

.filter-row {
  display: flex;
  flex-wrap: wrap;
  gap: var(--spacing-md);
  align-items: center;
}

.filter-group {
  display: flex;
  align-items: center;
  gap: 6px;
}

.filter-label {
  font-size: var(--font-size-sm);
  color: var(--color-text-secondary);
  white-space: nowrap;
}

.question-list {
  min-height: 200px;
}

.question-item {
  cursor: pointer;
  transition: all var(--transition-fast);
}

.question-item:hover {
  border-color: var(--color-primary-light);
  box-shadow: var(--shadow-md);
}

.question-meta {
  display: flex;
  align-items: center;
  gap: var(--spacing-sm);
  margin-bottom: var(--spacing-sm);
  flex-wrap: wrap;
}

.question-num-tag {
  font-weight: 600;
  color: var(--color-text-secondary);
  font-size: var(--font-size-xs);
  white-space: nowrap;
  min-width: 36px;
}

.type-badge {
  font-size: var(--font-size-xs);
  color: var(--color-text-secondary);
  background: var(--color-bg);
  padding: 2px 6px;
  border-radius: var(--radius-sm);
}

.source-year {
  font-size: var(--font-size-xs);
  color: var(--color-text-secondary);
}

.question-content {
  font-size: var(--font-size-md);
  line-height: 1.6;
  color: var(--color-text-primary);
  margin-bottom: var(--spacing-sm);
}

.question-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.chapter-name {
  font-size: var(--font-size-xs);
  color: var(--color-text-secondary);
}

.correct-rate {
  font-size: var(--font-size-xs);
  color: var(--color-success);
}

.pagination-section {
  display: flex;
  justify-content: center;
  padding: var(--spacing-md) 0;
}

@media (max-width: 768px) {
  .filter-row {
    flex-direction: column;
    align-items: flex-start;
  }
}
</style>
