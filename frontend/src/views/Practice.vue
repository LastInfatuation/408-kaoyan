<template>
  <div class="practice-page">
    <!-- 顶部栏 -->
    <div class="practice-header">
      <el-button text @click="goBack">
        <el-icon><ArrowLeft /></el-icon> 返回
      </el-button>
      <div class="progress-info">
        <span>{{ bankCovered }} / {{ bankTotal }}</span>
        <el-progress
          :percentage="bankTotal > 0 ? (bankCovered / bankTotal * 100) : 0"
          :stroke-width="6"
          :show-text="false"
          style="width: 200px; margin-left: 12px;"
        />
      </div>
      <div class="timer">
        <el-icon><Timer /></el-icon>
        <span>{{ formatTime(timerSeconds) }}</span>
      </div>
    </div>

    <!-- 加载中 -->
    <div v-if="loading" class="loading-section" v-loading="true" style="min-height: 400px;"></div>

    <!-- 题目区域 -->
    <div v-if="!loading && quiz.currentQuestion" class="question-section">
      <!-- 题号 -->
      <div class="question-number">
        <span>第 {{ quiz.currentIndex + 1 }} 题</span>
        <span class="total-hint">（共 {{ quiz.questions.length }} 题）</span>
      </div>

      <!-- 题目信息 -->
      <div class="question-info">
        <div class="question-meta">
          <span class="subject-tag" :class="getSubjectCode(quiz.currentQuestion.subject_name)">
            {{ quiz.currentQuestion.subject_name }}
          </span>
          <span class="difficulty-tag" :class="getDifficultyTag(quiz.currentQuestion.difficulty)">
            {{ quiz.currentQuestion.difficulty_display }}
          </span>
          <span class="type-badge">{{ quiz.currentQuestion.question_type_display }}</span>
          <el-tag v-if="!quiz.currentQuestion.is_free" type="warning" size="small">VIP</el-tag>
        </div>
      </div>

      <!-- 题目内容 -->
      <div class="question-content card">
        <div class="content-text">{{ quiz.currentQuestion.content }}</div>

        <!-- 判断题：特殊 UI -->
        <div v-if="quiz.currentQuestion.question_type === JUDGE_TYPE && !quiz.showResult" class="judge-options">
          <div
            class="judge-btn judge-correct"
            :class="{ selected: quiz.selectedOption === 'T' }"
            @click="quiz.selectOption('T')"
          >
            <span class="judge-icon">✓</span>
            <span>正确（True）</span>
          </div>
          <div
            class="judge-btn judge-wrong"
            :class="{ selected: quiz.selectedOption === 'F' }"
            @click="quiz.selectOption('F')"
          >
            <span class="judge-icon">✗</span>
            <span>错误（False）</span>
          </div>
        </div>

        <!-- 普通选择题 + 判断题结果展示 -->
        <div v-else-if="quiz.currentQuestion.question_type === JUDGE_TYPE && quiz.showResult" class="judge-result">
          <div class="judge-answer-row">
            <span class="answer-label">你的答案：</span>
            <span :class="quiz.selectedOption === 'T' ? 'text-success' : 'text-danger'">
              {{ quiz.selectedOption === 'T' ? '正确' : '错误' }}
            </span>
          </div>
          <div class="judge-answer-row">
            <span class="answer-label">正确答案：</span>
            <span class="text-success">{{ quiz.correctAnswer === 'T' ? '正确' : '错误' }}</span>
          </div>
        </div>

        <!-- 填空题输入框 -->
        <div v-if="quiz.currentQuestion.question_type === FILL_TYPE" class="fill-input-container">
          <el-input
            v-model="fillAnswer"
            type="textarea"
            :rows="4"
            placeholder="请输入答案..."
            :disabled="quiz.showResult"
          />
          <div v-if="quiz.showResult" class="judge-result" style="margin-top: 16px;">
            <div class="judge-answer-row">
              <span class="answer-label">你的答案：</span>
              <span :class="quiz.isCorrect ? 'text-success' : 'text-danger'">{{ fillAnswer }}</span>
            </div>
            <div class="judge-answer-row">
              <span class="answer-label">正确答案：</span>
              <span class="text-success">{{ quiz.correctAnswer }}</span>
            </div>
          </div>
        </div>

        <!-- 选项（普通选择题，排除填空题） -->
        <div class="options-list" v-if="quiz.currentQuestion.question_type !== JUDGE_TYPE && quiz.currentQuestion.question_type !== FILL_TYPE">
          <div
            v-for="(text, key) in quiz.currentQuestion.options"
            :key="key"
            class="option-item"
            :class="{
              selected: isSelected(key),
              correct: quiz.showResult && key === quiz.correctAnswer,
              wrong: quiz.showResult && isSelected(key) && !quiz.isCorrect,
            }"
            @click="quiz.selectOption(key)"
          >
            <span class="option-key">{{ key }}</span>
            <span class="option-text">{{ text }}</span>
            <!-- 多选题已选标记 -->
            <span v-if="quiz.isMultipleChoice && quiz.selectedOptions.includes(key)" class="multi-check">✓</span>
            <el-icon v-if="quiz.showResult && key === quiz.correctAnswer" class="option-icon correct-icon">
              <CircleCheck />
            </el-icon>
            <el-icon v-if="quiz.showResult && isSelected(key) && !quiz.isCorrect" class="option-icon wrong-icon">
              <CircleClose />
            </el-icon>
          </div>
        </div>

        <!-- 多选题提示 -->
        <div v-if="quiz.isMultipleChoice && !quiz.showResult" class="multi-hint">
          <el-icon><InfoFilled /></el-icon>
          本题为多选题，可选择多个正确答案
        </div>
      </div>

      <!-- 操作按钮 -->
      <div class="action-bar">
        <el-button
          v-if="!quiz.showResult"
          type="primary"
          size="large"
          :disabled="!canSubmit"
          :loading="quiz.submitting"
          @click="handleSubmit"
          style="min-width: 160px"
        >
          提交答案
        </el-button>
        <template v-else>
          <div class="result-actions">
            <el-button
              type="warning"
              plain
              :icon="quiz.isFavorited ? 'StarFilled' : 'Star'"
              @click="quiz.toggleFavorite()"
            >
              {{ quiz.isFavorited ? '已收藏' : '收藏' }}
            </el-button>
            <el-button
              type="primary"
              size="large"
              @click="handleNext"
            >
              {{ quiz.isLastQuestion ? '完成练习' : '下一题' }}
              <el-icon><ArrowRight /></el-icon>
            </el-button>
          </div>
        </template>
      </div>

      <!-- 结果面板 -->
      <div v-if="quiz.showResult" class="result-panel">
        <div class="result-banner card" :class="quiz.isCorrect ? 'correct' : 'wrong'">
          <el-icon :size="24">
            <CircleCheck v-if="quiz.isCorrect" />
            <CircleClose v-else />
          </el-icon>
          <span>{{ quiz.isCorrect ? '回答正确！' : '回答错误' }}</span>
        </div>

        <!-- 解析 -->
        <div v-if="quiz.analysis" class="analysis-card card">
          <h4>解析</h4>
          <div class="analysis-text">{{ quiz.analysis }}</div>
        </div>

      </div>

      <!-- 练习统计 -->
      <div v-if="quiz.sessionStats.total > 0" class="session-stats card">
        <span>本次练习：共 {{ quiz.sessionStats.total }} 题，
          <span style="color: var(--color-success);">正确 {{ quiz.sessionStats.correct }}</span>，
          <span style="color: var(--color-danger);">错误 {{ quiz.sessionStats.wrong }}</span>，
          正确率 {{ formatPercent(quiz.sessionStats.correct / quiz.sessionStats.total) }}
        </span>
      </div>

      <!-- 笔记入口 -->
      <div class="note-entry">
        <el-button
          :type="noteSaved ? 'warning' : 'default'"
          :icon="Notebook"
          plain
          @click="openNoteDrawer"
        >
          {{ noteSaved ? '查看笔记' : '添加笔记' }}
        </el-button>
      </div>
    </div>

    <!-- 笔记抽屉 -->
    <el-drawer
      v-model="noteDrawerVisible"
      title="题目笔记"
      size="480px"
      direction="rtl"
    >
      <div class="note-drawer-body">
        <div class="note-question-ref">
          第{{ quiz.currentQuestion?.display_number }}题 · {{ quiz.currentQuestion?.subject_name }}
        </div>
        <div class="editor-toolbar">
          <span class="toolbar-hint">支持 Markdown</span>
          <el-tag size="small" type="info">代码块 ```python</el-tag>
        </div>
        <el-input
          v-model="noteContent"
          type="textarea"
          :rows="10"
          placeholder="写下你对这道题的理解、难点、技巧...

支持 Markdown 语法：
- **加粗** *斜体*
- `行内代码`
- ```python
  代码块
  ```
- 列表、引用等"
          class="note-textarea"
        />
        <div class="note-preview markdown-body" v-if="noteContent" v-html="md.render(noteContent)" />
        <div class="note-footer">
          <el-button @click="noteDrawerVisible = false">关闭</el-button>
          <el-button type="primary" :loading="noteSaving" @click="saveNote">保存笔记</el-button>
        </div>
      </div>
    </el-drawer>

    <!-- 无题目 -->
    <el-empty v-if="!loading && !quiz.currentQuestion" description="请先从题库选择题目">
      <el-button type="primary" @click="$router.push('/bank')">去题库</el-button>
    </el-empty>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useQuizStore } from '@/stores/quiz'
import { useTimer } from '@/composables/useTimer'
import { getQuestions, getQuestionAnswer } from '@/api/questions'
import { getHistory } from '@/api/quiz'
import { SUBJECTS } from '@/utils/constants'
import { formatTime, formatPercent } from '@/utils/format'
import {
  ArrowLeft, ArrowRight, Timer, CircleCheck, CircleClose,
  Star, Notebook, InfoFilled,
} from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getQuestionNote, saveQuestionNote } from '@/api/quiz'
import MarkdownIt from 'markdown-it'
import hljs from 'highlight.js'

// 题目类型标识
const JUDGE_TYPE = 'judge'
const MULTIPLE_TYPE = 'multiple'
const FILL_TYPE = 'fill'

const route = useRoute()
const router = useRouter()
const quiz = useQuizStore()
const { seconds: timerSeconds, start, stop, reset } = useTimer()

const loading = ref(true)
const bankCovered = ref(0)
const bankTotal = ref(0)

// 笔记抽屉
const noteDrawerVisible = ref(false)
const noteContent = ref('')
const noteSaved = ref('')
const noteLoading = ref(false)
const noteSaving = ref(false)
const fillAnswer = ref('')  // 填空题答案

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

const canSubmit = computed(() => {
  const qType = quiz.currentQuestion?.question_type
  if (qType === FILL_TYPE) {
    return !!fillAnswer.value.trim()
  }
  if (qType === JUDGE_TYPE) {
    return !!quiz.selectedOption
  }
  // 普通选择题
  return quiz.isMultipleChoice
    ? quiz.selectedOptions.length > 0
    : !!quiz.selectedOption
})

// 兼容旧名称
const hasSelected = canSubmit

function isSelected(key) {
  if (quiz.isMultipleChoice) {
    return quiz.selectedOptions.includes(key)
  }
  return quiz.selectedOption === key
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

// 提交答案（带计时）
async function handleSubmit() {
  const timeSpent = typeof timerSeconds === 'number' ? timerSeconds : timerSeconds.value
  const userAnswer = quiz.currentQuestion?.question_type === FILL_TYPE ? fillAnswer.value : null
  await quiz.submit(timeSpent, userAnswer)
}

function handleNext() {
  if (!quiz.nextQuestion()) {
    // 完成练习
    ElMessageBox.alert(
      `练习完成！\n共 ${quiz.sessionStats.total} 题，正确 ${quiz.sessionStats.correct} 题，正确率 ${formatPercent(quiz.sessionStats.correct / quiz.sessionStats.total)}`,
      '练习结束',
      { confirmButtonText: '返回题库' }
    ).then(() => {
      router.push('/bank')
    }).catch(() => {})
  }
  // 切换题目时重置填空答案和笔记状态
  fillAnswer.value = ''
  noteContent.value = ''
  noteSaved.value = ''
  reset()
  start()
}

function goBack() {
  stop()
  // 如果已选答案但未提交，提交答题记录（带当前用时）
  if (hasSelected.value && !quiz.showResult) {
    const timeSpent = typeof timerSeconds === 'number' ? timerSeconds : timerSeconds.value
    quiz.submit(timeSpent).then(() => {
      router.push('/bank')
    })
  } else {
    router.push('/bank')
  }
}

// ============ 笔记相关 ============
async function openNoteDrawer() {
  noteDrawerVisible.value = true
  if (!quiz.currentQuestion) return

  noteLoading.value = true
  try {
    const res = await getQuestionNote(quiz.currentQuestion.id)
    noteContent.value = res.content || ''
    noteSaved.value = noteContent.value
  } catch {
    noteContent.value = ''
    noteSaved.value = ''
  } finally {
    noteLoading.value = false
  }
}

async function saveNote() {
  if (!quiz.currentQuestion) return
  noteSaving.value = true
  try {
    await saveQuestionNote(quiz.currentQuestion.id, noteContent.value)
    noteSaved.value = noteContent.value
    ElMessage.success('笔记已保存')
  } catch {
    ElMessage.error('保存失败')
  } finally {
    noteSaving.value = false
  }
}

// 键盘快捷键
function handleKeydown(e) {
  if (quiz.showResult) {
    if (e.key === 'ArrowRight' || e.key === 'Enter') {
      handleNext()
    }
    return
  }

  const keyMap = { '1': 'A', '2': 'B', '3': 'C', '4': 'D', 'a': 'A', 'b': 'B', 'c': 'C', 'd': 'D' }
  const option = keyMap[e.key.toLowerCase()]
  if (option && quiz.currentQuestion?.options?.[option]) {
    quiz.selectOption(option)
  }

  if (e.key === 'Enter' && hasSelected.value) {
    quiz.submit()
  }
}

onMounted(async () => {
  const questionId = route.params.id
  // ── 从 URL 读取参数（来自 QuestionBank.vue 的 goToPractice）──
  const query = route.query
  const filters = {
    subject:    query.subject    || '',
    difficulty: query.difficulty || '',
    type:       query.type       || '',
    source:     query.source     || '',
    keyword:    query.keyword    || '',
  }
  // page：QuestionBank 当前页；localIndex：题目在当前页内的索引（从0起）
  const targetPage    = parseInt(query.page        || '1', 10)
  const localIndex    = parseInt(query.localIndex   || '0', 10)

  try {
    // ── 加载目标页的题目列表 ──
    // 注意：这里用 targetPage 加载对应页（第1页 / 第2页……），而非硬编码 page=1
    const [questionsRes, historyRes] = await Promise.all([
      getQuestions({ ...filters, page: targetPage, page_size: 60 }),
      getHistory({ page: 1 }).catch(() => null),
    ])

    const allQuestions = questionsRes.results || []

    // ── 精确定位题目 ──
    // 优先：在列表中用题目 ID 查找（最可靠）
    const idIdx = allQuestions.findIndex(q => q.id === Number(questionId))
    let safeIndex = -1
    if (idIdx > -1) {
      // ID 命中 → 使用 ID 的索引（应与 localIndex 一致）
      safeIndex = idIdx
    } else {
      // ID 未命中（筛选条件已变，列表不含该题）→ 用 localIndex 尝试定位
      safeIndex = Math.min(localIndex, allQuestions.length - 1)
      if (safeIndex >= 0) {
        console.warn(`[Practice] 题目 ID=${questionId} 不在当前页(${targetPage})列表中，fallback 到 localIndex=${safeIndex}`)
      }
    }

    // 更新进度条
    if (historyRes) {
      bankCovered.value = historyRes.stats_distinct || 0
      bankTotal.value   = historyRes.bank_total     || allQuestions.length
    } else {
      bankCovered.value = 0
      bankTotal.value   = allQuestions.length
    }

    // ── 重置答题状态 ──
    quiz.questions          = allQuestions
    quiz.currentIndex       = safeIndex >= 0 ? safeIndex : 0
    quiz.currentQuestion    = allQuestions[safeIndex >= 0 ? safeIndex : 0] || null
    quiz.selectedOption     = ''
    quiz.selectedOptions    = []
    quiz.showResult         = false
    quiz.isCorrect          = false
    quiz.correctAnswer      = ''
    quiz.analysis           = ''
    quiz.isFavorited        = false
    quiz.sessionStats       = { total: 0, correct: 0, wrong: 0 }
  } catch {
    // 加载失败
  } finally {
    loading.value = false
  }

  start()
  window.addEventListener('keydown', handleKeydown)
})

onUnmounted(() => {
  stop()
  window.removeEventListener('keydown', handleKeydown)
})

// 监听答题状态
watch(() => quiz.showResult, (val) => {
  if (val) {
    stop()
  }
})
</script>

<style scoped>
.practice-page {
  max-width: 800px;
  margin: 0 auto;
  display: flex;
  flex-direction: column;
  gap: var(--spacing-md);
}

.practice-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: var(--spacing-sm) 0;
}

.question-number {
  font-size: var(--font-size-md);
  color: var(--color-text-secondary);
  margin-bottom: var(--spacing-sm);
}

.question-number span:first-child {
  font-weight: 600;
  color: var(--color-text-primary);
}

.total-hint {
  font-size: var(--font-size-sm);
}

.progress-info {
  display: flex;
  align-items: center;
  font-size: var(--font-size-md);
  color: var(--color-text-secondary);
}

.timer {
  display: flex;
  align-items: center;
  gap: 4px;
  color: var(--color-text-secondary);
  font-size: var(--font-size-md);
  font-variant-numeric: tabular-nums;
}

.question-meta {
  display: flex;
  align-items: center;
  gap: var(--spacing-sm);
  margin-bottom: var(--spacing-sm);
}

.type-badge {
  font-size: var(--font-size-xs);
  color: var(--color-text-secondary);
  background: var(--color-bg);
  padding: 2px 6px;
  border-radius: var(--radius-sm);
}

.content-text {
  font-size: var(--font-size-lg);
  line-height: 1.8;
  margin-bottom: var(--spacing-lg);
}

/* 选项 */
.options-list {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-sm);
}

.option-item {
  display: flex;
  align-items: center;
  gap: var(--spacing-md);
  padding: 12px 16px;
  border: 2px solid var(--color-border-lighter);
  border-radius: var(--radius-md);
  cursor: pointer;
  transition: all var(--transition-fast);
}

.option-item:hover {
  border-color: var(--color-primary-light);
  background: var(--color-primary-bg);
}

.option-item.selected {
  border-color: var(--color-primary);
  background: var(--color-primary-bg);
}

.option-item.correct {
  border-color: var(--color-success);
  background: #f0f9eb;
}

.option-item.wrong {
  border-color: var(--color-danger);
  background: #fef0f0;
}

.option-key {
  width: 28px;
  height: 28px;
  border-radius: var(--radius-round);
  background: var(--color-bg);
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 600;
  font-size: var(--font-size-sm);
  flex-shrink: 0;
}

.selected .option-key {
  background: var(--color-primary);
  color: #fff;
}

.correct .option-key {
  background: var(--color-success);
  color: #fff;
}

.wrong .option-key {
  background: var(--color-danger);
  color: #fff;
}

.option-text {
  flex: 1;
  font-size: var(--font-size-md);
  line-height: 1.6;
}

.option-icon {
  font-size: 18px;
}

.correct-icon { color: var(--color-success); }
.wrong-icon { color: var(--color-danger); }

/* 操作栏 */
.action-bar {
  display: flex;
  justify-content: center;
}

.result-actions {
  display: flex;
  gap: var(--spacing-md);
  align-items: center;
}

/* 结果面板 */
.result-banner {
  display: flex;
  align-items: center;
  gap: var(--spacing-md);
  font-size: var(--font-size-lg);
  font-weight: 500;
}

.result-banner.correct {
  background: #f0f9eb;
  color: var(--color-success);
  border-color: #e1f3d8;
}

.result-banner.wrong {
  background: #fef0f0;
  color: var(--color-danger);
  border-color: #fde2e2;
}

.correct-answer {
  font-weight: 600;
  margin-left: auto;
}

.analysis-card {
  margin-top: var(--spacing-md);
}

.analysis-card h4 {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: var(--font-size-lg);
  margin-bottom: var(--spacing-sm);
  color: var(--color-text-primary);
}

.analysis-text {
  font-size: var(--font-size-md);
  line-height: 1.8;
  color: var(--color-text-regular);
  white-space: pre-wrap;
}

.session-stats {
  text-align: center;
  font-size: var(--font-size-md);
  color: var(--color-text-secondary);
}

/* 移动端适配 */
@media (max-width: 768px) {
  .progress-info {
    display: none;
  }

  .result-actions {
    flex-wrap: wrap;
    justify-content: center;
  }
}

/* 笔记入口 */
.note-entry {
  display: flex;
  justify-content: center;
}

/* 笔记抽屉 */
.note-drawer-body {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-md);
  padding: 0 var(--spacing-md);
  height: 100%;
}

.note-question-ref {
  font-size: var(--font-size-xs);
  color: var(--color-text-placeholder);
  padding-bottom: var(--spacing-sm);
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
  max-height: 200px;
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

.note-footer {
  display: flex;
  justify-content: flex-end;
  gap: var(--spacing-sm);
  padding-top: var(--spacing-sm);
}

/* 判断题 UI */
.judge-options {
  display: flex;
  gap: var(--spacing-md);
  margin-bottom: var(--spacing-lg);
}

.judge-btn {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 8px;
  padding: 24px 16px;
  border: 2px solid var(--color-border-lighter);
  border-radius: var(--radius-md);
  cursor: pointer;
  transition: all var(--transition-fast);
  font-size: var(--font-size-lg);
  font-weight: 500;
  user-select: none;
}

.judge-btn:hover {
  border-color: var(--color-primary-light);
  background: var(--color-primary-bg);
}

.judge-btn.selected.judge-correct {
  border-color: var(--color-success);
  background: #f0f9eb;
  color: var(--color-success);
}

.judge-btn.selected.judge-wrong {
  border-color: var(--color-danger);
  background: #fef0f0;
  color: var(--color-danger);
}

/* 填空题样式 */
.fill-input-container {
  margin-bottom: var(--spacing-lg);
}

.fill-input-container .el-textarea__inner {
  font-size: var(--font-size-lg);
  line-height: 1.8;
}

.judge-icon {
  font-size: 40px;
  font-weight: 700;
}

.judge-result {
  display: flex;
  flex-direction: column;
  gap: 8px;
  padding: 16px;
  background: var(--color-bg);
  border-radius: var(--radius-md);
  margin-bottom: var(--spacing-lg);
}

.judge-answer-row {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: var(--font-size-md);
}

.answer-label {
  color: var(--color-text-secondary);
  min-width: 72px;
}

.text-success { color: var(--color-success); font-weight: 600; }
.text-danger  { color: var(--color-danger);  font-weight: 600; }

/* 多选提示 */
.multi-hint {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: var(--font-size-sm);
  color: #722ed1;
  background: #f9f0ff;
  padding: 8px 12px;
  border-radius: var(--radius-sm);
  margin-bottom: var(--spacing-md);
}

.multi-check {
  margin-left: auto;
  font-size: 16px;
  color: var(--color-primary);
  font-weight: 700;
}

.option-item .multi-check {
  position: absolute;
  right: 12px;
  top: 50%;
  transform: translateY(-50%);
}

.option-item {
  position: relative;
}

/* Markdown渲染 */
.analysis-text :deep(h1),
.analysis-text :deep(h2),
.analysis-text :deep(h3) {
  margin: 8px 0 4px;
  font-size: 16px;
}

.analysis-text :deep(p) {
  margin: 4px 0;
  line-height: 1.7;
}

.analysis-text :deep(code) {
  background: rgba(0,0,0,0.06);
  padding: 1px 5px;
  border-radius: 3px;
  font-size: 13px;
  color: #e6a23c;
}

.analysis-text :deep(pre) {
  background: #1e1e1e;
  border-radius: 6px;
  padding: 10px;
  overflow-x: auto;
  margin: 8px 0;
}

.analysis-text :deep(pre code) {
  background: transparent;
  color: #d4d4d4;
  padding: 0;
  font-size: 13px;
}

.analysis-text :deep(ul),
.analysis-text :deep(ol) {
  padding-left: 20px;
  margin: 4px 0;
}
</style>
