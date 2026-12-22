<template>
  <div class="register-page">
    <div class="register-card card">
      <div class="register-header">
        <h1>注册</h1>
        <p class="subtitle">加入408考研刷题平台</p>
      </div>

      <el-form
        ref="formRef"
        :model="form"
        :rules="rules"
        label-position="top"
        @submit.prevent="handleSubmit"
      >
        <el-form-item label="邮箱" prop="email">
          <el-input
            v-model="form.email"
            type="email"
            placeholder="请输入邮箱地址"
            prefix-icon="Message"
            size="large"
            clearable
          />
        </el-form-item>

        <el-form-item label="验证码" prop="code">
          <div class="code-row">
            <el-input
              v-model="form.code"
              placeholder="请输入验证码"
              prefix-icon="Key"
              size="large"
              maxlength="6"
              style="flex: 1"
            />
            <el-button
              size="large"
              :disabled="countdown > 0 || sendLoading"
              :loading="sendLoading"
              @click="handleSendCode"
              style="min-width: 120px; margin-left: 8px;"
            >
              {{ countdown > 0 ? `${countdown}s后重发` : '获取验证码' }}
            </el-button>
          </div>
        </el-form-item>

        <el-form-item label="昵称" prop="nickname">
          <el-input
            v-model="form.nickname"
            placeholder="请输入昵称（选填）"
            prefix-icon="UserFilled"
            size="large"
            maxlength="20"
            clearable
          />
        </el-form-item>

        <el-form-item label="密码" prop="password">
          <el-input
            v-model="form.password"
            type="password"
            placeholder="请输入密码（至少6位）"
            prefix-icon="Lock"
            size="large"
            show-password
          />
        </el-form-item>

        <el-form-item label="确认密码" prop="confirmPassword">
          <el-input
            v-model="form.confirmPassword"
            type="password"
            placeholder="请再次输入密码"
            prefix-icon="Lock"
            size="large"
            show-password
          />
        </el-form-item>

        <el-form-item>
          <el-button
            type="primary"
            size="large"
            :loading="loading"
            style="width: 100%"
            native-type="submit"
          >
            注册
          </el-button>
        </el-form-item>

        <div class="benefit-tip">
          <el-icon color="#e6a23c"><Present /></el-icon>
          <span>新用户注册即送 <strong>3个月VIP</strong></span>
        </div>
      </el-form>

      <div class="register-footer">
        <span>已有账号？</span>
        <router-link to="/login">立即登录</router-link>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { sendCode as sendCodeApi } from '@/api/auth'
import { useAuth } from '@/composables/useAuth'
import { Present } from '@element-plus/icons-vue'

const router = useRouter()
const formRef = ref(null)
const loading = ref(false)
const sendLoading = ref(false)
const countdown = ref(0)
const { handleRegister } = useAuth()

const form = reactive({
  email: '',
  code: '',
  nickname: '',
  password: '',
  confirmPassword: '',
})

const validateConfirm = (rule, value, callback) => {
  if (value !== form.password) {
    callback(new Error('两次输入的密码不一致'))
  } else {
    callback()
  }
}

const rules = {
  email: [
    { required: true, message: '请输入邮箱地址', trigger: 'blur' },
    { type: 'email', message: '请输入有效的邮箱地址', trigger: 'blur' },
  ],
  code: [
    { required: true, message: '请输入验证码', trigger: 'blur' },
    { len: 6, message: '验证码为6位数字', trigger: 'blur' },
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, message: '密码至少6个字符', trigger: 'blur' },
  ],
  confirmPassword: [
    { required: true, message: '请确认密码', trigger: 'blur' },
    { validator: validateConfirm, trigger: 'blur' },
  ],
}

let countdownTimer = null

async function handleSendCode() {
  // 先校验邮箱格式（validateField 不带 callback，返回 Promise）
  try {
    await formRef.value?.validateField('email')
  } catch {
    // 验证失败，Element Plus 表单项已显示错误，不需要额外处理
    return
  }

  sendLoading.value = true
  try {
    const res = await sendCodeApi(form.email, 'register')
    ElMessage.success(res.message || '验证码已发送，请查收邮箱')
    countdown.value = 60
    clearInterval(countdownTimer)
    countdownTimer = setInterval(() => {
      countdown.value--
      if (countdown.value <= 0) clearInterval(countdownTimer)
    }, 1000)
  } catch (err) {
    // 错误已由 axios 拦截器的 ElMessage 统一显示，这里不需要再弹
    // 但如果拦截器没弹（极少数情况），兜底一下
    console.warn('[send-code] 未被拦截的错误:', err)
  } finally {
    sendLoading.value = false
  }
}

async function handleSubmit() {
  const valid = await formRef.value?.validate().catch(() => false)
  if (!valid) return

  loading.value = true
  try {
    await handleRegister({
      email: form.email,
      code: form.code,
      password: form.password,
      nickname: form.nickname,
    })
    ElMessage.info('🎉 新用户福利：已赠送3个月VIP！')
    router.push('/')
  } catch (err) {
    // 错误由拦截器或 store 处理
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.register-page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  padding: var(--spacing-md);
}

.register-card {
  width: 100%;
  max-width: 420px;
  padding: var(--spacing-xl);
}

.register-header {
  text-align: center;
  margin-bottom: var(--spacing-xl);
}

.register-header h1 {
  font-size: 28px;
  color: var(--color-text-primary);
  margin-bottom: var(--spacing-sm);
}

.subtitle {
  color: var(--color-text-secondary);
}

.code-row {
  display: flex;
  align-items: center;
  width: 100%;
}

.benefit-tip {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px;
  background: #fdf6ec;
  border-radius: var(--radius-md);
  font-size: var(--font-size-sm);
  color: #7c2d12;
}

.register-footer {
  text-align: center;
  color: var(--color-text-secondary);
  font-size: var(--font-size-sm);
}

.register-footer a {
  color: var(--color-primary);
  margin-left: 4px;
}
</style>
