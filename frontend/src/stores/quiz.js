/**
 * 答题状态管理
 */
import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { getQuestions, getQuestionAnswer } from '@/api/questions'
import { submitAnswer, addFavorite, removeFavorite } from '@/api/quiz'

export const useQuizStore = defineStore('quiz', () => {
  // 状态
  const questions = ref([])
  const currentIndex = ref(0)
  const currentQuestion = ref(null)
  const selectedOption = ref('')
  const selectedOptions = ref([]) // 多选
  const showResult = ref(false)
  const isCorrect = ref(false)
  const correctAnswer = ref('')
  const analysis = ref('')
  const timer = ref(0)
  const isFavorited = ref(false)
  const practiceMode = ref('free')
  const loading = ref(false)
  const submitting = ref(false)

  // 本次练习统计
  const sessionStats = ref({ total: 0, correct: 0, wrong: 0 })

  // 计算属性
  const progress = computed(() => {
    if (questions.value.length === 0) return 0
    return ((currentIndex.value + 1) / questions.value.length) * 100
  })

  const isLastQuestion = computed(() => {
    return currentIndex.value >= questions.value.length - 1
  })

  const isMultipleChoice = computed(() => {
    return currentQuestion.value?.question_type === 'multiple'
  })

  // 加载题目列表
  async function loadQuestions(params) {
    loading.value = true
    try {
      const res = await getQuestions(params)
      questions.value = res.results || []
      currentIndex.value = 0
      sessionStats.value = { total: 0, correct: 0, wrong: 0 }
      if (questions.value.length > 0) {
        setCurrentQuestion(0)
      }
      return res
    } finally {
      loading.value = false
    }
  }

  // 设置当前题目
  function setCurrentQuestion(index) {
    currentIndex.value = index
    currentQuestion.value = questions.value[index] || null
    selectedOption.value = ''
    selectedOptions.value = []
    showResult.value = false
    isCorrect.value = false
    correctAnswer.value = ''
    analysis.value = ''
    timer.value = 0
    isFavorited.value = false
  }

  // 选择选项
  function selectOption(key) {
    if (showResult.value) return
    if (isMultipleChoice.value) {
      const idx = selectedOptions.value.indexOf(key)
      if (idx > -1) {
        selectedOptions.value.splice(idx, 1)
      } else {
        selectedOptions.value.push(key)
      }
    } else {
      selectedOption.value = key
    }
  }

  // 提交答案
  // timeSpent: 外部传入的答题时长（秒），由调用方提供
  // userAnswer: 可选，填空题时由外部传入答案
  async function submit(timeSpent = 0, userAnswer = null) {
    if (submitting.value) return
    if (!currentQuestion.value) return

    let answer
    if (currentQuestion.value.question_type === 'fill') {
      // 填空题：使用外部传入的答案
      answer = userAnswer || ''
    } else if (isMultipleChoice.value) {
      answer = selectedOptions.value.sort().join(',')
    } else {
      answer = selectedOption.value
    }

    if (!answer) return

    submitting.value = true
    try {
      // 先获取正确答案
      const answerRes = await getQuestionAnswer(currentQuestion.value.id)
      let rawAnswer = answerRes.answer || ''

      // 判断题：规范化答案格式为 T/F（模板和比对共用）
      if (currentQuestion.value.question_type === 'judge') {
        const s = String(rawAnswer).toUpperCase().trim()
        if (['T', 'TRUE', '正确', '对', '√', '✓', '1', 'YES'].includes(s)) rawAnswer = 'T'
        else if (['F', 'FALSE', '错误', '错', '×', '0', 'NO'].includes(s)) rawAnswer = 'F'
      }

      correctAnswer.value = rawAnswer
      analysis.value = answerRes.answer_explanation || ''
      isFavorited.value = answerRes.is_favorited || false

      // 判断正误
      let isRight = false
      if (currentQuestion.value.question_type === 'fill') {
        // 填空题：精确比对（忽略首尾空格）
        isRight = (answer || '').trim() === (answerRes.answer || '').trim()
      } else if (isMultipleChoice.value) {
        // 多选：比较排序后的字符串
        isRight = answer.toUpperCase() === (answerRes.answer || '').trim().toUpperCase()
      } else if (currentQuestion.value.question_type === 'judge') {
        // 判断题：规范化后比对（T/F）
        const norm = (v) => {
          const s = String(v || '').toUpperCase().trim()
          if (['T', 'TRUE', '正确', '对', '√', '✓'].includes(s)) return 'T'
          if (['F', 'FALSE', '错误', '错', '×'].includes(s)) return 'F'
          return s
        }
        isRight = norm(answer) === norm(answerRes.answer)
      } else {
        // 单选：统一大写比对
        isRight = answer.toUpperCase() === (answerRes.answer || '').trim().toUpperCase()
      }
      isCorrect.value = isRight

      // 提交答题记录
      await submitAnswer({
        question_id: currentQuestion.value.id,
        user_answer: answer,
        is_correct: isCorrect.value,
        time_spent: timeSpent,
        practice_mode: practiceMode.value,
      })

      // 更新统计
      sessionStats.value.total++
      if (isCorrect.value) {
        sessionStats.value.correct++
      } else {
        sessionStats.value.wrong++
      }

      showResult.value = true
    } finally {
      submitting.value = false
    }
  }

  // 下一题
  function nextQuestion() {
    if (isLastQuestion.value) return false
    setCurrentQuestion(currentIndex.value + 1)
    return true
  }

  // 切换收藏
  async function toggleFavorite() {
    if (!currentQuestion.value) return
    try {
      if (isFavorited.value) {
        await removeFavorite(currentQuestion.value.id)
      } else {
        await addFavorite(currentQuestion.value.id)
      }
      isFavorited.value = !isFavorited.value
    } catch {
      // 错误由拦截器处理
    }
  }

  // 重置
  function resetSession() {
    questions.value = []
    currentIndex.value = 0
    currentQuestion.value = null
    selectedOption.value = ''
    selectedOptions.value = []
    showResult.value = false
    isCorrect.value = false
    correctAnswer.value = ''
    analysis.value = ''
    timer.value = 0
    isFavorited.value = false
    sessionStats.value = { total: 0, correct: 0, wrong: 0 }
  }

  return {
    questions,
    currentIndex,
    currentQuestion,
    selectedOption,
    selectedOptions,
    showResult,
    isCorrect,
    correctAnswer,
    analysis,
    timer,
    isFavorited,
    practiceMode,
    loading,
    submitting,
    sessionStats,
    progress,
    isLastQuestion,
    isMultipleChoice,
    loadQuestions,
    selectOption,
    submit,
    nextQuestion,
    toggleFavorite,
    resetSession,
  }
})
