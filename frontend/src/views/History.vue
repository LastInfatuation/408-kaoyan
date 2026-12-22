<template>
  <div class="history-page">
    <div class="page-header">
      <h2>刷题记录</h2>
      <div class="filter-bar">
        <el-input
          v-model="filters.keyword"
          placeholder="搜索题目..."
          size="small"
          clearable
          style="width: 200px"
          @clear="handleFilter"
          @keyup.enter="handleFilter"
        >
          <template #prefix>
            <el-icon><Search /></el-icon>
          </template>
        </el-input>
        <el-select v-model="filters.subject" placeholder="全部科目" size="small" clearable style="width: 140px" @change="handleFilter">
          <el-option v-for="s in SUBJECT_LIST" :key="s.code" :label="s.name" :value="s.code" />
        </el-select>
        <el-select v-model="filters.result" placeholder="做题结果" size="small" clearable style="width: 120px" @change="handleFilter">
          <el-option label="正确" :value="true" />
          <el-option label="错误" :value="false" />
        </el-select>
        <el-select v-model="sortOrder" placeholder="排序" size="small" style="width: 130px" @change="handleFilter">
          <el-option label="时间顺序" value="created_at" />
          <el-option label="题目顺序" value="display_number" />
          <el-option label="按结果" value="is_correct" />
        </el-select>
        <el-button
          v-if="list.length > 0"
          type="danger"
          size="small"
          plain
          @click="handleClearAll"
        >
          清空记录
        </el-button>
      </div>
    </div>

    <!-- 统计卡片（4 + 3 两行布局） -->
    <div class="stats-section">
      <div class="stats-row">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-value">{{ stats.total }}</div>
          <div class="stat-label">总做题数</div>
        </el-card>
        <el-card shadow="hover" class="stat-card">
          <div class="stat-value text-primary">{{ stats.bankCovered || 0 }}/{{ stats.bankTotal || 0 }}</div>
          <div class="stat-label">题库已刷</div>
        </el-card>
        <el-card shadow="hover" class="stat-card">
          <div class="stat-value text-success">{{ stats.correct }}</div>
          <div class="stat-label">答对</div>
        </el-card>
        <el-card shadow="hover" class="stat-card">
          <div class="stat-value text-danger">{{ stats.wrong }}</div>
          <div class="stat-label">答错</div>
        </el-card>
      </div>
      <div class="stats-row stats-row-3">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-value text-primary">{{ stats.rate }}%</div>
          <div class="stat-label">正确率</div>
        </el-card>
        <el-card shadow="hover" class="stat-card">
          <div class="stat-value text-gray">{{ formatStudyTime(stats.totalStudySeconds) }}</div>
          <div class="stat-label">刷题总时长</div>
        </el-card>
        <el-card shadow="hover" class="stat-card">
          <div class="stat-value text-gray">{{ stats.deletedWrong }}</div>
          <div class="stat-label">删除错题数</div>
        </el-card>
      </div>
    </div>

    <div v-loading="loading" class="history-list">
      <div
        v-for="item in list"
        :key="item.id"
        class="history-item card"
      >
        <div class="history-meta">
          <span class="subject-tag" :class="item.subject_code || 'ds'">
            {{ item.subject_name || '未知' }}
          </span>
          <span :class="item.is_correct ? 'result-correct' : 'result-wrong'">
            {{ item.is_correct ? '✅ 正确' : '❌ 错误' }}
          </span>
          <span class="time-ago">{{ timeAgo(item.created_at) }}</span>
          <el-button type="danger" size="small" link style="margin-left: auto;" @click="handleDelete(item)">
            删除
          </el-button>
        </div>
        <div class="history-content">
          <span v-if="item.display_number" class="question-num">第{{ item.display_number }}题</span>
          {{ item.content || item.question_content || '题目内容' }}
        </div>
        <div class="history-answer" v-if="!item.is_correct">
          <span>你的答案：<strong class="text-wrong">{{ item.user_answer }}</strong></span>
          <span>正确答案：<strong class="text-correct">{{ item.correct_answer }}</strong></span>
        </div>
        <div class="history-actions">
          <el-tag v-if="item.time_spent" size="small" type="info">
            用时 {{ formatDuration(item.time_spent) }}
          </el-tag>
          <el-button type="primary" size="small" @click="goToPractice(item)">
            再做一次
          </el-button>
          <el-button
            size="small"
            :type="item.is_favorited ? 'warning' : 'default'"
            plain
            @click="toggleFavorite(item)"
          >
            {{ item.is_favorited ? '已收藏' : '收藏' }}
          </el-button>
        </div>
      </div>

      <el-empty v-if="!loading && list.length === 0" description="还没有刷题记录，开始刷题吧！" />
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
        @current-change="fetchData"
        @size-change="handleSizeChange"
      />
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { getHistory, addFavorite, removeFavorite, deleteRecord, clearRecords } from '@/api/quiz'
import { SUBJECT_LIST } from '@/utils/constants'
import { timeAgo } from '@/utils/format'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Search } from '@element-plus/icons-vue'

const router = useRouter()
const list = ref([])
const total = ref(0)
const loading = ref(false)
const currentPage = ref(1)
const pageSize = ref(20)
const sortOrder = ref('created_at')

const filters = reactive({
  keyword: '',
  subject: '',
  result: '',
})

const stats = computed(() => {
  // 始终使用后端返回的全局数据（不受筛选条件影响）
  return {
    total: globalStats.value.total,
    correct: globalStats.value.correct,
    wrong: globalStats.value.wrong,
    rate: globalStats.value.total > 0 ? Math.round((globalStats.value.correct / globalStats.value.total) * 100) : 0,
    bankCovered: globalStats.value.distinct,
    bankTotal: globalStats.value.bankTotal,
    deletedWrong: globalStats.value.deletedWrong,
    totalStudySeconds: globalStats.value.totalStudySeconds,
  }
})

// 全局统计（从 API 返回，始终代表用户整体数据，不受筛选影响）
const globalStats = ref({
  total: 0,
  correct: 0,
  wrong: 0,
  distinct: 0,
  bankTotal: 0,
  deletedWrong: 0,
  totalStudySeconds: 0,
})

async function fetchData() {
  loading.value = true
  try {
    const params = {
      page: currentPage.value,
      page_size: pageSize.value,
      ordering: sortOrder.value,
    }
    if (filters.keyword) params.keyword = filters.keyword
    if (filters.subject) params.subject = filters.subject
    if (filters.result !== '') params.is_correct = filters.result

    const res = await getHistory(params)
    list.value = res.results || res || []
    total.value = res.total || res.count || list.value.length

    // 全局统计始终更新（不受筛选影响）
    globalStats.value = {
      total: res.stats_total || 0,
      correct: res.stats_correct || 0,
      wrong: res.stats_wrong || 0,
      distinct: res.stats_distinct || 0,
      bankTotal: res.bank_total || 0,
      deletedWrong: res.deleted_wrong_count || 0,
      totalStudySeconds: res.total_study_seconds || 0,
    }
  } catch {
    list.value = []
  } finally {
    loading.value = false
  }
}

function handleFilter() {
  currentPage.value = 1
  fetchData()
}

function handleSizeChange(size) {
  pageSize.value = size
  currentPage.value = 1
  fetchData()
}

function goToPractice(item) {
  const qid = item.question_id || item.id
  router.push({ name: 'Practice', params: { id: qid } })
}

async function toggleFavorite(item) {
  try {
    if (item.is_favorited) {
      await removeFavorite(item.question_id || item.id)
      item.is_favorited = false
      ElMessage.success('已取消收藏')
    } else {
      await addFavorite(item.question_id || item.id)
      item.is_favorited = true
      ElMessage.success('已添加收藏')
    }
  } catch {
    ElMessage.error('操作失败')
  }
}

async function handleDelete(item) {
  try {
    await ElMessageBox.confirm(
      '确定删除此条刷题记录？\n\n如该题无其他做错记录，对应的错题本记录也将同步删除。',
      '删除确认',
      { type: 'warning', confirmButtonText: '确认删除', cancelButtonText: '取消' }
    )
  } catch { return }

  try {
    await ElMessageBox.confirm('删除后将无法恢复，是否确认？', '再次确认', { type: 'warning' })
  } catch { return }

  try {
    const res = await deleteRecord(item.id)
    if (res.mistake_removed) {
      ElMessage.success('记录已删除，错题本记录已同步删除')
    } else {
      ElMessage.success('记录已删除')
    }
    fetchData()
  } catch {}
}

async function handleClearAll() {
  try {
    await ElMessageBox.confirm(
      '确定清空所有刷题记录？\n\n清空后所有答题历史将被永久删除，错题本也将同步清空。',
      '清空确认',
      { type: 'warning', confirmButtonText: '确认清空', cancelButtonText: '取消' }
    )
  } catch { return }

  try {
    await ElMessageBox.confirm('再次确认：删除后将无法恢复！', '再次确认', { type: 'warning' })
  } catch { return }

  try {
    const res = await clearRecords()
    ElMessage.success(`已清空，删除了${res.deleted_count || 0}条记录`)
    fetchData()
  } catch {}
}

function formatDuration(seconds) {
  if (!seconds) return '0秒'
  if (seconds < 60) return `${seconds}秒`
  const m = Math.floor(seconds / 60)
  const s = seconds % 60
  return s > 0 ? `${m}分${s}秒` : `${m}分钟`
}

function formatStudyTime(seconds) {
  if (!seconds) return '0秒'
  if (seconds < 60) return `${seconds}秒`
  const h = Math.floor(seconds / 3600)
  const m = Math.floor((seconds % 3600) / 60)
  const s = seconds % 60
  if (h > 0) {
    return m > 0 ? `${h}小时${m}分` : `${h}小时`
  }
  return s > 0 ? `${m}分${s}秒` : `${m}分钟`
}

onMounted(() => {
  fetchData()
})
</script>

<style scoped>
.history-page {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-md);
}

.page-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: var(--spacing-sm);
}

.page-header h2 {
  font-size: var(--font-size-xxl);
}

.filter-bar {
  display: flex;
  gap: var(--spacing-sm);
}

.stats-section {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-sm);
}

.stats-row {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: var(--spacing-md);
}

.stats-row-3 {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: var(--spacing-md);
}

@media (max-width: 1200px) {
  .stats-row {
    grid-template-columns: repeat(2, 1fr);
  }
  .stats-row-3 {
    grid-template-columns: repeat(3, 1fr);
  }
}

@media (max-width: 768px) {
  .stats-row,
  .stats-row-3 {
    grid-template-columns: repeat(2, 1fr);
  }
}

.stat-card {
  text-align: center;
}

.stat-value {
  font-size: 28px;
  font-weight: 700;
  color: var(--color-text-primary);
}

.stat-label {
  font-size: var(--font-size-sm);
  color: var(--color-text-secondary);
  margin-top: 4px;
}

.text-success { color: var(--color-success); }
.text-danger { color: var(--color-danger); }
.text-primary { color: var(--color-primary); }
.text-gray { color: var(--color-text-placeholder); }

.history-list {
  min-height: 200px;
}

.history-item {
  margin-bottom: var(--spacing-md);
}

.history-meta {
  display: flex;
  align-items: center;
  gap: var(--spacing-sm);
  margin-bottom: var(--spacing-sm);
  flex-wrap: wrap;
}

.result-correct { font-size: var(--font-size-xs); color: var(--color-success); }
.result-wrong { font-size: var(--font-size-xs); color: var(--color-danger); }
.time-ago { font-size: var(--font-size-xs); color: var(--color-text-placeholder); }
.question-num {
  font-weight: 600;
  color: var(--color-primary);
  margin-right: 6px;
  white-space: nowrap;
}

.history-content {
  font-size: var(--font-size-md);
  line-height: 1.6;
  margin-bottom: var(--spacing-sm);
}

.history-answer {
  display: flex;
  gap: var(--spacing-lg);
  font-size: var(--font-size-sm);
  color: var(--color-text-secondary);
  margin-bottom: var(--spacing-sm);
}

.text-correct { color: var(--color-success); }
.text-wrong { color: var(--color-danger); }

.history-actions {
  display: flex;
  gap: var(--spacing-sm);
  align-items: center;
}

.pagination-section {
  display: flex;
  justify-content: center;
  padding: var(--spacing-md) 0;
}
</style>
