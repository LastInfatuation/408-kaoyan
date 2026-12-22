<template>
  <el-dialog
    :model-value="modelValue"
    title="意见反馈"
    width="500px"
    :close-on-click-modal="false"
    @update:model-value="$emit('update:modelValue', $event)"
    @closed="onClosed"
  >
    <!-- 未登录提示 -->
    <div v-if="!isLoggedIn" class="login-tip">
      <p>请先登录后再提交反馈</p>
      <el-button type="primary" @click="goLogin">去登录</el-button>
    </div>

    <!-- 聊天区域 -->
    <div v-else class="chat-container">
      <!-- 消息列表 -->
      <div class="message-list" ref="messageListRef">
        <!-- 欢迎消息（首次） -->
        <div v-if="messages.length === 0" class="welcome-tip">
          <div class="welcome-icon">💬</div>
          <p>欢迎向我们反馈问题或建议！</p>
          <p class="welcome-sub">您的反馈会被认真处理，管理员会尽快回复您。</p>
        </div>

        <!-- 消息气泡 -->
        <div
          v-for="msg in messages"
          :key="msg.id"
          class="message-item"
          :class="msg.sender_type"
        >
          <!-- 管理员头像 -->
          <div v-if="msg.sender_type === 'admin'" class="avatar admin-avatar">👤</div>

          <!-- 消息气泡 -->
          <div class="message-bubble" :class="msg.sender_type">
            <div class="bubble-content">{{ msg.content }}</div>
            <div class="bubble-time">{{ formatTime(msg.created_at) }}</div>
          </div>

          <!-- 用户头像 -->
          <div v-if="msg.sender_type === 'user'" class="avatar user-avatar">
            {{ userAvatarText }}
          </div>
        </div>

        <!-- 加载中 -->
        <div v-if="loading" class="loading-tip">
          <span class="loading-dot">...</span>
        </div>
      </div>

      <!-- 输入区域 -->
      <div class="input-area">
        <el-input
          v-model="inputText"
          type="textarea"
          :rows="2"
          placeholder="请输入您的反馈内容..."
          resize="none"
          :disabled="sending"
          @keydown.enter.ctrl="handleSend"
          @keydown.enter.exact.prevent
        />
        <div class="input-footer">
          <span class="input-hint">Ctrl+Enter 发送</span>
          <el-button
            type="primary"
            :loading="sending"
            :disabled="!inputText.trim()"
            @click="handleSend"
          >
            发送
          </el-button>
        </div>
      </div>
    </div>
  </el-dialog>
</template>

<script setup>
import { ref, computed, watch, nextTick, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { useAuth } from '@/composables/useAuth'
import {
  getFeedbackConversation,
  sendFeedbackMessage,
  markFeedbackRead,
} from '@/api/feedback'

const props = defineProps({
  modelValue: Boolean,
})
const emit = defineEmits(['update:modelValue'])

const router = useRouter()
const { isLoggedIn, userInfo } = useAuth()

const messages = ref([])
const inputText = ref('')
const loading = ref(false)
const sending = ref(false)
const messageListRef = ref(null)

// 用户头像文字
const userAvatarText = computed(() => {
  const name = userInfo.value?.username || userInfo.value?.nickname || '我'
  return name.slice(0, 1).toUpperCase()
})

// 格式化时间
function formatTime(timeStr) {
  if (!timeStr) return ''
  const date = new Date(timeStr)
  const now = new Date()
  const isToday = date.toDateString() === now.toDateString()

  if (isToday) {
    return date.toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' })
  }
  return date.toLocaleDateString('zh-CN', { month: 'short', day: 'numeric' }) +
    ' ' + date.toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' })
}

// 滚动到底部
function scrollToBottom() {
  nextTick(() => {
    if (messageListRef.value) {
      messageListRef.value.scrollTop = messageListRef.value.scrollHeight
    }
  })
}

// 加载会话
async function loadConversation() {
  if (!isLoggedIn.value) return
  loading.value = true
  try {
    const data = await getFeedbackConversation()
    messages.value = data.messages || []
    scrollToBottom()

    // 标记管理员消息为已读
    if (data.unread_count > 0) {
      await markFeedbackRead()
    }
  } catch (err) {
    // 可能是新建会话，无历史消息
    messages.value = []
  } finally {
    loading.value = false
  }
}

// 发送消息
async function handleSend() {
  const content = inputText.value.trim()
  if (!content || sending.value) return

  sending.value = true
  try {
    const data = await sendFeedbackMessage(content)
    messages.value = data.messages || []
    inputText.value = ''
    scrollToBottom()
  } catch (err) {
    // 错误已在拦截器处理
  } finally {
    sending.value = false
  }
}

// 跳转登录
function goLogin() {
  emit('update:modelValue', false)
  router.push('/login')
}

// 弹窗关闭时
function onClosed() {
  messages.value = []
  inputText.value = ''
}

// 监听弹窗打开
watch(() => props.modelValue, (val) => {
  if (val) {
    loadConversation()
  }
})

// 定时刷新（检测管理员回复）
let pollTimer = null
watch(() => props.modelValue, (val) => {
  if (val && isLoggedIn.value) {
    // 每30秒刷新一次，看是否有新回复
    pollTimer = setInterval(loadConversation, 30000)
  } else {
    clearInterval(pollTimer)
    pollTimer = null
  }
})
</script>

<style scoped>
.login-tip {
  text-align: center;
  padding: 40px 0;
  color: var(--color-text-secondary);
}

.login-tip p {
  margin-bottom: 20px;
}

.chat-container {
  display: flex;
  flex-direction: column;
  height: 450px;
}

/* 消息列表 */
.message-list {
  flex: 1;
  overflow-y: auto;
  padding: 16px;
  background: #f5f7fa;
  border-radius: 8px;
  margin-bottom: 12px;
  scroll-behavior: smooth;
}

.welcome-tip {
  text-align: center;
  padding: 30px 20px;
  color: var(--color-text-secondary);
}

.welcome-icon {
  font-size: 40px;
  margin-bottom: 10px;
}

.welcome-tip p {
  margin: 0;
  font-size: 14px;
}

.welcome-sub {
  font-size: 12px !important;
  margin-top: 6px !important;
  color: var(--color-text-placeholder);
}

.loading-tip {
  text-align: center;
  padding: 8px;
  color: #999;
}

/* 消息气泡 */
.message-item {
  display: flex;
  align-items: flex-end;
  margin-bottom: 16px;
  gap: 8px;
}

.message-item.user {
  flex-direction: row-reverse;
}

.avatar {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 14px;
  font-weight: bold;
  flex-shrink: 0;
}

.admin-avatar {
  background: #f0f0f0;
}

.user-avatar {
  background: #07c160;
  color: #fff;
}

.message-bubble {
  max-width: 75%;
  padding: 10px 14px;
  border-radius: 12px;
  font-size: 14px;
  line-height: 1.5;
}

.message-bubble.admin {
  background: #fff;
  color: #333;
  border-bottom-left-radius: 4px;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.08);
}

.message-bubble.user {
  background: #07c160;
  color: #fff;
  border-bottom-right-radius: 4px;
}

.bubble-content {
  word-break: break-word;
  white-space: pre-wrap;
}

.bubble-time {
  font-size: 11px;
  margin-top: 4px;
  opacity: 0.7;
  text-align: right;
}

/* 输入区域 */
.input-area {
  border-top: 1px solid var(--color-border);
  padding-top: 12px;
}

.input-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: 8px;
}

.input-hint {
  font-size: 12px;
  color: var(--color-text-placeholder);
}
</style>
