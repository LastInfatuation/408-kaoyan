<template>
  <aside class="app-sidebar">
    <nav class="sidebar-nav">
      <div class="nav-section">
        <div class="nav-title">学习</div>
        <router-link to="/" class="nav-item" :class="{ active: $route.path === '/' }">
          <el-icon><HomeFilled /></el-icon>
          <span>首页</span>
        </router-link>
        <router-link to="/bank" class="nav-item" :class="{ active: $route.path.startsWith('/bank') }">
          <el-icon><Document /></el-icon>
          <span>题库</span>
        </router-link>
        <router-link to="/leaderboard" class="nav-item" :class="{ active: $route.path === '/leaderboard' }">
          <el-icon><Trophy /></el-icon>
          <span>刷题榜</span>
        </router-link>
        <router-link to="/vip" class="nav-item" :class="{ active: $route.path === '/vip' }">
          <el-icon><GoldMedal /></el-icon>
          <span>VIP</span>
        </router-link>
      </div>

      <div class="nav-section" v-if="userStore.isLoggedIn">
        <div class="nav-title">我的</div>
        <router-link to="/wrong" class="nav-item" :class="{ active: $route.path === '/wrong' }">
          <el-icon><Warning /></el-icon>
          <span>错题本</span>
        </router-link>
        <router-link to="/favorites" class="nav-item" :class="{ active: $route.path === '/favorites' }">
          <el-icon><Star /></el-icon>
          <span>收藏夹</span>
        </router-link>
        <router-link to="/history" class="nav-item" :class="{ active: $route.path === '/history' }">
          <el-icon><Clock /></el-icon>
          <span>刷题记录</span>
        </router-link>
        <router-link to="/notebook" class="nav-item" :class="{ active: $route.path === '/notebook' }">
          <el-icon><Notebook /></el-icon>
          <span>笔记本</span>
        </router-link>
        <router-link to="/profile" class="nav-item" :class="{ active: $route.path === '/profile' }">
          <el-icon><User /></el-icon>
          <span>个人中心</span>
        </router-link>
        <router-link to="/settings" class="nav-item" :class="{ active: $route.path === '/settings' }">
          <el-icon><Setting /></el-icon>
          <span>设置</span>
        </router-link>
      </div>

      <div class="nav-section" v-else>
        <router-link to="/login" class="nav-item login-prompt">
          <el-icon><User /></el-icon>
          <span>登录查看更多</span>
        </router-link>
      </div>
    </nav>
  </aside>
</template>

<script setup>
import { useUserStore } from '@/stores/user'
import { HomeFilled, Document, GoldMedal, Warning, Star, Clock, User, Setting, Notebook, Trophy } from '@element-plus/icons-vue'

const userStore = useUserStore()
</script>

<style scoped>
.app-sidebar {
  position: fixed;
  top: var(--header-height);
  left: 0;
  bottom: 0;
  width: var(--sidebar-width);
  background: var(--color-bg-white);
  border-right: 1px solid var(--color-border-lighter);
  overflow-y: auto;
  padding: var(--spacing-md) 0;
}

.sidebar-nav {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-sm);
  padding: 0 var(--spacing-sm);
}

.nav-section {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.nav-title {
  padding: var(--spacing-sm) var(--spacing-md);
  font-size: var(--font-size-xs);
  color: var(--color-text-secondary);
  text-transform: uppercase;
  font-weight: 600;
}

.nav-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px var(--spacing-md);
  border-radius: var(--radius-md);
  color: var(--color-text-regular);
  text-decoration: none;
  font-size: var(--font-size-md);
  transition: all var(--transition-fast);
}

.nav-item:hover {
  background: var(--color-bg);
  color: var(--color-primary);
}

.nav-item.active {
  background: var(--color-primary-bg);
  color: var(--color-primary);
  font-weight: 500;
}

.login-prompt {
  margin-top: var(--spacing-md);
  color: var(--color-text-secondary);
}
</style>
