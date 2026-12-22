/**
 * Axios 实例 + 请求/响应拦截器
 */
import axios from 'axios'
import { ElMessage, ElMessageBox } from 'element-plus'
import { storage } from '@/utils/storage'
import router from '@/router'

// API地址配置：本地开发用相对路径走 Vite 代理（见 vite.config.js）
// Vite代理在 vite.config.js 中配置，会将 /api 请求转发到 http://127.0.0.1:8000
const http = axios.create({
  baseURL: '/api',
  timeout: 60000,
  headers: {
    'Content-Type': 'application/json',
  },
})

// 请求拦截器
http.interceptors.request.use(
  (config) => {
    const token = storage.getToken()
    if (token) {
      config.headers.Authorization = `Token ${token}`
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// 响应拦截器
http.interceptors.response.use(
  (response) => {
    // 直接返回 data
    return response.data
  },
  (error) => {
    const { response, message } = error

    if (response) {
      const { status, data } = response

      switch (status) {
        case 401:
          // 未认证，清除token跳转登录
          storage.clear()
          ElMessage.error('登录已过期，请重新登录')
          router.push({ name: 'Login', query: { redirect: router.currentRoute.value.fullPath } })
          break
        case 403:
          if (data?.detail?.includes('VIP')) {
            ElMessageBox.confirm('该功能需要VIP会员，是否前往开通？', 'VIP权限不足', {
              confirmButtonText: '去开通',
              cancelButtonText: '取消',
              type: 'warning',
            }).then(() => {
              router.push({ name: 'Vip' })
            }).catch(() => {})
          } else {
            ElMessage.error('没有权限执行此操作')
          }
          break
        case 404:
          ElMessage.error('请求的资源不存在')
          break
        case 429:
          // 429 可能返回 {error: "发送太频繁，请 X 秒后再试"}
          ElMessage.warning(data?.error || '请求过于频繁，请稍后再试')
          break
        case 500:
          ElMessage.error('服务器内部错误，请稍后重试')
          break
        default: {
          // 优先取统一错误字段
          if (data?.error) {
            ElMessage.error(data.error)
          }
          // DRF serializer 验证错误：{field: ["msg1", ...]}
          else if (data && typeof data === 'object' && !Array.isArray(data)) {
            const keys = Object.keys(data)
            if (keys.length > 0) {
              // 取第一个错误字段的第一个消息
              const firstMsg = Array.isArray(data[keys[0]]) ? data[keys[0]][0] : data[keys[0]]
              ElMessage.error(firstMsg || `请求失败(${status})`)
            } else {
              ElMessage.error(`请求失败(${status})`)
            }
          }
          // 其他兜底
          else {
            ElMessage.error(data?.detail || data?.message || `请求失败(${status})`)
          }
        }
      }
    } else if (message === 'Network Error') {
      ElMessage.error('网络连接失败，请检查网络')
    } else if (message.includes('timeout')) {
      ElMessage.error('请求超时，请稍后重试')
    } else {
      ElMessage.error('未知错误，请稍后重试')
    }

    return Promise.reject(error)
  }
)

export default http
