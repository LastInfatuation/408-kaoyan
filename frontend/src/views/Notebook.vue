<template>
  <div class="notebook-page">
    <div class="page-header">
      <h2>笔记本</h2>
    </div>

    <el-tabs v-model="activeTab" class="notebook-tabs">
      <!-- 题目笔记 -->
      <el-tab-pane label="题目笔记" name="question">
        <div class="filter-bar">
          <el-input
            v-model="filters.keyword"
            placeholder="搜索笔记内容..."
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
            <el-option label="最近修改" value="updated_at" />
            <el-option label="最近创建" value="created_at" />
            <el-option label="题目顺序" value="display_number" />
          </el-select>
        </div>

        <div v-loading="loading" class="notes-list">
          <div v-for="note in list" :key="note.id" class="note-card card">
            <div class="note-header">
              <div class="note-meta">
                <span class="subject-tag" :class="note.subject_code || 'ds'">
                  {{ note.subject_name || '未知' }}
                </span>
                <span class="note-title">
                  第{{ note.display_number || '?' }}题
                </span>
                <span class="time-ago">{{ timeAgo(note.updated_at) }}</span>
              </div>
              <div class="note-actions">
                <el-button type="primary" size="small" link @click="goToQuestion(note)">查看题目</el-button>
                <el-button type="primary" size="small" link @click="openEditor(note)">编辑</el-button>
                <el-button type="danger" size="small" link @click="handleDelete(note)">删除</el-button>
              </div>
            </div>
            <div class="note-preview markdown-body" v-html="renderMarkdown(note.content)" />
          </div>
          <el-empty v-if="!loading && list.length === 0" description="还没有题目笔记，做题时添加吧" />
        </div>
      </el-tab-pane>

      <!-- 随笔 -->
      <el-tab-pane label="随笔" name="essay">
        <div class="filter-bar">
          <el-input
            v-model="essayFilters.keyword"
            placeholder="搜索随笔..."
            size="small"
            clearable
            style="width: 200px"
            @clear="handleEssayFilter"
            @keyup.enter="handleEssayFilter"
          >
            <template #prefix>
              <el-icon><Search /></el-icon>
            </template>
          </el-input>
          <el-select v-model="essaySortOrder" placeholder="排序" size="small" style="width: 130px" @change="handleEssayFilter">
            <el-option label="最近修改" value="updated_at" />
            <el-option label="最近创建" value="created_at" />
          </el-select>
          <el-button type="primary" size="small" style="margin-left: auto;" @click="openNewEssay">
            新建随笔
          </el-button>
        </div>

        <div v-loading="essayLoading" class="notes-list">
          <div v-for="note in essayList" :key="note.id" class="note-card card">
            <div class="note-header">
              <div class="note-meta">
                <span class="note-title essay-title">{{ note.title || '无标题随笔' }}</span>
                <span class="time-ago">{{ timeAgo(note.updated_at) }}</span>
              </div>
              <div class="note-actions">
                <el-button type="primary" size="small" link @click="openEditor(note)">编辑</el-button>
                <el-button type="danger" size="small" link @click="handleDeleteEssay(note)">删除</el-button>
              </div>
            </div>
            <div class="note-preview markdown-body" v-html="renderMarkdown(note.content)" />
          </div>
          <el-empty v-if="!essayLoading && essayList.length === 0" description="还没有随笔，开始记录吧" />
        </div>
      </el-tab-pane>
    </el-tabs>

    <!-- 分页 -->
    <div v-if="activeTab === 'question' && total > 0" class="pagination-section">
      <el-pagination
        v-model:current-page="currentPage"
        v-model:page-size="pageSize"
        :page-sizes="[10, 20, 50]"
        :total="total"
        layout="total, sizes, prev, pager, next"
        background
        @current-change="fetchNotes"
        @size-change="handleSizeChange"
      />
    </div>
    <div v-if="activeTab === 'essay' && essayTotal > 0" class="pagination-section">
      <el-pagination
        v-model:current-page="essayCurrentPage"
        v-model:page-size="essayPageSize"
        :page-sizes="[10, 20, 50]"
        :total="essayTotal"
        layout="total, sizes, prev, pager, next"
        background
        @current-change="fetchEssays"
        @size-change="handleEssaySizeChange"
      />
    </div>

    <!-- 随笔编辑器对话框 -->
    <el-dialog
      v-model="essayDialogVisible"
      :title="editingNote ? '编辑随笔' : '新建随笔'"
      width="680px"
      :close-on-click-modal="false"
      destroy-on-close
    >
      <div class="essay-editor">
        <el-input
          v-model="editorTitle"
          placeholder="随笔标题（可选）"
          size="large"
          class="essay-title-input"
        />
        <el-input
          v-model="editorContent"
          type="textarea"
          :rows="14"
          placeholder="写下你的随笔..."
          class="note-textarea"
        />
      </div>
      <template #footer>
        <el-button @click="essayDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="saving" @click="saveEssay">保存</el-button>
      </template>
    </el-dialog>

    <!-- 题目笔记编辑器抽屉 -->
    <el-drawer
      v-model="drawerVisible"
      title="编辑笔记"
      size="500px"
      direction="rtl"
    >
      <div class="editor-area">
        <el-input
          v-model="editorContent"
          type="textarea"
          :rows="12"
          placeholder="写下你的笔记..."
          class="note-textarea"
        />
        <div class="editor-footer">
          <el-button @click="drawerVisible = false">取消</el-button>
          <el-button type="primary" :loading="saving" @click="saveNote">保存</el-button>
        </div>
      </div>
    </el-drawer>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { getNotes, createNote, updateNote, deleteNote } from '@/api/quiz'
import { SUBJECT_LIST } from '@/utils/constants'
import { timeAgo } from '@/utils/format'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Search } from '@element-plus/icons-vue'
import MarkdownIt from 'markdown-it'
import hljs from 'highlight.js'

const router = useRouter()

// markdown-it 配置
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

function renderMarkdown(content) {
  if (!content) return '<p style="color:#999;font-size:13px;">暂无内容</p>'
  return md.render(content)
}

// ============ 题目笔记 ============
const activeTab = ref('question')
const loading = ref(false)
const list = ref([])
const total = ref(0)
const currentPage = ref(1)
const pageSize = ref(20)
const sortOrder = ref('updated_at')

const filters = reactive({
  keyword: '',
  subject: '',
})

async function fetchNotes() {
  loading.value = true
  try {
    const params = {
      type: 'question',
      page: currentPage.value,
      page_size: pageSize.value,
      ordering: sortOrder.value,
    }
    if (filters.keyword) params.keyword = filters.keyword
    if (filters.subject) params.subject = filters.subject

    const res = await getNotes(params)
    list.value = res.results || []
    total.value = res.total || 0
  } catch {
    list.value = []
  } finally {
    loading.value = false
  }
}

function handleFilter() {
  currentPage.value = 1
  fetchNotes()
}

function handleSizeChange(size) {
  pageSize.value = size
  currentPage.value = 1
  fetchNotes()
}

// ============ 随笔 ============
const essayLoading = ref(false)
const essayList = ref([])
const essayTotal = ref(0)
const essayCurrentPage = ref(1)
const essayPageSize = ref(20)
const essaySortOrder = ref('updated_at')

const essayFilters = reactive({ keyword: '' })

async function fetchEssays() {
  essayLoading.value = true
  try {
    const params = {
      type: 'essay',
      page: essayCurrentPage.value,
      page_size: essayPageSize.value,
      ordering: essaySortOrder.value,
    }
    if (essayFilters.keyword) params.keyword = essayFilters.keyword

    const res = await getNotes(params)
    essayList.value = res.results || []
    essayTotal.value = res.total || 0
  } catch {
    essayList.value = []
  } finally {
    essayLoading.value = false
  }
}

function handleEssayFilter() {
  essayCurrentPage.value = 1
  fetchEssays()
}

function handleEssaySizeChange(size) {
  essayPageSize.value = size
  essayCurrentPage.value = 1
  fetchEssays()
}

// ============ 编辑器 ============
const drawerVisible = ref(false)
const essayDialogVisible = ref(false)
const editingNote = ref(null)
const editorTitle = ref('')
const editorContent = ref('')
const saving = ref(false)

function openEditor(note) {
  editingNote.value = note
  editorTitle.value = note.title || ''
  editorContent.value = note.content || ''
  // 随笔用对话框，题目笔记用抽屉
  if (note.note_type === 'essay' || note.title !== undefined) {
    essayDialogVisible.value = true
  } else {
    drawerVisible.value = true
  }
}

function openNewEssay() {
  editingNote.value = null
  editorTitle.value = ''
  editorContent.value = ''
  essayDialogVisible.value = true
}

async function saveNote() {
  if (!editorContent.value.trim()) {
    ElMessage.warning('笔记内容不能为空')
    return
  }
  saving.value = true
  try {
    const data = {
      note_type: 'question',
      content: editorContent.value,
    }
    if (editingNote.value) {
      await updateNote(editingNote.value.id, data)
      ElMessage.success('笔记已更新')
    } else {
      await createNote(data)
      ElMessage.success('笔记已保存')
    }
    drawerVisible.value = false
    fetchNotes()
  } catch {
    ElMessage.error('保存失败')
  } finally {
    saving.value = false
  }
}

async function saveEssay() {
  if (!editorContent.value.trim()) {
    ElMessage.warning('随笔内容不能为空')
    return
  }
  saving.value = true
  try {
    const data = {
      note_type: 'essay',
      content: editorContent.value,
      title: editorTitle.value || null,
    }
    if (editingNote.value) {
      await updateNote(editingNote.value.id, data)
      ElMessage.success('随笔已更新')
    } else {
      await createNote(data)
      ElMessage.success('随笔已保存')
    }
    essayDialogVisible.value = false
    fetchEssays()
  } catch {
    ElMessage.error('保存失败')
  } finally {
    saving.value = false
  }
}

async function handleDelete(note) {
  try {
    await ElMessageBox.confirm('确定删除这条笔记？删除后无法恢复。', '删除笔记', { type: 'warning' })
  } catch { return }
  try {
    await deleteNote(note.id)
    ElMessage.success('已删除')
    fetchNotes()
  } catch {}
}

async function handleDeleteEssay(note) {
  try {
    await ElMessageBox.confirm('确定删除这篇随笔？删除后无法恢复。', '删除随笔', { type: 'warning' })
  } catch { return }
  try {
    await deleteNote(note.id)
    ElMessage.success('已删除')
    fetchEssays()
  } catch {}
}

function goToQuestion(note) {
  if (note.cs_question_id) {
    router.push({ name: 'Practice', params: { id: note.cs_question_id } })
  }
}

onMounted(() => {
  fetchNotes()
})
</script>

<style scoped>
.notebook-page {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-md);
}

.page-header h2 {
  font-size: var(--font-size-xxl);
}

.notebook-tabs {
  margin-bottom: var(--spacing-sm);
}

.filter-bar {
  display: flex;
  gap: var(--spacing-sm);
  align-items: center;
  flex-wrap: wrap;
  margin-bottom: var(--spacing-md);
}

.notes-list {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-md);
}

.note-card {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-sm);
}

.note-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: var(--spacing-sm);
  flex-wrap: wrap;
}

.note-meta {
  display: flex;
  align-items: center;
  gap: var(--spacing-sm);
}

.note-title {
  font-weight: 600;
  font-size: var(--font-size-md);
  color: var(--color-text-primary);
}

.essay-title {
  font-size: var(--font-size-lg);
}

.note-actions {
  display: flex;
  gap: var(--spacing-xs);
  align-items: center;
}

.time-ago {
  font-size: var(--font-size-xs);
  color: var(--color-text-placeholder);
}

.note-preview {
  font-size: var(--font-size-sm);
  color: var(--color-text-regular);
  line-height: 1.6;
}

/* markdown 样式 */
:deep(.markdown-body) {
  font-size: 14px;
  line-height: 1.6;
}
:deep(.markdown-body p) {
  margin: 4px 0;
}
:deep(.markdown-body code) {
  background: var(--color-bg);
  padding: 2px 6px;
  border-radius: 4px;
  font-size: 13px;
  color: var(--color-primary);
}
:deep(.markdown-body pre) {
  background: #1e1e1e;
  border-radius: 6px;
  padding: 12px;
  overflow-x: auto;
  margin: 8px 0;
}
:deep(.markdown-body pre code) {
  background: transparent;
  color: #d4d4d4;
  padding: 0;
}
:deep(.hljs) {
  background: transparent;
  padding: 0;
}

.pagination-section {
  display: flex;
  justify-content: center;
  padding: var(--spacing-md) 0;
}

/* 抽屉编辑器 */
.editor-area {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-md);
  padding: 0 var(--spacing-md);
  height: 100%;
}

/* 随笔对话框编辑器 */
.essay-editor {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-md);
}

.essay-title-input {
  font-size: 18px;
  font-weight: 600;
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
  flex: 1;
  font-family: 'Consolas', 'Monaco', monospace;
  font-size: 14px;
}

.editor-footer {
  display: flex;
  justify-content: flex-end;
  gap: var(--spacing-sm);
  padding-top: var(--spacing-sm);
}
</style>
