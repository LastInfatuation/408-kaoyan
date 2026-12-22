<template>
  <div class="vip-page">
    <div class="vip-hero">
      <h1>👑 VIP会员</h1>
      <p>解锁全部题库、高级学习统计</p>
    </div>

    <!-- 已是VIP -->
    <div v-if="userStore.isVip" class="vip-status card">
      <el-icon color="#d48806" :size="48"><GoldMedal /></el-icon>
      <h2>您已是VIP会员</h2>
      <p>VIP到期时间：{{ formatVipExpire(userStore.userInfo.vip_expire_at) }}</p>
    </div>

    <!-- 非VIP -->
    <div v-else>
      <div class="benefits-grid">
        <div class="benefit-card card">
          <el-icon color="#409eff" :size="32"><Unlock /></el-icon>
          <h4>解锁全部题目</h4>
          <p>畅做所有科目、所有年份的真题和模拟题</p>
        </div>
        <div class="benefit-card card">
          <el-icon color="#67c23a" :size="32"><TrendCharts /></el-icon>
          <h4>高级学习统计</h4>
          <p>可视化学习报告、薄弱点分析、个性化建议</p>
        </div>
        <div class="benefit-card card">
          <el-icon color="#f56c6c" :size="32"><Timer /></el-icon>
          <h4>新用户福利</h4>
          <p>注册即送 <strong>3个月VIP</strong></p>
        </div>
      </div>

      <div class="cta-section card">
        <p>支付功能即将上线，敬请期待</p>
        <el-button type="warning" size="large" disabled>即将开放</el-button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { useUserStore } from '@/stores/user'
import { formatVipExpire } from '@/utils/format'
import { GoldMedal, Unlock, TrendCharts, Timer } from '@element-plus/icons-vue'

const userStore = useUserStore()
</script>

<style scoped>
.vip-page {
  max-width: 800px;
  margin: 0 auto;
  display: flex;
  flex-direction: column;
  gap: var(--spacing-xl);
}

.vip-hero {
  text-align: center;
  padding: var(--spacing-xl) 0;
}

.vip-hero h1 {
  font-size: 32px;
  margin-bottom: var(--spacing-sm);
}

.vip-hero p {
  color: var(--color-text-secondary);
}

.vip-status {
  text-align: center;
  padding: var(--spacing-xl);
}

.vip-status h2 {
  margin: var(--spacing-md) 0 var(--spacing-sm);
}

.vip-stats {
  margin-top: var(--spacing-lg);
  display: flex;
  justify-content: center;
}

.vip-stats .stat-value {
  font-size: 28px;
  font-weight: 700;
  color: #d48806;
}

.vip-stats .stat-label {
  display: block;
  font-size: var(--font-size-sm);
  color: var(--color-text-secondary);
}

.benefits-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: var(--spacing-md);
}

.benefit-card {
  text-align: center;
  padding: var(--spacing-lg);
}

.benefit-card h4 {
  margin: var(--spacing-sm) 0;
  font-size: var(--font-size-lg);
}

.benefit-card p {
  font-size: var(--font-size-sm);
  color: var(--color-text-secondary);
}

.cta-section {
  text-align: center;
  padding: var(--spacing-xl);
}

.cta-section p {
  margin-bottom: var(--spacing-md);
  color: var(--color-text-secondary);
}

@media (max-width: 768px) {
  .benefits-grid {
    grid-template-columns: 1fr;
  }
}

</style>
