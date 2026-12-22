<template>
  <nav class="app-tabbar">
    <router-link
      v-for="item in tabs"
      :key="item.path"
      :to="item.path"
      class="tabbar-item"
      :class="{ active: isActive(item.path) }"
    >
      <el-icon :size="22">
        <component :is="item.icon" />
      </el-icon>
      <span class="tabbar-label">{{ item.label }}</span>
    </router-link>
  </nav>
</template>

<script setup>
import { useRoute } from 'vue-router'
import { HomeFilled, Document, User } from '@element-plus/icons-vue'

const route = useRoute()

const tabs = [
  { path: '/', label: '首页', icon: HomeFilled },
  { path: '/bank', label: '题库', icon: Document },
  { path: '/profile', label: '我的', icon: User },
]

function isActive(path) {
  if (path === '/') return route.path === '/'
  return route.path.startsWith(path)
}
</script>

<style scoped>
.app-tabbar {
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  height: var(--tabbar-height);
  background: var(--color-bg-white);
  border-top: 1px solid var(--color-border-lighter);
  display: flex;
  align-items: center;
  justify-content: space-around;
  z-index: 1000;
  padding-bottom: env(safe-area-inset-bottom);
}

.tabbar-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 2px;
  text-decoration: none;
  color: var(--color-text-secondary);
  padding: 4px 12px;
  transition: color var(--transition-fast);
}

.tabbar-item.active {
  color: var(--color-primary);
}

.tabbar-label {
  font-size: 10px;
}
</style>
