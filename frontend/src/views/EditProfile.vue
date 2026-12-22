<template>
  <div class="edit-profile-page">
    <div class="page-header">
      <el-button text @click="$router.back()">
        <el-icon><ArrowLeft /></el-icon> 返回
      </el-button>
      <h2>编辑资料</h2>
    </div>

    <div class="edit-form card">
      <!-- 头像 -->
      <div class="avatar-edit">
        <el-avatar :size="80" :src="form.avatar_url">
          {{ (form.nickname || '用')[0] }}
        </el-avatar>
        <div class="avatar-actions">
          <el-button size="small" @click="triggerAvatarInput">
            更换头像
          </el-button>
          <input
            ref="avatarInput"
            type="file"
            accept="image/*"
            style="display: none;"
            @change="handleAvatarChange"
          />
        </div>
      </div>

      <el-form
        ref="formRef"
        :model="form"
        :rules="rules"
        label-width="80px"
        style="margin-top: 24px;"
      >
        <el-form-item label="昵称" prop="nickname">
          <el-input v-model="form.nickname" placeholder="请输入昵称" maxlength="50" />
        </el-form-item>

        <el-form-item label="学校" prop="school">
          <el-input v-model="form.school" placeholder="请输入学校（选填）" maxlength="200" />
        </el-form-item>

        <el-form-item label="目标分数" prop="target_score">
          <el-input
            v-model.number="form.target_score"
            placeholder="请输入目标分数（选填）"
            type="number"
            :min="0"
            :max="500"
            style="max-width: 200px;"
          >
            <template #append>分</template>
          </el-input>
          <div class="form-tip">考研总分，填写后可在学习统计中查看目标达成情况</div>
        </el-form-item>

        <el-form-item label="手机号">
          <el-input v-model="form.phone" placeholder="选填" maxlength="20" />
        </el-form-item>

        <el-form-item>
          <el-button type="primary" :loading="saving" @click="handleSave">
            保存修改
          </el-button>
          <el-button @click="$router.back()">取消</el-button>
        </el-form-item>
      </el-form>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { uploadAvatar } from '@/api/auth'
import { ElMessage } from 'element-plus'
import { ArrowLeft } from '@element-plus/icons-vue'

const router = useRouter()
const userStore = useUserStore()

const formRef = ref(null)
const avatarInput = ref(null)
const saving = ref(false)

const form = reactive({
  nickname: '',
  avatar_url: '',
  phone: '',
  school: '',
  target_score: null,
})

const rules = {
  nickname: [
    { required: true, message: '请输入昵称', trigger: 'blur' },
    { min: 1, max: 50, message: '昵称长度在 1 到 50 个字符', trigger: 'blur' },
  ],
}

function triggerAvatarInput() {
  avatarInput.value?.click()
}

async function handleAvatarChange(e) {
  const file = e.target.files[0]
  if (!file) return
  if (file.size > 2 * 1024 * 1024) {
    ElMessage.error('头像不能超过2MB')
    return
  }
  try {
    const res = await uploadAvatar(file)
    form.avatar_url = res.avatar_url
    ElMessage.success('头像上传成功')
  } catch {}
  // 清空 input 以便再次选择同一文件
  e.target.value = ''
}

async function handleSave() {
  try {
    await formRef.value?.validate()
  } catch {
    return
  }

  saving.value = true
  try {
    const data = {
      nickname: form.nickname,
      phone: form.phone || '',
      school: form.school || '',
      target_score: form.target_score || null,
    }
    await userStore.updateProfile(data)
    ElMessage.success('资料已保存')
    router.back()
  } catch {
    ElMessage.error('保存失败')
  } finally {
    saving.value = false
  }
}

onMounted(() => {
  // 填充当前信息
  const info = userStore.userInfo
  form.nickname = info.nickname || ''
  form.avatar_url = info.avatar_url || ''
  form.phone = info.phone || ''
  form.school = info.school || ''
  form.target_score = info.target_score || null
})
</script>

<style scoped>
.edit-profile-page {
  max-width: 600px;
  margin: 0 auto;
}

.page-header {
  display: flex;
  align-items: center;
  gap: var(--spacing-md);
  margin-bottom: var(--spacing-lg);
}

.page-header h2 {
  font-size: var(--font-size-xxl);
}

.edit-form {
  padding: var(--spacing-xl);
}

.avatar-edit {
  display: flex;
  align-items: center;
  gap: var(--spacing-lg);
}

.avatar-actions {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.form-tip {
  font-size: var(--font-size-xs);
  color: var(--color-text-placeholder);
  margin-top: 4px;
}

@media (max-width: 768px) {
  .edit-form {
    padding: var(--spacing-md);
  }
}
</style>
