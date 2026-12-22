/**
 * localStorage 封装
 */
const TOKEN_KEY = 'kaoyan_token'
const USER_KEY = 'kaoyan_user'

export const storage = {
  // Token
  getToken() {
    return localStorage.getItem(TOKEN_KEY) || ''
  },
  setToken(token) {
    localStorage.setItem(TOKEN_KEY, token)
  },
  removeToken() {
    localStorage.removeItem(TOKEN_KEY)
  },

  // 用户信息
  getUser() {
    const data = localStorage.getItem(USER_KEY)
    try {
      return data ? JSON.parse(data) : null
    } catch {
      return null
    }
  },
  setUser(user) {
    localStorage.setItem(USER_KEY, JSON.stringify(user))
  },
  removeUser() {
    localStorage.removeItem(USER_KEY)
  },

  // 清空所有
  clear() {
    localStorage.removeItem(TOKEN_KEY)
    localStorage.removeItem(USER_KEY)
  },
}
