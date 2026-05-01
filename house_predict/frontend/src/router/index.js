import { createRouter, createWebHistory } from 'vue-router'
import { userStore } from '@/stores/user'

const routes = [
  { path: '/', redirect: '/overview' },
  {
    path: '/login',
    name: 'Login',
    component: () => import('../views/Login.vue'),
    meta: { title: '登录', guest: true }
  },
  {
    path: '/register',
    name: 'Register',
    component: () => import('../views/Register.vue'),
    meta: { title: '注册', guest: true }
  },
  {
    path: '/overview',
    name: 'Overview',
    component: () => import('../views/Overview.vue'),
    meta: { title: '数据概览', requiresAuth: true }
  },
  {
    path: '/charts',
    name: 'Charts',
    component: () => import('../views/Charts.vue'),
    meta: { title: '可视化图表', requiresAuth: true }
  },
  {
    path: '/predict',
    name: 'Predict',
    component: () => import('../views/Predict.vue'),
    meta: { title: '房价预测', requiresAuth: true }
  },
  {
    path: '/stats',
    name: 'Stats',
    component: () => import('../views/Stats.vue'),
    meta: { title: '统计分析', requiresAuth: true }
  },
  {
    path: '/valuation',
    name: 'Valuation',
    component: () => import('../views/Valuation.vue'),
    meta: { title: '估值分析', requiresAuth: true }
  },
  {
    path: '/profile',
    name: 'Profile',
    component: () => import('../views/Profile.vue'),
    meta: { title: '个人中心', requiresAuth: true }
  },
  {
    path: '/admin/users',
    name: 'UserManage',
    component: () => import('../views/admin/UserManage.vue'),
    meta: { title: '用户管理', requiresAuth: true, requiresAdmin: true }
  },
  {
    path: '/admin/predictions',
    name: 'PredManage',
    component: () => import('../views/admin/PredManage.vue'),
    meta: { title: '预测记录管理', requiresAuth: true, requiresAdmin: true }
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach((to, from, next) => {
  document.title = to.meta.title ? `${to.meta.title} - 北京链家房价分析系统` : '北京链家房价分析系统'

  // 已登录用户不能访问登录/注册页
  if (to.meta.guest && userStore.isLoggedIn) {
    return next('/overview')
  }
  // 未登录用户必须先登录
  if (to.meta.requiresAuth && !userStore.isLoggedIn) {
    return next('/login')
  }
  // 非管理员不能访问管理页面
  if (to.meta.requiresAdmin && !userStore.isAdmin) {
    return next('/overview')
  }
  next()
})

export default router
