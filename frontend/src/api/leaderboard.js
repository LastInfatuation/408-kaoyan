/**
 * 刷题榜 API
 */
import http from './index'

/**
 * 获取榜单列表
 * @param {Object} params - { page, page_size }
 */
export function getLeaderboard(params = {}) {
  return http.get('/leaderboard/', { params })
}

/**
 * 获取我的榜单配置
 */
export function getMyLeaderboardConfig() {
  return http.get('/leaderboard/me/')
}

/**
 * 参与榜单
 * @param {Object} data - { display_name, show_avatar, show_school, show_target }
 */
export function joinLeaderboard(data) {
  return http.post('/leaderboard/join/', data)
}

/**
 * 退出榜单
 */
export function leaveLeaderboard() {
  return http.delete('/leaderboard/leave/')
}

/**
 * 更新榜单配置
 * @param {Object} data - { display_name, show_avatar, show_school, show_target }
 */
export function updateLeaderboardConfig(data) {
  return http.patch('/leaderboard/config/', data)
}

/**
 * 刷新评分
 */
export function refreshLeaderboardScore() {
  return http.post('/leaderboard/refresh/')
}

/**
 * 获取他人详情
 * @param {number} userId - 用户ID
 */
export function getLeaderboardUser(userId) {
  return http.get(`/leaderboard/user/${userId}/`)
}
