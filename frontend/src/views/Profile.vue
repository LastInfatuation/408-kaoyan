<template>
  <div class="profile-page">
    <!-- 用户信息卡片 -->
    <div class="profile-header card">
      <div class="avatar-section">
        <el-avatar :size="72" :src="userStore.userInfo.avatar_url">
          {{ (userStore.userInfo.nickname || '用')[0] }}
        </el-avatar>
        <div class="user-info">
          <h2>
            {{ userStore.userInfo.nickname || '用户' }}
            <span class="vip-badge" v-if="userStore.isVip">VIP</span>
          </h2>
          <p class="user-meta">
            注册于 {{ formatDate(userStore.userInfo.created_at) }}
            <span v-if="userStore.isVip" style="color: #d48806;">
              · VIP {{ formatVipExpire(userStore.userInfo.vip_expire_at) }}
            </span>
          </p>
          <div class="profile-tags" v-if="userStore.userInfo.school || userStore.userInfo.target_score || userStore.userInfo.phone">
            <el-tag v-if="userStore.userInfo.school" size="small" type="info" effect="plain">
              <el-icon style="vertical-align: middle; margin-right: 3px;"><School /></el-icon>
              {{ userStore.userInfo.school }}
            </el-tag>
            <el-tag v-if="userStore.userInfo.target_score" size="small" type="info" effect="plain">
              <el-icon style="vertical-align: middle; margin-right: 3px;"><Aim /></el-icon>
              目标 {{ userStore.userInfo.target_score }}分
            </el-tag>
            <el-tag v-if="userStore.userInfo.phone" size="small" type="info" effect="plain">
              <el-icon style="vertical-align: middle; margin-right: 3px;"><Phone /></el-icon>
              {{ userStore.userInfo.phone }}
            </el-tag>
          </div>
        </div>
        <el-button type="primary" plain @click="$router.push('/settings/edit')">
          编辑资料
        </el-button>
      </div>
    </div>

    <!-- 学习统计 -->
    <div class="stats-section">
      <h3 class="section-title">学习统计</h3>
      <div class="stats-grid">
        <div class="stat-card card">
          <el-icon color="#409eff" :size="28"><EditPen /></el-icon>
          <div class="stat-value">{{ userStore.userInfo.total_questions_answered || 0 }}</div>
          <div class="stat-label">做题总数</div>
        </div>
        <div class="stat-card card">
          <el-icon color="#67c23a" :size="28"><Select /></el-icon>
          <div class="stat-value">{{ formatPercent(userStore.userInfo.correct_rate) }}</div>
          <div class="stat-label">正确率</div>
        </div>
        <div class="stat-card card">
          <el-icon color="#e6a23c" :size="28"><Calendar /></el-icon>
          <div class="stat-value">{{ userStore.userInfo.streak_days || 0 }}</div>
          <div class="stat-label">连续打卡</div>
        </div>
      </div>
    </div>

    <!-- VIP开通引导 -->
    <div class="vip-section card" v-if="!userStore.isVip" @click="$router.push('/vip')">
      <div class="vip-content">
        <el-icon color="#d48806" :size="24"><GoldMedal /></el-icon>
        <div>
          <strong>开通VIP会员</strong>
          <p>解锁全部题目、高级统计等功能</p>
        </div>
      </div>
      <el-button type="warning">去开通</el-button>
    </div>

    <!-- 功能入口 -->
    <div class="menu-section card">
      <div class="menu-item" @click="$router.push('/wrong')">
        <div class="menu-left">
          <el-icon color="#f56c6c"><Warning /></el-icon>
          <span>错题本</span>
        </div>
        <el-icon><ArrowRight /></el-icon>
      </div>
      <div class="menu-item" @click="$router.push('/favorites')">
        <div class="menu-left">
          <el-icon color="#e6a23c"><Star /></el-icon>
          <span>收藏夹</span>
        </div>
        <el-icon><ArrowRight /></el-icon>
      </div>
      <div class="menu-item" @click="$router.push('/history')">
        <div class="menu-left">
          <el-icon color="#909399"><Clock /></el-icon>
          <span>刷题记录</span>
        </div>
        <el-icon><ArrowRight /></el-icon>
      </div>
      <div class="menu-item" @click="$router.push('/settings')">
        <div class="menu-left">
          <el-icon color="#909399"><Setting /></el-icon>
          <span>设置</span>
        </div>
        <el-icon><ArrowRight /></el-icon>
      </div>
    </div>
  </div>
</template>

<script setup>
import { onMounted } from 'vue'
import { useUserStore } from '@/stores/user'
import { formatPercent, formatDate, formatVipExpire } from '@/utils/format'
import {
  EditPen, Select, Calendar, GoldMedal,
  Warning, Star, Setting, ArrowRight, Clock,
  School, Aim, Phone,
} from '@element-plus/icons-vue'

const userStore = useUserStore()

onMounted(() => {
  if (userStore.isLoggedIn) {
    userStore.fetchProfile()
  }
})
</script>

<style scoped>
.profile-page {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-lg);
  max-width: 700px;
  margin: 0 auto;
}

.avatar-section {
  display: flex;
  align-items: center;
  gap: var(--spacing-lg);
}

.user-info {
  flex: 1;
}

.user-info h2 {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: var(--font-size-xxl);
  margin-bottom: 4px;
}

.user-meta {
  font-size: var(--font-size-sm);
  color: var(--color-text-secondary);
}

.profile-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin-top: 8px;
}

.profile-tags .el-tag {
  font-size: var(--font-size-xs);
}

.section-title {
  font-size: var(--font-size-lg);
  margin-bottom: var(--spacing-md);
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: var(--spacing-md);
}

.stat-card {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
  padding: var(--spacing-lg);
  text-align: center;
}

.stat-card .stat-value {
  font-size: 24px;
}

.vip-section {
  display: flex;
  align-items: center;
  justify-content: space-between;
  cursor: pointer;
  border: 1px solid #ffe7ba;
  background: linear-gradient(135deg, #fffbe6, #fff7e6);
}

.vip-content {
  display: flex;
  align-items: center;
  gap: var(--spacing-md);
}

.vip-content p {
  font-size: var(--font-size-sm);
  color: var(--color-text-secondary);
  margin-top: 2px;
}

.menu-section {
  padding: 0;
  overflow: hidden;
}

.menu-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: var(--spacing-md) var(--spacing-lg);
  cursor: pointer;
  border-bottom: 1px solid var(--color-border-lighter);
  transition: background var(--transition-fast);
}

.menu-item:last-child {
  border-bottom: none;
}

.menu-item:hover {
  background: var(--color-bg);
}

.menu-left {
  display: flex;
  align-items: center;
  gap: var(--spacing-md);
  font-size: var(--font-size-md);
}

@media (max-width: 768px) {
  .avatar-section {
    flex-direction: column;
    text-align: center;
  }

  .stats-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}
</style>
