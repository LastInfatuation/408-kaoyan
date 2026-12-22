<template>
  <div class="settings-page">
    <h2>设置</h2>

    <div class="settings-list">
      <div class="settings-item card">
        <div class="item-info">
          <el-icon><User /></el-icon>
          <div>
            <div class="item-title">个人资料</div>
            <div class="item-desc">修改昵称、头像</div>
          </div>
        </div>
        <el-button text @click="$router.push('/profile')">查看</el-button>
      </div>

      <div class="settings-item card">
        <div class="item-info">
          <el-icon><Lock /></el-icon>
          <div>
            <div class="item-title">修改密码</div>
            <div class="item-desc">定期更换密码保障安全</div>
          </div>
        </div>
        <el-button text @click="showPasswordDialog = true">修改</el-button>
      </div>

      <div class="settings-item card">
        <div class="item-info">
          <el-icon><Bell /></el-icon>
          <div>
            <div class="item-title">消息通知</div>
            <div class="item-desc">学习提醒、打卡通知</div>
          </div>
        </div>
        <el-switch v-model="notifications" />
      </div>

      <div class="settings-item card">
        <div class="item-info">
          <el-icon><ChatDotRound /></el-icon>
          <div>
            <div class="item-title">意见反馈</div>
            <div class="item-desc">遇到问题或有好建议？联系我们</div>
          </div>
        </div>
        <el-button text @click="showFeedbackDialog = true">反馈</el-button>
      </div>

      <div class="settings-item card">
        <div class="item-info">
          <el-icon><InfoFilled /></el-icon>
          <div>
            <div class="item-title">关于</div>
            <div class="item-desc">408考研刷题平台 v1.0.0</div>
          </div>
        </div>
        <el-button text @click="$router.push('/about')">查看</el-button>
      </div>
    </div>

    <div class="logout-section">
      <el-button type="danger" plain style="width: 100%;" @click="handleLogout">
        退出登录
      </el-button>
    </div>

    <!-- 修改密码弹窗 -->
    <el-dialog v-model="showPasswordDialog" title="修改密码" width="420px" :close-on-click-modal="false">
      <el-form ref="pwdFormRef" :model="pwdForm" :rules="pwdRules" label-position="top">
        <el-form-item label="旧密码" prop="oldPassword">
          <el-input
            v-model="pwdForm.oldPassword"
            type="password"
            placeholder="请输入旧密码"
            show-password
            size="large"
          />
        </el-form-item>
        <el-form-item label="新密码" prop="newPassword">
          <el-input
            v-model="pwdForm.newPassword"
            type="password"
            placeholder="请输入新密码（至少6位）"
            show-password
            size="large"
          />
        </el-form-item>
        <el-form-item label="确认新密码" prop="confirmPassword">
          <el-input
            v-model="pwdForm.confirmPassword"
            type="password"
            placeholder="请再次输入新密码"
            show-password
            size="large"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showPasswordDialog = false">取消</el-button>
        <el-button type="primary" :loading="pwdLoading" @click="handleChangePassword">确认修改</el-button>
      </template>
    </el-dialog>
    <!-- 意见反馈对话框 -->
    <FeedbackDialog v-model="showFeedbackDialog" />
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useAuth } from '@/composables/useAuth'
import { changePassword } from '@/api/auth'
import { ElMessage } from 'element-plus'
import { User, Lock, Bell, InfoFilled, ChatDotRound } from '@element-plus/icons-vue'
import FeedbackDialog from '@/components/feedback/FeedbackDialog.vue'

const { handleLogout } = useAuth()
const notifications = ref(true)

// 意见反馈
const showFeedbackDialog = ref(false)

// 修改密码
const showPasswordDialog = ref(false)
const pwdLoading = ref(false)
const pwdFormRef = ref(null)
const pwdForm = reactive({
  oldPassword: '',
  newPassword: '',
  confirmPassword: '',
})

const validateConfirm = (rule, value, callback) => {
  if (value !== pwdForm.newPassword) {
    callback(new Error('两次输入的密码不一致'))
  } else {
    callback()
  }
}

const pwdRules = {
  oldPassword: [
    { required: true, message: '请输入旧密码', trigger: 'blur' },
  ],
  newPassword: [
    { required: true, message: '请输入新密码', trigger: 'blur' },
    { min: 6, message: '密码至少6位', trigger: 'blur' },
  ],
  confirmPassword: [
    { required: true, message: '请再次输入新密码', trigger: 'blur' },
    { validator: validateConfirm, trigger: 'blur' },
  ],
}

async function handleChangePassword() {
  const valid = await pwdFormRef.value?.validate().catch(() => false)
  if (!valid) return

  pwdLoading.value = true
  try {
    await changePassword({
      old_password: pwdForm.oldPassword,
      password: pwdForm.newPassword,
    })
    ElMessage.success('密码修改成功，请重新登录')
    showPasswordDialog.value = false
    pwdForm.oldPassword = ''
    pwdForm.newPassword = ''
    pwdForm.confirmPassword = ''
    // 稍作延迟让弹窗关闭，再跳转登录
    setTimeout(() => handleLogout(), 500)
  } catch (err) {
    ElMessage.error(err.response?.data?.error || '修改失败')
  } finally {
    pwdLoading.value = false
  }
}
</script>

<style scoped>
.settings-page {
  max-width: 600px;
  margin: 0 auto;
}

.settings-page h2 {
  font-size: var(--font-size-xxl);
  margin-bottom: var(--spacing-lg);
}

.settings-list {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-sm);
}

.settings-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.item-info {
  display: flex;
  align-items: center;
  gap: var(--spacing-md);
}

.item-title {
  font-size: var(--font-size-md);
  font-weight: 500;
}

.item-desc {
  font-size: var(--font-size-xs);
  color: var(--color-text-secondary);
}

.logout-section {
  margin-top: var(--spacing-xl);
}
</style>
