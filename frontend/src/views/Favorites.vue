<template>
  <div class="favorites-page">
    <div class="page-header">
      <h2>收藏夹</h2>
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
        <el-select v-model="sortOrder" placeholder="排序" size="small" style="width: 130px" @change="handleFilter">
          <el-option label="题目顺序" value="display_number" />
          <el-option label="时间顺序" value="created_at" />
        </el-select>
        <el-button
          v-if="list.length > 0"
          type="danger"
          size="small"
          plain
          @click="handleClearAll"
        >
          清空收藏夹
        </el-button>
      </div>
    </div>

    <div v-loading="loading" class="fav-list">
      <div
        v-for="item in list"
        :key="item.id"
        class="fav-item card"
      >
        <div class="fav-meta">
          <span v-if="item.display_number" class="question-num-tag">第{{ item.display_number }}题</span>
          <span class="subject-tag" :class="item.subject_code || 'ds'">
            {{ item.subject_name || '未知' }}
          </span>
          <span class="difficulty-tag" :class="getDifficultyTag(item.difficulty)">
            {{ item.difficulty_display || '中等' }}
          </span>
        </div>
        <div class="fav-content">{{ item.question_content || item.content || '题目内容' }}</div>
        <div class="fav-actions">
          <el-button type="danger" size="small" plain @click="handleRemove(item)">
            取消收藏
          </el-button>
          <el-button type="primary" size="small" @click="goToPractice(item)">
            去做题
          </el-button>
        </div>
      </div>

      <el-empty v-if="!loading && list.length === 0" description="暂无收藏" />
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
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { getFavorites, removeFavorite, clearFavorites } from '@/api/quiz'
import { SUBJECT_LIST } from '@/utils/constants'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Search } from '@element-plus/icons-vue'

const router = useRouter()
const list = ref([])
const total = ref(0)
const loading = ref(false)
const currentPage = ref(1)
const pageSize = ref(20)

const filters = reactive({
  keyword: '',
  subject: '',
})

const sortOrder = ref('display_number')

function getDifficultyTag(difficulty) {
  const map = { 1: 'easy', 2: 'medium', 3: 'hard', 4: 'extreme' }
  return map[difficulty] || 'medium'
}

async function fetchData() {
  loading.value = true
  try {
    const params = { page: currentPage.value, page_size: pageSize.value }
    if (filters.keyword) params.keyword = filters.keyword
    if (filters.subject) params.subject = filters.subject
    params.ordering = sortOrder.value
    const res = await getFavorites(params)
    list.value = res.results || res || []
    total.value = res.total || res.count || list.value.length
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

async function handleRemove(item) {
  try {
    await ElMessageBox.confirm('确定取消收藏？', '提示', { type: 'warning' })
    await removeFavorite(item.question_id || item.id)
    ElMessage.success('已取消收藏')
    fetchData()
  } catch {}
}

async function handleClearAll() {
  try {
    await ElMessageBox.confirm(
      '确定清空所有收藏记录？\n\n删除后将无法恢复。',
      '清空确认',
      { type: 'warning', confirmButtonText: '确认清空', cancelButtonText: '取消' }
    )
  } catch { return }

  try {
    await ElMessageBox.confirm('再次确认：删除后将无法恢复！', '再次确认', { type: 'warning' })
  } catch { return }

  try {
    await clearFavorites()
    ElMessage.success('收藏夹已清空')
    fetchData()
  } catch {}
}

function goToPractice(item) {
  router.push({ name: 'Practice', params: { id: item.question_id || item.id } })
}

onMounted(() => {
  fetchData()
})
</script>

<style scoped>
.favorites-page {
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

.fav-list {
  min-height: 200px;
}

.fav-meta {
  display: flex;
  align-items: center;
  gap: var(--spacing-sm);
  margin-bottom: var(--spacing-sm);
}

.question-num-tag {
  font-weight: 600;
  color: var(--color-text-primary);
  background: var(--color-primary-bg);
  padding: 2px 8px;
  border-radius: var(--radius-sm);
  font-size: var(--font-size-xs);
  white-space: nowrap;
}

.fav-content {
  font-size: var(--font-size-md);
  line-height: 1.6;
  margin-bottom: var(--spacing-sm);
}

.fav-actions {
  display: flex;
  gap: var(--spacing-sm);
}

.pagination-section {
  display: flex;
  justify-content: center;
  padding: var(--spacing-md) 0;
}
</style>
