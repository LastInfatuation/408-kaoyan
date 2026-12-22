<template>
  <div class="home-page">
    <!-- 欢迎区 / 统计概览 -->
    <div class="overview-section" v-if="userStore.isLoggedIn">
      <div class="welcome-text">
        <h2>你好，{{ userStore.userInfo.nickname || '同学' }} 👋</h2>
        <p class="today-tip">今天也是加油的一天！</p>
      </div>
      <div class="stats-grid">
        <div class="stat-card card">
          <div class="stat-icon" style="background: var(--color-primary-bg); color: var(--color-primary);">
            <el-icon :size="24"><EditPen /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ userStore.userInfo.total_questions_answered || 0 }}</div>
            <div class="stat-label">做题总数</div>
          </div>
        </div>
        <div class="stat-card card">
          <div class="stat-icon" style="background: #f0f9eb; color: var(--color-success);">
            <el-icon :size="24"><Select /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ formatPercent(userStore.userInfo.correct_rate) }}</div>
            <div class="stat-label">正确率</div>
          </div>
        </div>
        <div class="stat-card card">
          <div class="stat-icon" style="background: #fdf6ec; color: var(--color-warning);">
            <el-icon :size="24"><Calendar /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ userStore.userInfo.streak_days || 0 }}</div>
            <div class="stat-label">连续打卡(天)</div>
          </div>
        </div>
      </div>
    </div>

    <!-- 未登录引导 -->
    <div class="guest-section" v-else>
      <div class="guest-card card">
        <h2>🎉 欢迎来到 408考研刷题平台</h2>
        <p>覆盖数据结构、计算机组成原理、操作系统、计算机网络四门科目</p>
        <p>新用户注册送 <strong>3个月VIP</strong></p>
        <div class="guest-actions">
          <el-button type="primary" size="large" @click="$router.push('/register')">立即注册</el-button>
          <el-button size="large" @click="$router.push('/login')">已有账号登录</el-button>
        </div>
      </div>
    </div>

    <!-- 四科入口 -->
    <div class="subjects-section">
      <h3 class="section-title">科目选择</h3>
      <div class="subjects-grid">
        <router-link
          v-for="sub in subjectList"
          :key="sub.code"
          :to="`/bank/${sub.code}`"
          class="subject-card card"
        >
          <div class="subject-icon" :style="{ background: sub.color + '15', color: sub.color }">
            <el-icon :size="32"><component :is="sub.icon" /></el-icon>
          </div>
          <div class="subject-info">
            <h4>{{ sub.name }}</h4>
            <span class="question-count">{{ sub.question_count || 0 }} 题</span>
          </div>
          <el-icon class="arrow"><ArrowRight /></el-icon>
        </router-link>
      </div>
    </div>

    <!-- 快捷功能 -->
    <div class="shortcuts-section" v-if="userStore.isLoggedIn">
      <h3 class="section-title">快捷功能</h3>
      <div class="shortcuts-grid">
        <router-link to="/wrong" class="shortcut-item card">
          <el-icon color="#f56c6c" :size="20"><Warning /></el-icon>
          <span>错题本</span>
        </router-link>
        <router-link to="/favorites" class="shortcut-item card">
          <el-icon color="#e6a23c" :size="20"><Star /></el-icon>
          <span>收藏夹</span>
        </router-link>
        <router-link to="/history" class="shortcut-item card">
          <el-icon color="#909399" :size="20"><Clock /></el-icon>
          <span>刷题记录</span>
        </router-link>
        <router-link to="/notebook" class="shortcut-item card">
          <el-icon color="#67c23a" :size="20"><Notebook /></el-icon>
          <span>笔记本</span>
        </router-link>
        <router-link to="/leaderboard" class="shortcut-item card">
          <el-icon color="#f56c6c" :size="20"><Trophy /></el-icon>
          <span>刷题榜</span>
        </router-link>
        <router-link to="/bank" class="shortcut-item card">
          <el-icon color="#409eff" :size="20"><Document /></el-icon>
          <span>全部题库</span>
        </router-link>
        <router-link to="/vip" class="shortcut-item card" v-if="!userStore.isVip">
          <el-icon color="#d48806" :size="20"><GoldMedal /></el-icon>
          <span>开通VIP</span>
        </router-link>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, markRaw } from 'vue'
import { useUserStore } from '@/stores/user'
import { getSubjects } from '@/api/questions'
import { formatPercent } from '@/utils/format'
import { SUBJECTS } from '@/utils/constants'
import {
  EditPen, Select, Calendar, GoldMedal, ArrowRight,
  Warning, Star, Document, DataAnalysis, Cpu, Monitor, Connection, Clock, Notebook, Trophy,
} from '@element-plus/icons-vue'

const userStore = useUserStore()
const subjectList = ref([])

const subjectIcons = {
  ds: markRaw(DataAnalysis),
  co: markRaw(Cpu),
  os: markRaw(Monitor),
  cn: markRaw(Connection),
}

onMounted(async () => {
  try {
    const res = await getSubjects()
    subjectList.value = (res || []).map(s => ({
      ...s,
      icon: subjectIcons[s.code] || DataAnalysis,
      color: SUBJECTS[s.code]?.color || '#409eff',
    }))
  } catch {
    subjectList.value = Object.values(SUBJECTS).map(s => ({
      ...s,
      question_count: 0,
    }))
  }
})
</script>

<style scoped>
.home-page {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-xl);
}

/* 欢迎区 */
.welcome-text h2 {
  font-size: 22px;
  margin-bottom: 4px;
}

.today-tip {
  color: var(--color-text-secondary);
  font-size: var(--font-size-sm);
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
  gap: var(--spacing-md);
  margin-top: var(--spacing-lg);
}

.stat-card {
  display: flex;
  align-items: center;
  gap: var(--spacing-md);
}

.stat-icon {
  width: 48px;
  height: 48px;
  border-radius: var(--radius-md);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.stat-info .stat-value {
  font-size: 22px;
  font-weight: 700;
}

.stat-info .stat-label {
  font-size: var(--font-size-sm);
  color: var(--color-text-secondary);
}

/* 未登录引导 */
.guest-card {
  text-align: center;
  padding: var(--spacing-xl) var(--spacing-lg);
}

.guest-card h2 {
  margin-bottom: var(--spacing-md);
}

.guest-card p {
  color: var(--color-text-regular);
  margin-bottom: var(--spacing-sm);
}

.guest-actions {
  margin-top: var(--spacing-lg);
  display: flex;
  gap: var(--spacing-md);
  justify-content: center;
}

/* 科目 */
.section-title {
  font-size: var(--font-size-lg);
  margin-bottom: var(--spacing-md);
  color: var(--color-text-primary);
}

.subjects-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: var(--spacing-md);
}

.subject-card {
  display: flex;
  align-items: center;
  gap: var(--spacing-md);
  text-decoration: none;
  color: inherit;
  cursor: pointer;
}

.subject-icon {
  width: 56px;
  height: 56px;
  border-radius: var(--radius-md);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.subject-info {
  flex: 1;
}

.subject-info h4 {
  font-size: var(--font-size-lg);
  margin-bottom: 2px;
}

.question-count {
  font-size: var(--font-size-sm);
  color: var(--color-text-secondary);
}

.arrow {
  color: var(--color-text-placeholder);
}

/* 快捷功能 */
.shortcuts-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: var(--spacing-md);
}

.shortcuts-grid .shortcut-item:nth-child(n+5) {
  grid-column: span 1;
}

/* 第二行3列居中 */
@media (min-width: 769px) {
  .shortcuts-grid {
    grid-template-columns: repeat(4, 1fr);
  }
  .shortcut-item:nth-child(5) {
    grid-column: 1 / 2;
  }
  .shortcut-item:nth-child(6) {
    grid-column: 2 / 3;
  }
  .shortcut-item:nth-child(7) {
    grid-column: 3 / 4;
  }
}

.shortcut-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: var(--spacing-sm);
  padding: var(--spacing-lg) var(--spacing-md);
  text-decoration: none;
  color: var(--color-text-regular);
  font-size: var(--font-size-sm);
  cursor: pointer;
  transition: all var(--transition-fast);
}

.shortcut-item:hover {
  color: var(--color-primary);
  transform: translateY(-2px);
}

/* 移动端适配 */
@media (max-width: 768px) {
  .subjects-grid {
    grid-template-columns: 1fr;
  }

  .shortcuts-grid {
    grid-template-columns: repeat(3, 1fr);
  }

  .stats-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}
</style>
