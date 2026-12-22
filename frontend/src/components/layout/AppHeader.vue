<template>
  <header class="app-header">
    <div class="header-left">
      <router-link to="/" class="logo">
        <el-icon :size="24" color="#409eff"><DataAnalysis /></el-icon>
        <span class="logo-text">408考研刷题</span>
      </router-link>
    </div>

    <div class="header-center hide-on-mobile">
      <el-menu
        :default-active="activeMenu"
        mode="horizontal"
        :ellipsis="false"
        router
      >
        <el-menu-item index="/">首页</el-menu-item>
        <el-menu-item index="/bank">题库</el-menu-item>
        <el-menu-item index="/leaderboard">刷题榜</el-menu-item>
        <el-menu-item index="/wrong" v-if="userStore.isLoggedIn">错题本</el-menu-item>
        <el-menu-item index="/favorites" v-if="userStore.isLoggedIn">收藏夹</el-menu-item>
        <el-menu-item index="/history" v-if="userStore.isLoggedIn">刷题记录</el-menu-item>
        <el-menu-item index="/notebook" v-if="userStore.isLoggedIn">笔记本</el-menu-item>
      </el-menu>
    </div>

    <div class="header-right">
      <template v-if="userStore.isLoggedIn">
        <router-link to="/vip" class="vip-btn" v-if="!userStore.isVip">
          <el-button type="warning" size="small" plain>开通VIP</el-button>
        </router-link>
        <el-dropdown trigger="click">
          <div class="user-avatar">
            <el-avatar :size="32" :src="userStore.userInfo.avatar_url">
              {{ (userStore.userInfo.nickname || '用')[0] }}
            </el-avatar>
            <span class="nickname hide-on-mobile">{{ userStore.userInfo.nickname || '用户' }}</span>
            <span class="vip-badge" v-if="userStore.isVip">VIP</span>
          </div>
          <template #dropdown>
            <el-dropdown-menu>
              <el-dropdown-item @click="$router.push('/profile')">
                <el-icon><User /></el-icon> 个人中心
              </el-dropdown-item>
              <el-dropdown-item @click="$router.push('/wrong')">
                <el-icon><Warning /></el-icon> 错题本
              </el-dropdown-item>
              <el-dropdown-item @click="$router.push('/favorites')">
                <el-icon><Star /></el-icon> 收藏夹
              </el-dropdown-item>
              <el-dropdown-item @click="$router.push('/history')">
                <el-icon><Clock /></el-icon> 刷题记录
              </el-dropdown-item>
              <el-dropdown-item @click="$router.push('/notebook')">
                <el-icon><Notebook /></el-icon> 笔记本
              </el-dropdown-item>
              <el-dropdown-item @click="$router.push('/settings')">
                <el-icon><Setting /></el-icon> 设置
              </el-dropdown-item>
              <el-dropdown-item divided @click="handleLogout">
                <el-icon><SwitchButton /></el-icon> 退出登录
              </el-dropdown-item>
            </el-dropdown-menu>
          </template>
        </el-dropdown>
      </template>
      <template v-else>
        <el-button type="primary" size="small" @click="$router.push('/login')">登录</el-button>
        <el-button size="small" @click="$router.push('/register')">注册</el-button>
      </template>
    </div>
  </header>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { useAuth } from '@/composables/useAuth'
import { DataAnalysis, User, Warning, Star, Clock, Setting, SwitchButton, Notebook, Trophy } from '@element-plus/icons-vue'

const route = useRoute()
const userStore = useUserStore()
const { handleLogout } = useAuth()

const activeMenu = computed(() => {
  // 匹配当前路由的菜单项
  const path = route.path
  if (path === '/') return '/'
  if (path.startsWith('/bank')) return '/bank'
  if (path.startsWith('/wrong')) return '/wrong'
  if (path.startsWith('/favorites')) return '/favorites'
  if (path.startsWith('/history')) return '/history'
  return path
})
</script>

<style scoped>
.app-header {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  height: var(--header-height);
  background: var(--color-bg-white);
  border-bottom: 1px solid var(--color-border-lighter);
  display: flex;
  align-items: center;
  padding: 0 var(--spacing-lg);
  z-index: 1000;
  box-shadow: var(--shadow-sm);
}

.header-left {
  flex-shrink: 0;
}

.logo {
  display: flex;
  align-items: center;
  gap: 8px;
  text-decoration: none;
  color: var(--color-text-primary);
}

.logo-text {
  font-size: var(--font-size-xl);
  font-weight: 700;
  color: var(--color-primary);
}

.header-center {
  flex: 1;
  display: flex;
  justify-content: center;
}

.header-center .el-menu {
  border-bottom: none;
  background: transparent;
}

.header-center .el-menu--horizontal > .el-menu-item {
  font-size: var(--font-size-md);
}

.header-right {
  flex-shrink: 0;
  display: flex;
  align-items: center;
  gap: var(--spacing-sm);
}

.user-avatar {
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
  padding: 4px 8px;
  border-radius: var(--radius-md);
  transition: background var(--transition-fast);
}

.user-avatar:hover {
  background: var(--color-bg);
}

.nickname {
  font-size: var(--font-size-md);
  color: var(--color-text-regular);
  max-width: 100px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.vip-btn {
  text-decoration: none;
}
</style>
