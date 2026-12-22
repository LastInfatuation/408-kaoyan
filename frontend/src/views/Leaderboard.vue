<template>
  <div class="leaderboard-page">
    <!-- 页面标题 -->
    <div class="page-header">
      <h1>🏆 刷题榜</h1>
      <p class="subtitle">看看谁是卷王！</p>
    </div>

    <!-- 评分规则说明 -->
    <div class="rules-card card">
      <div class="rules-header" @click="rulesExpanded = !rulesExpanded">
        <span class="rules-title">📌 评分规则</span>
        <el-icon :class="{ rotated: rulesExpanded }"><ArrowDown /></el-icon>
      </div>
      <div v-if="rulesExpanded" class="rules-content">
        <div class="rules-grid">
          <div class="rule-item">
            <span class="rule-percent">50%</span>
            <span class="rule-name">刷题量</span>
          </div>
          <div class="rule-item">
            <span class="rule-percent">25%</span>
            <span class="rule-name">学习时长</span>
          </div>
          <div class="rule-item">
            <span class="rule-percent">15%</span>
            <span class="rule-name">正确率</span>
          </div>
          <div class="rule-item">
            <span class="rule-percent">10%</span>
            <span class="rule-name">知识覆盖率</span>
          </div>
        </div>
        <p class="rules-tip">综合评分 = 正确率分 + 题量分 + 时长分 + 覆盖率分</p>
      </div>
    </div>

    <!-- 我的状态控制条 -->
    <div class="my-status-card card">
      <template v-if="!isLoggedIn">
        <div class="not-login-tip">
          <el-icon><User /></el-icon>
          <span>登录后可参与刷题榜</span>
          <el-button type="primary" size="small" @click="$router.push('/login')">去登录</el-button>
        </div>
      </template>

      <template v-else-if="!myConfig || !myConfig.is_joined">
        <!-- 未上榜状态 -->
        <div class="not-joined-tip">
          <div class="tip-left">
            <el-icon><Trophy /></el-icon>
            <span>你还未上榜</span>
          </div>
          <el-button type="primary" @click="openJoinDialog">
            参与榜单
          </el-button>
        </div>
      </template>

      <template v-else>
        <!-- 已上榜状态 -->
        <div class="joined-status">
          <div class="status-top">
            <div class="status-info">
              <span class="my-rank">第 {{ myConfig.rank || '-' }} 名</span>
              <span class="my-name">{{ myConfig.display_name }}</span>
              <span class="my-score">{{ myConfig.total_score }} 分</span>
            </div>
            <el-button type="danger" plain size="small" @click="handleLeave">
              退出榜单
            </el-button>
          </div>

          <div class="status-controls">
            <div class="control-item">
              <span class="control-label">上榜化名：</span>
              <span class="control-value">{{ myConfig.display_name }}</span>
              <el-button
                v-if="myConfig.can_change_name"
                type="primary" link size="small"
                @click="showEditNameDialog = true"
              >
                修改
              </el-button>
              <el-tag v-else size="small" type="info">
                {{ formatDaysLeft(myConfig.days_until_name_change) }}后可修改
              </el-tag>
            </div>
            <div class="control-item">
              <el-checkbox v-model="showAvatar" @change="handlePrivacyChange('show_avatar', $event)">
                显示头像
              </el-checkbox>
              <el-checkbox v-model="showSchool" @change="handlePrivacyChange('show_school', $event)">
                显示学校
              </el-checkbox>
              <el-checkbox v-model="showTarget" @change="handlePrivacyChange('show_target', $event)">
                显示目标分数
              </el-checkbox>
            </div>
          </div>
        </div>
      </template>
    </div>

    <!-- 榜单列表 -->
    <div class="leaderboard-list">
      <div v-if="loading" class="loading-state" v-loading="true"></div>

      <template v-else-if="list.length > 0">
        <div
          v-for="(item, index) in list"
          :key="item.username"
          class="rank-item card"
          :class="{ 'is-top3': item.rank <= 3 }"
          @click="showUserDetail(item)"
        >
          <!-- 排名 -->
          <div class="rank-badge" :class="`rank-${item.rank}`">
            <span v-if="item.rank === 1" class="medal gold">🥇</span>
            <span v-else-if="item.rank === 2" class="medal silver">🥈</span>
            <span v-else-if="item.rank === 3" class="medal bronze">🥉</span>
            <span v-else class="rank-num">{{ item.rank }}</span>
          </div>

          <!-- 用户信息 -->
          <div class="user-info">
            <el-avatar
              v-if="item.avatar_url"
              :src="fixAvatarUrl(item.avatar_url)"
              :size="40"
              class="user-avatar"
            />
            <div v-else class="user-avatar-placeholder">
              <el-icon :size="20"><User /></el-icon>
            </div>
            <div class="user-detail">
              <span class="user-name">{{ item.display_name }}</span>
              <span v-if="item.school" class="user-school">{{ item.school }}</span>
            </div>
          </div>

          <!-- 统计数据 -->
          <div class="stats-row">
            <div class="stat-item">
              <span class="stat-value">{{ item.correct_rate }}%</span>
              <span class="stat-label">正确率</span>
            </div>
            <div class="stat-item">
              <span class="stat-value">{{ item.total_questions }}</span>
              <span class="stat-label">题量</span>
            </div>
            <div class="stat-item">
              <span class="stat-value">{{ formatTime(item.total_time_minutes) }}</span>
              <span class="stat-label">时长</span>
            </div>
          </div>

          <!-- 综合评分 -->
          <div class="score-display">
            <span class="score-value">{{ item.total_score }}</span>
            <span class="score-label">分</span>
          </div>
        </div>

        <!-- 分页 -->
        <div class="pagination-wrapper" v-if="total > pageSize">
          <el-pagination
            v-model:current-page="currentPage"
            :page-size="pageSize"
            :total="total"
            layout="prev, pager, next"
            @current-change="fetchList"
          />
        </div>
      </template>

      <el-empty v-else description="暂无上榜用户，快来成为第一个吧！" />
    </div>

    <!-- 参与榜单对话框 -->
    <el-dialog
      v-model="showJoinDialog"
      title="参与刷题榜"
      width="500px"
      :close-on-click-modal="false"
    >
      <el-form :model="joinForm" label-width="100px">
        <!-- 已有化名（重新参与） -->
        <el-form-item v-if="myConfig?.display_name" label="上榜化名">
          <div class="existing-name">
            <span class="name-value">{{ myConfig.display_name }}</span>
            <el-tag size="small" type="success">沿用已有</el-tag>
          </div>
        </el-form-item>
        <!-- 首次参与，需要填写化名 -->
        <el-form-item v-else label="上榜化名" required>
          <el-input
            v-model="joinForm.display_name"
            placeholder="设置你的上榜名称（2-20字符）"
            maxlength="20"
            show-word-limit
          />
        </el-form-item>
        <el-form-item label="隐私设置">
          <div class="privacy-options">
            <el-checkbox v-model="joinForm.show_avatar">显示头像</el-checkbox>
            <el-checkbox v-model="joinForm.show_school">显示学校</el-checkbox>
            <el-checkbox v-model="joinForm.show_target">显示目标分数</el-checkbox>
          </div>
        </el-form-item>
        <el-alert
          type="info"
          :closable="false"
          show-icon
        >
          <template #title>
            参与后，你的刷题数据将对所有用户可见
          </template>
        </el-alert>
      </el-form>
      <template #footer>
        <el-button @click="showJoinDialog = false">取消</el-button>
        <el-button type="primary" :loading="joining" @click="handleJoin">
          确认参与
        </el-button>
      </template>
    </el-dialog>

    <!-- 修改化名对话框 -->
    <el-dialog
      v-model="showEditNameDialog"
      title="修改上榜化名"
      width="400px"
    >
      <el-form>
        <el-form-item label="新化名">
          <el-input
            v-model="newDisplayName"
            placeholder="输入新的上榜名称"
            maxlength="20"
            show-word-limit
          />
        </el-form-item>
        <p class="edit-tip">
          <el-icon><Warning /></el-icon>
          化名修改需要间隔7天，请谨慎设置！
        </p>
      </el-form>
      <template #footer>
        <el-button @click="showEditNameDialog = false">取消</el-button>
        <el-button type="primary" :loading="savingName" @click="handleUpdateName">
          保存
        </el-button>
      </template>
    </el-dialog>

    <!-- 用户详情对话框 -->
    <el-dialog
      v-model="showDetailDialog"
      title="用户详情"
      width="450px"
    >
      <div v-if="selectedUser" class="user-detail-content">
        <div class="detail-header">
          <el-avatar
            v-if="selectedUser.avatar_url"
            :src="fixAvatarUrl(selectedUser.avatar_url)"
            :size="64"
          />
          <div v-else class="avatar-placeholder large">
            <el-icon :size="32"><User /></el-icon>
          </div>
          <div class="detail-names">
            <h3>{{ selectedUser.display_name }}</h3>
            <el-tag v-if="selectedUser.rank <= 3" type="warning" size="small">
              第 {{ selectedUser.rank }} 名
            </el-tag>
          </div>
        </div>

        <div class="detail-info">
          <div v-if="selectedUser.school" class="info-row">
            <span class="info-label">学校：</span>
            <span class="info-value">{{ selectedUser.school }}</span>
          </div>
          <div v-if="selectedUser.target_score" class="info-row">
            <span class="info-label">目标分数：</span>
            <span class="info-value">{{ selectedUser.target_score }}</span>
          </div>
        </div>

        <div class="detail-stats">
          <div class="detail-stat">
            <span class="stat-num">{{ selectedUser.correct_rate }}%</span>
            <span class="stat-desc">正确率</span>
          </div>
          <div class="detail-stat">
            <span class="stat-num">{{ selectedUser.total_questions }}</span>
            <span class="stat-desc">刷题量</span>
          </div>
          <div class="detail-stat">
            <span class="stat-num">{{ formatTime(selectedUser.total_time_minutes) }}</span>
            <span class="stat-desc">学习时长</span>
          </div>
          <div class="detail-stat">
            <span class="stat-num">{{ selectedUser.distinct_count }}</span>
            <span class="stat-desc">去重题数</span>
          </div>
          <div class="detail-stat">
            <span class="stat-num">{{ selectedUser.mastered_count }}</span>
            <span class="stat-desc">已掌握</span>
          </div>
        </div>

        <div class="detail-score">
          <span class="score-label">综合评分</span>
          <span class="score-num">{{ selectedUser.total_score }}</span>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { ArrowDown, User, Trophy, Warning } from '@element-plus/icons-vue'
import { useUserStore } from '@/stores/user'
import {
  getLeaderboard,
  getMyLeaderboardConfig,
  joinLeaderboard,
  leaveLeaderboard,
  updateLeaderboardConfig,
} from '@/api/leaderboard'

const userStore = useUserStore()
const isLoggedIn = computed(() => userStore.isLoggedIn)

// 头像URL处理（自动适配本地/远程环境）
const fixAvatarUrl = (url) => {
  if (!url) return ''
  // 如果是相对路径，拼当前页面origin
  if (url.startsWith('/')) {
    return window.location.origin + url
  }
  // 如果是本地地址，替换为当前origin
  if (url.includes('127.0.0.1') || url.includes('localhost')) {
    return window.location.origin + url.replace(/^http:\/\/[^/]+/, '')
  }
  return url
}

// 状态
const loading = ref(false)
const list = ref([])
const total = ref(0)
const currentPage = ref(1)
const pageSize = ref(20)
const rulesExpanded = ref(true)

// 我的配置
const myConfig = ref(null)

// 参与榜单
const showJoinDialog = ref(false)
const joining = ref(false)
const joinForm = ref({
  display_name: '',
  show_avatar: true,
  show_school: true,
  show_target: true,
})

// 修改化名
const showEditNameDialog = ref(false)
const newDisplayName = ref('')
const savingName = ref(false)

// 隐私设置
const showAvatar = ref(true)
const showSchool = ref(true)
const showTarget = ref(true)

// 用户详情
const showDetailDialog = ref(false)
const selectedUser = ref(null)

// 格式化时间
function formatTime(minutes) {
  if (!minutes) return '0分钟'
  if (minutes < 60) return `${Math.round(minutes)}分钟`
  const hours = Math.floor(minutes / 60)
  const mins = Math.round(minutes % 60)
  return `${hours}小时${mins > 0 ? mins + '分钟' : ''}`
}

// 格式化剩余天数（精确到小时）
function formatDaysLeft(days) {
  if (!days || days <= 0) return '7天'
  if (days >= 1) return `${days}天`
  // 不足1天，显示小时
  return `${Math.ceil(days * 24)}小时`
}

// 打开参与对话框
function openJoinDialog() {
  // 首次参与才用空表单（后端会验证必须填化名）
  // 已有化名时对话框会显示"沿用已有"标签，不显示输入框
  showJoinDialog.value = true
}

// 获取榜单列表
async function fetchList() {
  loading.value = true
  try {
    const res = await getLeaderboard({
      page: currentPage.value,
      page_size: pageSize.value,
    })
    list.value = res.results || []
    total.value = res.total || 0
  } catch {
    ElMessage.error('获取榜单失败')
  } finally {
    loading.value = false
  }
}

// 获取我的配置
async function fetchMyConfig() {
  if (!isLoggedIn.value) return
  try {
    const res = await getMyLeaderboardConfig()
    myConfig.value = res
    showAvatar.value = res.show_avatar
    showSchool.value = res.show_school
    showTarget.value = res.show_target
  } catch {
    // 未参与榜单时返回 403，忽略
  }
}

// 参与榜单
async function handleJoin() {
  // 首次参与需要化名
  if (!myConfig.value?.display_name) {
    if (!joinForm.value.display_name || joinForm.value.display_name.trim().length < 2) {
      ElMessage.warning('请输入2-20字符的上榜化名')
      return
    }
    if (joinForm.value.display_name.length > 20) {
      ElMessage.warning('上榜化名不能超过20字符')
      return
    }
  }
  joining.value = true
  try {
    // 已有化名时只传隐私设置，不传 display_name
    const payload = {
      show_avatar: joinForm.value.show_avatar,
      show_school: joinForm.value.show_school,
      show_target: joinForm.value.show_target,
    }
    // 首次参与才传化名
    if (!myConfig.value?.display_name) {
      payload.display_name = joinForm.value.display_name.trim()
    }
    const res = await joinLeaderboard(payload)
    myConfig.value = res
    showJoinDialog.value = false
    ElMessage.success('恭喜上榜！')
    fetchList()
  } catch (e) {
    ElMessage.error(e.response?.data?.error || '参与榜单失败')
  } finally {
    joining.value = false
  }
}

// 退出榜单
async function handleLeave() {
  try {
    await ElMessageBox.confirm(
      '确定要退出刷题榜吗？退出后你的数据将不再显示在榜单上。',
      '退出榜单',
      { confirmButtonText: '确定退出', cancelButtonText: '取消', type: 'warning' }
    )
    await leaveLeaderboard()
    myConfig.value = { is_joined: false }
    ElMessage.success('已退出榜单')
    fetchList()
  } catch {
    // 用户取消
  }
}

// 修改化名
async function handleUpdateName() {
  if (!newDisplayName.value || newDisplayName.value.length < 2) {
    ElMessage.warning('请输入2-20字符的化名')
    return
  }
  savingName.value = true
  try {
    const res = await updateLeaderboardConfig({ display_name: newDisplayName.value })
    myConfig.value = res
    showEditNameDialog.value = false
    newDisplayName.value = ''
    ElMessage.success('化名已更新')
  } catch (e) {
    ElMessage.error(e.response?.data?.error || '修改失败')
  } finally {
    savingName.value = false
  }
}

// 修改隐私设置
async function handlePrivacyChange(field, value) {
  try {
    const data = {}
    data[field] = value
    const res = await updateLeaderboardConfig(data)
    myConfig.value = res
    ElMessage.success('设置已更新')
  } catch (e) {
    ElMessage.error(e.response?.data?.error || '设置失败')
    // 恢复原值
    if (field === 'show_avatar') showAvatar.value = !value
    if (field === 'show_school') showSchool.value = !value
    if (field === 'show_target') showTarget.value = !value
  }
}

// 查看用户详情
function showUserDetail(user) {
  selectedUser.value = user
  showDetailDialog.value = true
}

onMounted(() => {
  fetchList()
  fetchMyConfig()
})
</script>

<style scoped>
.leaderboard-page {
  max-width: 800px;
  margin: 0 auto;
  display: flex;
  flex-direction: column;
  gap: var(--spacing-md);
  padding-bottom: 40px;
}

.page-header {
  text-align: center;
  margin-bottom: var(--spacing-sm);
}

.page-header h1 {
  font-size: 28px;
  margin-bottom: 4px;
}

.subtitle {
  color: var(--color-text-secondary);
  font-size: var(--font-size-sm);
}

/* 评分规则 */
.rules-card {
  padding: 0;
  overflow: hidden;
}

.rules-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: var(--spacing-md);
  cursor: pointer;
  user-select: none;
}

.rules-title {
  font-weight: 600;
}

.rules-header .el-icon {
  transition: transform 0.3s;
}

.rules-header .el-icon.rotated {
  transform: rotate(180deg);
}

.rules-content {
  padding: 0 var(--spacing-md) var(--spacing-md);
}

.rules-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: var(--spacing-sm);
  margin-bottom: var(--spacing-sm);
}

.rule-item {
  text-align: center;
  padding: var(--spacing-sm);
  background: var(--color-bg);
  border-radius: var(--radius-sm);
}

.rule-percent {
  display: block;
  font-size: 20px;
  font-weight: 700;
  color: var(--color-primary);
}

.rule-name {
  font-size: var(--font-size-sm);
  color: var(--color-text-secondary);
}

.rules-tip {
  text-align: center;
  font-size: var(--font-size-xs);
  color: var(--color-text-hint);
  margin: 0;
}

/* 我的状态 */
.my-status-card {
  padding: var(--spacing-md);
}

.not-login-tip,
.not-joined-tip {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.tip-left {
  display: flex;
  align-items: center;
  gap: var(--spacing-sm);
  color: var(--color-text-secondary);
}

.joined-status {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-md);
}

.status-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.status-info {
  display: flex;
  align-items: center;
  gap: var(--spacing-md);
}

.my-rank {
  font-size: 18px;
  font-weight: 700;
  color: var(--color-primary);
}

.my-name {
  font-size: 16px;
  font-weight: 600;
}

.my-score {
  color: var(--color-text-secondary);
}

.status-controls {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-sm);
  padding-top: var(--spacing-md);
  border-top: 1px solid var(--color-border-light);
}

.control-item {
  display: flex;
  align-items: center;
  gap: var(--spacing-sm);
  font-size: var(--font-size-sm);
}

.control-label {
  color: var(--color-text-secondary);
}

.control-value {
  font-weight: 500;
}

.privacy-options {
  display: flex;
  gap: var(--spacing-lg);
}

/* 榜单列表 */
.leaderboard-list {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-sm);
}

.loading-state {
  min-height: 300px;
}

.rank-item {
  display: flex;
  align-items: center;
  gap: var(--spacing-md);
  padding: var(--spacing-md);
  cursor: pointer;
  transition: all var(--transition-fast);
}

.rank-item:hover {
  transform: translateX(4px);
  box-shadow: var(--shadow-sm);
}

.rank-item.is-top3 {
  border-left: 3px solid var(--color-primary);
}

.rank-badge {
  width: 40px;
  text-align: center;
}

.medal {
  font-size: 28px;
}

.rank-num {
  font-size: 18px;
  font-weight: 700;
  color: var(--color-text-secondary);
}

.user-info {
  display: flex;
  align-items: center;
  gap: var(--spacing-sm);
  flex: 1;
  min-width: 0;
}

.user-avatar,
.user-avatar-placeholder {
  flex-shrink: 0;
}

.user-avatar-placeholder {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background: var(--color-bg);
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--color-text-hint);
}

.user-detail {
  min-width: 0;
}

.user-name {
  display: block;
  font-weight: 600;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.user-school {
  font-size: var(--font-size-xs);
  color: var(--color-text-hint);
}

.stats-row {
  display: flex;
  gap: var(--spacing-lg);
}

.stat-item {
  text-align: center;
  min-width: 50px;
}

.stat-value {
  display: block;
  font-weight: 600;
  font-size: var(--font-size-sm);
}

.stat-label {
  font-size: var(--font-size-xs);
  color: var(--color-text-hint);
}

.score-display {
  text-align: right;
  min-width: 60px;
}

.score-value {
  font-size: 20px;
  font-weight: 700;
  color: var(--color-primary);
}

.score-label {
  font-size: var(--font-size-xs);
  color: var(--color-text-hint);
  margin-left: 2px;
}

/* 分页 */
.pagination-wrapper {
  display: flex;
  justify-content: center;
  padding-top: var(--spacing-md);
}

/* 参与对话框 */
.privacy-options {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-sm);
}

/* 修改化名 */
.edit-tip {
  font-size: var(--font-size-xs);
  color: var(--color-text-hint);
  display: flex;
  align-items: center;
  gap: 4px;
  margin-top: var(--spacing-sm);
}

/* 沿用化名提示 */
.existing-name {
  display: flex;
  align-items: center;
  gap: var(--spacing-sm);
}

.name-value {
  font-weight: 600;
  font-size: 16px;
}

/* 用户详情 */
.user-detail-content {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-md);
}

.detail-header {
  display: flex;
  align-items: center;
  gap: var(--spacing-md);
  padding-bottom: var(--spacing-md);
  border-bottom: 1px solid var(--color-border-light);
}

.avatar-placeholder.large {
  width: 64px;
  height: 64px;
  border-radius: 50%;
  background: var(--color-bg);
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--color-text-hint);
}

.detail-names {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-xs);
}

.detail-names h3 {
  margin: 0;
}

.detail-info {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-xs);
}

.info-row {
  font-size: var(--font-size-sm);
}

.info-label {
  color: var(--color-text-secondary);
}

.detail-stats {
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  gap: var(--spacing-sm);
  padding: var(--spacing-md);
  background: var(--color-bg);
  border-radius: var(--radius-md);
}

.detail-stat {
  text-align: center;
}

.stat-num {
  display: block;
  font-size: 16px;
  font-weight: 700;
  color: var(--color-primary);
}

.stat-desc {
  font-size: var(--font-size-xs);
  color: var(--color-text-secondary);
}

.detail-score {
  text-align: center;
  padding: var(--spacing-md);
  background: linear-gradient(135deg, var(--color-primary-bg), #fff);
  border-radius: var(--radius-md);
}

.detail-score .score-label {
  display: block;
  font-size: var(--font-size-sm);
  color: var(--color-text-secondary);
  margin-bottom: 4px;
}

.detail-score .score-num {
  font-size: 36px;
  font-weight: 700;
  color: var(--color-primary);
}

@media (max-width: 640px) {
  .rules-grid {
    grid-template-columns: repeat(2, 1fr);
  }

  .rank-item {
    flex-wrap: wrap;
  }

  .stats-row {
    width: 100%;
    justify-content: space-around;
    margin-top: var(--spacing-sm);
  }

  .score-display {
    width: 100%;
    text-align: center;
    margin-top: var(--spacing-sm);
  }

  .detail-stats {
    grid-template-columns: repeat(3, 1fr);
  }
}
</style>
