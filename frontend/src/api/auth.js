/**
 * 用户认证相关 API
 */
import http from './index'

/**
 * 发送邮箱验证码
 * @param {string} email - 邮箱地址
 * @param {string} purpose - 用途：register / reset_password / bind
 */
export function sendCode(email, purpose = 'register') {
  return http.post('/users/send-code/', { email, purpose })
}

/**
 * 邮箱注册
 * @param {object} data - { email, code, password, nickname? }
 */
export function registerByEmail(data) {
  return http.post('/users/register/email/', data)
}

/**
 * 邮箱登录
 * @param {object} data - { email, password }
 */
export function loginByEmail(data) {
  return http.post('/users/login/email/', data)
}

/**
 * 获取个人信息
 */
export function getProfile() {
  return http.get('/users/profile/')
}

/**
 * 更新个人信息
 */
export function updateProfile(data) {
  return http.patch('/users/profile/', data)
}

/**
 * 上传头像
 */
export function uploadAvatar(file) {
  const formData = new FormData()
  formData.append('avatar', file)
  return http.post('/users/profile/avatar/', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
}

/**
 * 找回密码（邮箱验证码方式）
 * @param {object} data - { email, code, password }
 */
export function resetPassword(data) {
  return http.post('/users/reset-password/', data)
}

/**
 * 修改密码（需已登录）
 * @param {object} data - { old_password, password }
 */
export function changePassword(data) {
  return http.post('/users/change-password/', data)
}
