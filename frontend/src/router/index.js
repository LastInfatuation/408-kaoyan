/**
 * Vue Router 路由配置
 */
import { createRouter, createWebHistory } from 'vue-router'
import { storage } from '@/utils/storage'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/Login.vue'),
    meta: { title: '登录', guest: true },
  },
  {
    path: '/register',
    name: 'Register',
    component: () => import('@/views/Register.vue'),
    meta: { title: '注册', guest: true },
  },
  {
    path: '/reset-password',
    name: 'ResetPassword',
    component: () => import('@/views/ResetPassword.vue'),
    meta: { title: '找回密码', guest: true },
  },
  {
    path: '/',
    component: () => import('@/components/layout/AppLayout.vue'),
    children: [
      {
        path: '',
        name: 'Home',
        component: () => import('@/views/Home.vue'),
        meta: { title: '首页' },
      },
      {
        path: 'bank',
        name: 'QuestionBank',
        component: () => import('@/views/QuestionBank.vue'),
        meta: { title: '题库' },
      },
      {
        path: 'bank/:subject',
        name: 'SubjectBank',
        component: () => import('@/views/QuestionBank.vue'),
        meta: { title: '科目题库' },
      },
      {
        path: 'practice/:id',
        name: 'Practice',
        component: () => import('@/views/Practice.vue'),
        meta: { title: '答题', requiresAuth: true },
      },
      {
        path: 'wrong',
        name: 'WrongBook',
        component: () => import('@/views/WrongBook.vue'),
        meta: { title: '错题本', requiresAuth: true },
      },
      {
        path: 'favorites',
        name: 'Favorites',
        component: () => import('@/views/Favorites.vue'),
        meta: { title: '收藏夹', requiresAuth: true },
      },
      {
        path: 'history',
        name: 'History',
        component: () => import('@/views/History.vue'),
        meta: { title: '刷题记录', requiresAuth: true },
      },
      {
        path: 'profile',
        name: 'Profile',
        component: () => import('@/views/Profile.vue'),
        meta: { title: '个人中心', requiresAuth: true },
      },
      {
        path: 'settings',
        name: 'Settings',
        component: () => import('@/views/Settings.vue'),
        meta: { title: '设置', requiresAuth: true },
      },
      {
        path: 'settings/edit',
        name: 'EditProfile',
        component: () => import('@/views/EditProfile.vue'),
        meta: { title: '编辑资料', requiresAuth: true },
      },
      {
        path: 'vip',
        name: 'Vip',
        component: () => import('@/views/VipPage.vue'),
        meta: { title: 'VIP' },
      },
      {
        path: 'notebook',
        name: 'Notebook',
        component: () => import('@/views/Notebook.vue'),
        meta: { title: '笔记本', requiresAuth: true },
      },
      {
        path: 'leaderboard',
        name: 'Leaderboard',
        component: () => import('@/views/Leaderboard.vue'),
        meta: { title: '刷题榜' },
      },
        {
        path: 'about',
        name: 'About',
        component: () => import('@/views/About.vue'),
        meta: { title: '关于我们' },
      },
    ],
  },
  {
    path: '/:pathMatch(.*)*',
    name: 'NotFound',
    component: () => import('@/views/NotFound.vue'),
    meta: { title: '页面不存在' },
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
  scrollBehavior() {
    return { top: 0 }
  },
})

// 路由守卫
router.beforeEach((to, from, next) => {
  // 设置页面标题
  document.title = to.meta.title
    ? `${to.meta.title} - 408考研刷题`
    : '408考研刷题'

  const token = storage.getToken()

  // 需要登录的页面
  if (to.meta.requiresAuth && !token) {
    next({ name: 'Login', query: { redirect: to.fullPath } })
    return
  }

  // 已登录用户访问登录/注册页，跳转首页
  if (to.meta.guest && token) {
    next({ name: 'Home' })
    return
  }

  next()
})

export default router
