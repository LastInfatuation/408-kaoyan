<template>
  <div class="app-layout">
    <AppHeader />
    <AppSidebar class="hide-on-mobile" />
    <main class="app-main">
      <div class="main-content">
        <router-view v-slot="{ Component }">
          <transition name="fade" mode="out-in">
            <component :is="Component" />
          </transition>
        </router-view>
      </div>
    </main>
    <AppTabBar class="hide-on-desktop" />
  </div>
</template>

<script setup>
import AppHeader from './AppHeader.vue'
import AppSidebar from './AppSidebar.vue'
import AppTabBar from './AppTabBar.vue'
</script>

<style scoped>
.app-layout {
  min-height: 100vh;
}

.app-main {
  margin-top: var(--header-height);
  margin-left: var(--sidebar-width);
  min-height: calc(100vh - var(--header-height));
  background: var(--color-bg-page);
  transition: margin-left var(--transition-normal);
}

.main-content {
  padding: var(--spacing-lg);
  max-width: 1200px;
  margin: 0 auto;
}

/* 移动端 */
@media (max-width: 768px) {
  .app-main {
    margin-left: 0;
    margin-bottom: var(--tabbar-height);
  }

  .main-content {
    padding: var(--spacing-md);
  }
}
</style>
