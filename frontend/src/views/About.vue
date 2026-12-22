<template>
  <div class="about-page">
    <!-- 顶部导航 -->
    <div class="about-nav">
      <el-button text @click="$router.back()">
        <el-icon><ArrowLeft /></el-icon>
        返回
      </el-button>
    </div>

    <!-- Logo区域 -->
    <div class="about-header">
      <div class="app-logo">📖</div>
      <h1>408考研刷题</h1>
      <p class="version">Version 1.0.0</p>
    </div>

    <!-- 简介卡片 -->
    <div class="about-intro card">
      <h3>关于我们</h3>
      <p>408考研刷题是一款专注于计算机考研408统考的智能刷题工具。</p>
      <p>收录数据结构、计算机组成原理、操作系统、计算机网络四门核心科目，配合AI智能解析，帮助考生高效备考。</p>
    </div>

    <!-- 功能特点 -->
    <div class="features-card card">
      <h3>核心功能</h3>
      <div class="feature-list">
        <div class="feature-item">
          <span class="feature-icon">📚</span>
          <div>
            <strong>全面题库</strong>
            <p>覆盖408统考全部知识点，涵盖真题与模拟题</p>
          </div>
        </div>
        <div class="feature-item">
          <span class="feature-icon">🤖</span>
          <div>
            <strong>AI智能解析</strong>
            <p>每道题配备AI深度讲解，举一反三</p>
          </div>
        </div>
        <div class="feature-item">
          <span class="feature-icon">📊</span>
          <div>
            <strong>学习统计</strong>
            <p>实时追踪正确率、题量、时长，量化学习进度</p>
          </div>
        </div>
        <div class="feature-item">
          <span class="feature-icon">🏆</span>
          <div>
            <strong>刷题排行榜</strong>
            <p>与全国考生同台竞技，互相激励</p>
          </div>
        </div>
      </div>
    </div>

    <!-- 联系与反馈 -->
    <div class="contact-card card">
      <h3>联系与反馈</h3>
      <div class="contact-list">
        <div class="contact-item">
          <span class="contact-icon">💬</span>
          <div>
            <strong>意见反馈</strong>
            <p>遇到问题或有好建议？欢迎联系我们</p>
            <a class="contact-link" @click="showFeedbackDialog = true">立即反馈 →</a>
          </div>
        </div>
        <div class="contact-item">
          <span class="contact-icon">📧</span>
          <div>
            <strong>商务合作</strong>
            <p>如需合作洽谈，欢迎邮件联系</p>
            <a class="contact-link" href="mailto:contact@example.com">contact@example.com</a>
          </div>
        </div>
      </div>
    </div>

    <!-- 底部信息 -->
    <div class="about-footer">
      <p>© 2026 408考研刷题 · 助力上岸</p>
      <p class="footer-note">坚持就是胜利，考研人加油 💪</p>
    </div>

    <!-- 意见反馈对话框 -->
    <FeedbackDialog v-model="showFeedbackDialog" />
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { ArrowLeft } from '@element-plus/icons-vue'
import FeedbackDialog from '@/components/feedback/FeedbackDialog.vue'

const showFeedbackDialog = ref(false)
</script>

<style scoped>
.about-page {
  max-width: 600px;
  margin: 0 auto;
  padding: var(--spacing-md);
}

.about-nav {
  display: flex;
  align-items: center;
  margin-bottom: var(--spacing-lg);
}

.about-header {
  text-align: center;
  padding: var(--spacing-xl) 0;
}

.app-logo {
  font-size: 72px;
  line-height: 1;
  margin-bottom: var(--spacing-md);
}

.about-header h1 {
  font-size: var(--font-size-xxl);
  margin-bottom: var(--spacing-xs);
}

.version {
  font-size: var(--font-size-sm);
  color: var(--color-text-secondary);
}

.about-intro,
.features-card,
.contact-card {
  margin-bottom: var(--spacing-md);
}

.about-intro h3,
.features-card h3,
.contact-card h3 {
  font-size: var(--font-size-lg);
  margin-bottom: var(--spacing-md);
  padding-bottom: var(--spacing-sm);
  border-bottom: 1px solid var(--color-border);
}

.about-intro p {
  font-size: var(--font-size-sm);
  color: var(--color-text-secondary);
  line-height: 1.8;
  margin-bottom: var(--spacing-sm);
}

.feature-list {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-md);
}

.feature-item {
  display: flex;
  gap: var(--spacing-md);
  align-items: flex-start;
}

.feature-icon {
  font-size: 28px;
  flex-shrink: 0;
  margin-top: 2px;
}

.feature-item strong {
  font-size: var(--font-size-md);
  font-weight: 600;
  display: block;
  margin-bottom: 2px;
}

.feature-item p {
  font-size: var(--font-size-xs);
  color: var(--color-text-secondary);
  margin: 0;
}

.contact-list {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-lg);
}

.contact-item {
  display: flex;
  gap: var(--spacing-md);
  align-items: flex-start;
}

.contact-icon {
  font-size: 28px;
  flex-shrink: 0;
  margin-top: 2px;
}

.contact-item strong {
  font-size: var(--font-size-md);
  font-weight: 600;
  display: block;
  margin-bottom: 2px;
}

.contact-item p {
  font-size: var(--font-size-xs);
  color: var(--color-text-secondary);
  margin: 0 0 var(--spacing-xs) 0;
}

.contact-link {
  font-size: var(--font-size-sm);
  color: var(--color-primary);
  cursor: pointer;
  text-decoration: none;
}

.contact-link:hover {
  text-decoration: underline;
}

.about-footer {
  text-align: center;
  padding: var(--spacing-xl) 0;
  color: var(--color-text-placeholder);
  font-size: var(--font-size-xs);
}

.footer-note {
  margin-top: var(--spacing-xs);
  color: var(--color-text-secondary);
}
</style>
