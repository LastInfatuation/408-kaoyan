<template>
  <div class="reset-page">
    <div class="reset-card card">
      <div class="reset-header">
        <h1>找回密码</h1>
        <p class="subtitle">输入邮箱，我们将发送验证码帮你重置密码</p>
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
            placeholder="请输入注册时的邮箱"
            prefix-icon="Message"
            size="large"
            clearable
          />
        </el-form-item>

        <el-form-item label="验证码" prop="code">
          <div class="code-row">
            <el-input
              v-model="form.code"
              placeholder="请输入6位验证码"
              size="large"
              maxlength="6"
              style="flex: 1"
            />
            <el-button
              size="large"
              :disabled="cooldown > 0"
              :loading="sending"
              @click="handleSendCode"
              style="width: 130px; flex-shrink: 0"
            >
              {{ cooldown > 0 ? `${cooldown}秒` : '获取验证码' }}
            </el-button>
          </div>
        </el-form-item>

        <el-form-item label="新密码" prop="password">
          <el-input
            v-model="form.password"
            type="password"
            placeholder="请输入新密码（至少6位）"
            prefix-icon="Lock"
            size="large"
            show-password
          />
        </el-form-item>

        <el-form-item label="确认新密码" prop="confirmPassword">
          <el-input
            v-model="form.confirmPassword"
            type="password"
            placeholder="请再次输入新密码"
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
            重置密码
          </el-button>
        </el-form-item>
      </el-form>

      <div class="reset-footer">
        <router-link to="/login">返回登录</router-link>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { sendCode, resetPassword } from '@/api/auth'
import { ElMessage } from 'element-plus'
import { Message, Lock } from '@element-plus/icons-vue'

const router = useRouter()
const formRef = ref(null)
const loading = ref(false)
const sending = ref(false)
const cooldown = ref(0)

const form = reactive({
  email: '',
  code: '',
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
    { required: true, message: '请输入新密码', trigger: 'blur' },
    { min: 6, message: '密码至少6位', trigger: 'blur' },
  ],
  confirmPassword: [
    { required: true, message: '请再次输入新密码', trigger: 'blur' },
    { validator: validateConfirm, trigger: 'blur' },
  ],
}

let timer = null

function handleSendCode() {
  if (!form.email || !form.email.includes('@')) {
    ElMessage.warning('请先输入正确的邮箱')
    return
  }
  sending.value = true
  sendCode(form.email, 'reset_password')
    .then(() => {
      ElMessage.success('验证码已发送，请查收')
      cooldown.value = 60
      timer = setInterval(() => {
        cooldown.value--
        if (cooldown.value <= 0) {
          clearInterval(timer)
          timer = null
        }
      }, 1000)
    })
    .catch(err => {
      ElMessage.error(err.response?.data?.error || '发送失败')
    })
    .finally(() => {
      sending.value = false
    })
}

async function handleSubmit() {
  const valid = await formRef.value?.validate().catch(() => false)
  if (!valid) return

  loading.value = true
  try {
    await resetPassword({
      email: form.email,
      code: form.code,
      password: form.password,
    })
    ElMessage.success('密码重置成功，请使用新密码登录')
    router.push('/login')
  } catch (err) {
    ElMessage.error(err.response?.data?.error || '重置失败')
  } finally {
    loading.value = false
  }
}

onUnmounted(() => {
  if (timer) clearInterval(timer)
})
</script>

<style scoped>
.reset-page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  padding: var(--spacing-md);
}

.reset-card {
  width: 100%;
  max-width: 420px;
  padding: var(--spacing-xl);
}

.reset-header {
  text-align: center;
  margin-bottom: var(--spacing-xl);
}

.reset-header h1 {
  font-size: 28px;
  color: var(--color-text-primary);
  margin-bottom: var(--spacing-sm);
}

.subtitle {
  color: var(--color-text-secondary);
  font-size: var(--font-size-sm);
}

.code-row {
  display: flex;
  gap: var(--spacing-sm);
  width: 100%;
}

.reset-footer {
  text-align: center;
  color: var(--color-text-secondary);
  font-size: var(--font-size-sm);
}

.reset-footer a {
  color: var(--color-primary);
}
</style>
