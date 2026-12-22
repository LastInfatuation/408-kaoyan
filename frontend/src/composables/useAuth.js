/**
 * 登录认证 composable
 */
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { ElMessage } from 'element-plus'

export function useAuth() {
  const router = useRouter()
  const userStore = useUserStore()

  const isLoggedIn = computed(() => userStore.isLoggedIn)

  // 登录
  async function handleLogin(credentials) {
    try {
      await userStore.login(credentials)
      ElMessage.success('登录成功')
      const redirect = router.currentRoute.value.query.redirect || '/'
      router.push(redirect)
      return true
    } catch (err) {
      // 错误由拦截器处理
      return false
    }
  }

  // 注册
  async function handleRegister(data) {
    try {
      await userStore.register(data)
      ElMessage.success('注册成功，已自动登录')
      router.push('/')
      return true
    } catch (err) {
      return false
    }
  }

  // 退出登录
  function handleLogout() {
    userStore.logout()
    ElMessage.success('已退出登录')
    router.push('/')
  }

  return {
    isLoggedIn,
    handleLogin,
    handleRegister,
    handleLogout,
  }
}
