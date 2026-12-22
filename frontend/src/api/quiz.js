/**
 * 答题/错题/收藏/统计 API
 */
import http from './index'

/**
 * 提交答案
 * @param {Object} data - { question_id, user_answer, is_correct, time_spent, practice_mode }
 */
export function submitAnswer(data) {
  return http.post('/quiz/submit/', data)
}

/**
 * 获取错题列表
 * @param {Object} params - { subject, mastered, page }
 */
export function getWrongList(params = {}) {
  return http.get('/quiz/mistakes/', { params })
}

/**
 * 更新错题（标记掌握/添加笔记）
 * @param {number} id - 错题记录ID
 * @param {Object} data - { is_mastered, personal_note }
 */
export function updateMistake(id, data) {
  return http.patch(`/quiz/mistakes/${id}/`, data)
}

/**
 * 获取收藏列表
 * @param {Object} params - { subject, page }
 */
export function getFavorites(params = {}) {
  return http.get('/quiz/favorites/', { params })
}

/**
 * 添加收藏
 * @param {number} questionId - 题目ID
 */
export function addFavorite(questionId) {
  return http.post(`/quiz/favorites/${questionId}/`)
}

/**
 * 取消收藏
 * @param {number} questionId - 题目ID
 */
export function removeFavorite(questionId) {
  return http.delete(`/quiz/favorites/${questionId}/`)
}

/**
 * 获取每日学习统计
 * @param {Object} params - { days }
 */
export function getDailyStats(params = {}) {
  return http.get('/quiz/daily-stats/', { params })
}

/**
 * 获取刷题记录
 * @param {Object} params - { subject, page }
 */
export function getHistory(params = {}) {
  return http.get('/quiz/records/', { params })
}

/**
 * 删除单条刷题记录
 * @param {number} pk - 记录ID
 */
export function deleteRecord(pk) {
  return http.delete(`/quiz/records/${pk}/delete/`)
}

/**
 * 清空所有刷题记录
 */
export function clearRecords() {
  return http.delete('/quiz/records/clear/')
}

/**
 * 删除单条错题（同时删除该题所有答错记录）
 * @param {number} pk - 错题记录ID
 */
export function deleteMistake(pk) {
  return http.delete(`/quiz/mistakes/${pk}/delete/`)
}

/**
 * 清空所有错题（同时删除所有答错记录）
 */
export function clearMistakes() {
  return http.delete('/quiz/mistakes/clear/')
}

/**
 * 清空所有收藏
 */
export function clearFavorites() {
  return http.delete('/quiz/favorites/clear/')
}

// ============ 笔记相关 ============

/**
 * 获取笔记列表
 * @param {Object} params - { type: 'question'|'essay', subject, keyword, ordering, page, page_size }
 */
export function getNotes(params = {}) {
  return http.get('/quiz/notes/', { params })
}

/**
 * 创建笔记
 * @param {Object} data - { cs_question_id, note_type, title, content }
 */
export function createNote(data) {
  return http.post('/quiz/notes/', data)
}

/**
 * 获取笔记详情
 * @param {number} id - 笔记ID
 */
export function getNote(id) {
  return http.get(`/quiz/notes/${id}/`)
}

/**
 * 更新笔记
 * @param {number} id - 笔记ID
 * @param {Object} data - { content, title }
 */
export function updateNote(id, data) {
  return http.patch(`/quiz/notes/${id}/`, data)
}

/**
 * 删除笔记
 * @param {number} id - 笔记ID
 */
export function deleteNote(id) {
  return http.delete(`/quiz/notes/${id}/`)
}

/**
 * 获取某题的笔记（做题页专用）
 * @param {number} questionId - 题目ID
 */
export function getQuestionNote(questionId) {
  return http.get(`/quiz/questions/${questionId}/note/`)
}

/**
 * 保存某题的笔记（做题页专用，upsert）
 * @param {number} questionId - 题目ID
 * @param {string} content - Markdown内容
 */
export function saveQuestionNote(questionId, content) {
  return http.post(`/quiz/questions/${questionId}/note/`, { content })
}
