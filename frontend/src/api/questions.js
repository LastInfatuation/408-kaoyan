/**
 * 题库相关 API
 */
import http from './index'

/**
 * 获取科目列表
 */
export function getSubjects() {
  return http.get('/cs/subjects/')
}

/**
 * 获取某科目的章节列表
 * @param {string} subjectCode - 科目代码 ds/co/os/cn
 */
export function getChapters(subjectCode) {
  return http.get(`/cs/subjects/${subjectCode}/chapters/`)
}

/**
 * 获取题目列表（分页 + 筛选）
 * @param {Object} params - 筛选参数
 * @param {string} params.subject - 科目代码
 * @param {number} params.chapter - 章节ID
 * @param {number} params.difficulty - 难度 1-4
 * @param {string} params.type - 题型
 * @param {string} params.source - 来源
 * @param {number} params.year - 年份
 * @param {number} params.page - 页码
 */
export function getQuestions(params = {}) {
  return http.get('/cs/questions/', { params })
}

/**
 * 获取题目答案详情
 * @param {number} id - 题目ID
 */
export function getQuestionAnswer(id) {
  return http.get(`/cs/questions/${id}/answer/`)
}

/**
 * 获取题集列表
 */
export function getQuestionSets(params = {}) {
  return http.get('/cs/question-sets/', { params })
}
