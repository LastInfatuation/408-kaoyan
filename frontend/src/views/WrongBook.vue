<template>
  <div class="wrong-page">
    <div class="page-header">
      <h2>错题本</h2>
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
        <el-select v-model="filters.mastered" placeholder="掌握状态" size="small" clearable style="width: 120px" @change="handleFilter">
          <el-option label="未掌握" :value="false" />
          <el-option label="已掌握" :value="true" />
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
          清空错题本
        </el-button>
      </div>
    </div>

    <div v-loading="loading" class="wrong-list">
      <div
        v-for="item in list"
        :key="item.id"
        class="wrong-item card"
      >
        <div class="wrong-meta">
          <span v-if="item.display_number" class="question-num-tag">第{{ item.display_number }}题</span>
          <span class="subject-tag" :class="item.subject_code || 'ds'">
            {{ item.subject_name || '未知' }}
          </span>
          <span :class="item.is_mastered ? 'mastered-tag' : 'unmastered-tag'">
            {{ item.is_mastered ? '✅ 已掌握' : '❌ 未掌握' }}
          </span>
          <span class="time-ago">{{ timeAgo(item.created_at) }}</span>
          <el-button type="danger" size="small" link style="margin-left: auto;" @click="handleDelete(item)">
            删除
          </el-button>
        </div>
        <div class="wrong-content">{{ item.question_content || '题目内容' }}</div>
        <div class="wrong-answer">
          <span>你的答案：<strong :class="item.is_correct ? 'text-correct' : 'text-wrong'">{{ item.user_answer }}</strong></span>
          <span>正确答案：<strong class="text-correct">{{ item.correct_answer }}</strong></span>
        </div>
        <div class="wrong-note" v-if="item.user_note">
          <el-icon><EditPen /></el-icon> {{ item.user_note }}
        </div>
        <div class="wrong-actions">
          <el-button
            v-if="!item.is_mastered"
            type="success"
            size="small"
            plain
            @click="markMastered(item)"
          >
            标记为已掌握
          </el-button>
          <el-button size="small" @click="openNoteDialog(item)">
            {{ item.user_note ? '编辑笔记' : '添加笔记' }}
          </el-button>
          <el-button type="primary" size="small" @click="goToPractice(item)">
            重新作答
          </el-button>
        </div>
      </div>

      <el-empty v-if="!loading && list.length === 0" description="暂无错题，继续保持！" />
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

    <!-- 笔记弹窗（Markdown版） -->
    <el-dialog v-model="noteDialogVisible" title="编辑笔记" width="520px">
      <div class="note-dialog-body">
        <div class="note-question-ref">
          第{{ editingItem?.display_number }}题 · {{ editingItem?.subject_name }}
        </div>
        <div class="editor-toolbar">
          <span class="toolbar-hint">支持 Markdown 语法</span>
          <el-tag size="small" type="info">代码块 ```python</el-tag>
        </div>
        <el-input
          v-model="noteContent"
          type="textarea"
          :rows="8"
          placeholder="写下你对这道题的理解...

支持 Markdown 语法：
- **加粗** *斜体*
- `行内代码`
- ```python 代码块```
- 列表、引用等"
          class="note-textarea"
        />
        <div class="note-preview markdown-body" v-if="noteContent" v-html="md.render(noteContent)" />
      </div>
      <template #footer>
        <el-button @click="noteDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="noteSaving" @click="saveNote">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { getWrongList, updateMistake, deleteMistake, clearMistakes, getQuestionNote, saveQuestionNote } from '@/api/quiz'
import { SUBJECT_LIST } from '@/utils/constants'
import { timeAgo } from '@/utils/format'
import { ElMessage, ElMessageBox } from 'element-plus'
import { EditPen, Search } from '@element-plus/icons-vue'
import MarkdownIt from 'markdown-it'
import hljs from 'highlight.js'

const router = useRouter()
const list = ref([])
const total = ref(0)
const loading = ref(false)
const currentPage = ref(1)
const pageSize = ref(20)

const filters = reactive({
  keyword: '',
  subject: '',
  mastered: '',
})

const sortOrder = ref('display_number')

const noteDialogVisible = ref(false)
const noteContent = ref('')
const editingItem = ref(null)
const noteSaving = ref(false)

const md = new MarkdownIt({
  html: false,
  linkify: true,
  typographer: true,
  highlight(str, lang) {
    if (lang && hljs.getLanguage(lang)) {
      try {
        return '<pre class="hljs"><code>' + hljs.highlight(str, { language: lang, ignoreIllegals: true }).value + '</code></pre>'
      } catch (_) {}
    }
    return '<pre class="hljs"><code>' + md.utils.escapeHtml(str) + '</code></pre>'
  },
})

async function fetchData() {
  loading.value = true
  try {
    const params = { page: currentPage.value, page_size: pageSize.value }
    if (filters.keyword) params.keyword = filters.keyword
    if (filters.subject) params.subject = filters.subject
    if (filters.mastered !== '') params.is_mastered = filters.mastered
    params.ordering = sortOrder.value

    const res = await getWrongList(params)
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

async function markMastered(item) {
  try {
    await updateMistake(item.id, { is_mastered: true })
    item.is_mastered = true
    ElMessage.success('已标记为掌握')
  } catch {}
}

async function handleDelete(item) {
  try {
    await ElMessageBox.confirm(
      `确定删除此题错题记录？\n\n删除后，刷题记录中所有此题的做错记录也将被删除，但做正确的记录不受影响。`,
      '删除确认',
      { type: 'warning', confirmButtonText: '确认删除', cancelButtonText: '取消' }
    )
  } catch { return }

  // 第二次确认
  try {
    await ElMessageBox.confirm('删除后将无法恢复，是否确认？', '再次确认', { type: 'warning' })
  } catch { return }

  try {
    const res = await deleteMistake(item.id)
    ElMessage.success(`已删除${res.deleted_records || 0}条刷题记录`)
    fetchData()
  } catch {}
}

async function handleClearAll() {
  try {
    await ElMessageBox.confirm(
      `确定清空所有错题本记录？\n\n清空后，所有错题的做错记录也将被删除。`,
      '清空确认',
      { type: 'warning', confirmButtonText: '确认清空', cancelButtonText: '取消' }
    )
  } catch { return }

  try {
    await ElMessageBox.confirm('删除后将无法恢复，是否确认？', '再次确认', { type: 'warning' })
  } catch { return }

  try {
    const res = await clearMistakes()
    ElMessage.success(`已清空，删除了${res.deleted_records || 0}条刷题记录`)
    fetchData()
  } catch {}
}

async function openNoteDialog(item) {
  editingItem.value = item
  noteDialogVisible.value = true
  const qid = item.question_id || item.id
  try {
    const res = await getQuestionNote(qid)
    noteContent.value = res.content || ''
  } catch {
    noteContent.value = ''
  }
}

async function saveNote() {
  if (!editingItem.value) return
  noteSaving.value = true
  const qid = editingItem.value.question_id || editingItem.value.id
  try {
    await saveQuestionNote(qid, noteContent.value)
    noteDialogVisible.value = false
    ElMessage.success('笔记已保存')
  } catch {
    ElMessage.error('保存失败')
  } finally {
    noteSaving.value = false
  }
}

function goToPractice(item) {
  const qid = item.question_id || item.id
  router.push({ name: 'Practice', params: { id: qid } })
}

onMounted(() => {
  fetchData()
})
</script>

<style scoped>
.wrong-page {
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

.wrong-list {
  min-height: 200px;
}

.wrong-meta {
  display: flex;
  align-items: center;
  gap: var(--spacing-sm);
  margin-bottom: var(--spacing-sm);
  flex-wrap: wrap;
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

.mastered-tag { font-size: var(--font-size-xs); color: var(--color-success); }
.unmastered-tag { font-size: var(--font-size-xs); color: var(--color-danger); }
.time-ago { font-size: var(--font-size-xs); color: var(--color-text-placeholder); }

.wrong-content {
  font-size: var(--font-size-md);
  line-height: 1.6;
  margin-bottom: var(--spacing-sm);
}

.wrong-answer {
  display: flex;
  gap: var(--spacing-lg);
  font-size: var(--font-size-sm);
  color: var(--color-text-secondary);
  margin-bottom: var(--spacing-sm);
}

.text-correct { color: var(--color-success); }
.text-wrong { color: var(--color-danger); }

/* 笔记弹窗 */
.note-dialog-body {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-sm);
}

.note-question-ref {
  font-size: var(--font-size-xs);
  color: var(--color-text-placeholder);
  padding-bottom: var(--spacing-xs);
  border-bottom: 1px solid var(--color-border-lighter);
}

.editor-toolbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.toolbar-hint {
  font-size: var(--font-size-xs);
  color: var(--color-text-placeholder);
}

.note-textarea {
  font-family: 'Consolas', 'Monaco', monospace;
  font-size: 14px;
}

.note-preview {
  font-size: 14px;
  line-height: 1.6;
  padding: var(--spacing-sm);
  background: var(--color-bg);
  border-radius: var(--radius-md);
  max-height: 180px;
  overflow-y: auto;
}

.note-preview :deep(p) { margin: 4px 0; }
.note-preview :deep(code) {
  background: var(--color-bg-white);
  padding: 2px 5px;
  border-radius: 4px;
  font-size: 13px;
  color: var(--color-primary);
}
.note-preview :deep(pre) {
  background: #1e1e1e;
  border-radius: 6px;
  padding: 10px;
  overflow-x: auto;
}
.note-preview :deep(pre code) {
  background: transparent;
  color: #d4d4d4;
  padding: 0;
}

.wrong-note {
  font-size: var(--font-size-sm);
  color: var(--color-text-regular);
  background: var(--color-bg);
  padding: 8px 12px;
  border-radius: var(--radius-sm);
  margin-bottom: var(--spacing-sm);
  display: flex;
  align-items: flex-start;
  gap: 6px;
}

.wrong-actions {
  display: flex;
  gap: var(--spacing-sm);
}

.pagination-section {
  display: flex;
  justify-content: center;
  padding: var(--spacing-md) 0;
}
</style>
