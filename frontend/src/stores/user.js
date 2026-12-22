/**
 * 用户状态管理
 */
import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { loginByEmail as loginApi, registerByEmail as registerApi, getProfile, updateProfile as updateProfileApi } from '@/api/auth'
import { storage } from '@/utils/storage'

export const useUserStore = defineStore('user', () => {
  // 状态
  const token = ref(storage.getToken())
  const userInfo = ref(storage.getUser() || {})
  const isLoggedIn = computed(() => !!token.value)
  const isVip = computed(() => {
    if (!userInfo.value) return false
    const expire = new Date(userInfo.value.vip_expire_at)
    return expire > new Date()
  })

  // 登录
  async function login(credentials) {
    const res = await loginApi(credentials)
    token.value = res.token
    userInfo.value = res.user || {}
    storage.setToken(res.token)
    storage.setUser(res.user || {})
    return res
  }

  // 注册
  async function register(data) {
    const res = await registerApi(data)
    token.value = res.token
    userInfo.value = res.user || {}
    storage.setToken(res.token)
    storage.setUser(res.user || {})
    return res
  }

  // 退出登录
  function logout() {
    token.value = ''
    userInfo.value = {}
    storage.clear()
  }

  // 拉取个人信息
  async function fetchProfile() {
    const res = await getProfile()
    userInfo.value = res
    storage.setUser(res)
    return res
  }

  // 更新个人信息
  async function updateProfile(data) {
    const res = await updateProfileApi(data)
    userInfo.value = { ...userInfo.value, ...res }
    storage.setUser(userInfo.value)
    // 刷新完整profile确保字段最新
    await fetchProfile()
    return res
  }

  // 检查登录态（尝试拉取profile）
  async function checkAuth() {
    if (!token.value) return false
    try {
      await fetchProfile()
      return true
    } catch {
      logout()
      return false
    }
  }

  return {
    token,
    userInfo,
    isLoggedIn,
    isVip,
    login,
    register,
    logout,
    fetchProfile,
    updateProfile,
    checkAuth,
  }
})
