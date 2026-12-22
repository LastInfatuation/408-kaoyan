/**
 * 常量定义
 */

// 科目
export const SUBJECTS = {
  ds: { code: 'ds', name: '数据结构', color: '#409eff', icon: 'DataAnalysis' },
  co: { code: 'co', name: '计算机组成原理', color: '#67c23a', icon: 'Cpu' },
  os: { code: 'os', name: '操作系统', color: '#e6a23c', icon: 'Monitor' },
  cn: { code: 'cn', name: '计算机网络', color: '#f56c6c', icon: 'Connection' },
}

export const SUBJECT_LIST = Object.values(SUBJECTS)

// 题型
export const QUESTION_TYPES = {
  single: { value: 'single', label: '单选题' },
  multiple: { value: 'multiple', label: '多选题' },
  judge: { value: 'judge', label: '判断题' },
  fill: { value: 'fill', label: '填空题' },
  short_answer: { value: 'short_answer', label: '简答题' },
  calculation: { value: 'calculation', label: '计算题' },
}

export const QUESTION_TYPE_LIST = Object.values(QUESTION_TYPES)

// 难度
export const DIFFICULTY = {
  1: { value: 1, label: '简单', tag: 'easy' },
  2: { value: 2, label: '中等', tag: 'medium' },
  3: { value: 3, label: '困难', tag: 'hard' },
  4: { value: 4, label: '压轴', tag: 'extreme' },
}

export const DIFFICULTY_LIST = Object.values(DIFFICULTY)

// 来源
export const SOURCE_TYPES = {
  real_exam: { value: 'real_exam', label: '真题' },
  simulation: { value: 'simulation', label: '模拟题' },
  ugc: { value: 'ugc', label: '用户贡献' },
  ai_generated: { value: 'ai_generated', label: 'AI生成' },
}

export const SOURCE_TYPE_LIST = Object.values(SOURCE_TYPES)

// 练习模式
export const PRACTICE_MODES = {
  free: { value: 'free', label: '自由练习' },
  chapter: { value: 'chapter', label: '章节练习' },
  exam: { value: 'exam', label: '模拟考试' },
  review: { value: 'review', label: '错题复习' },
}

// 新用户福利
export const NEW_USER_BENEFIT = {
  vipDays: 90,
}
