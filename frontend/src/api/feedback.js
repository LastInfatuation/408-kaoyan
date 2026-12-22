/**
 * 意见反馈 API
 */
import http from './index'

/**
 * 获取当前用户的反馈会话（含消息历史）
 */
export function getFeedbackConversation() {
  return http.get('/feedback/conversation/')
}

/**
 * 发送一条反馈消息
 * @param {string} content - 消息内容
 */
export function sendFeedbackMessage(content) {
  return http.post('/feedback/conversation/', { content })
}

/**
 * 标记管理员消息为已读
 */
export function markFeedbackRead() {
  return http.post('/feedback/mark-read/')
}

/**
 * 获取未读消息数
 */
export function getFeedbackUnreadCount() {
  return http.get('/feedback/unread-count/')
}
