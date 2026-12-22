<template>
  <router-view />
</template>

<script setup>
import { onMounted } from 'vue'
import { useUserStore } from '@/stores/user'

const userStore = useUserStore()

onMounted(() => {
  // 尝试恢复登录态
  if (userStore.token) {
    userStore.checkAuth()
  }
})
</script>
