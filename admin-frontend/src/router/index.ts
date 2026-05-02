import { createRouter, createWebHistory } from 'vue-router'
import { useUserStore } from '../stores/userStore'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('../views/Login.vue'),
    meta: { title: '登录' }
  },
  {
    path: '/forgot-password',
    name: 'ForgotPassword',
    component: () => import('../views/ForgotPassword.vue'),
    meta: { title: '重置密码' }
  },
  {
    path: '/',
    name: 'Admin',
    component: () => import('../views/Admin.vue'),
    meta: { title: '后台管理', requiresAuth: true, requiresAdmin: true }
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach((to, _from, next) => {
  const userStore = useUserStore()
  
  document.title = to.meta.title ? `${to.meta.title} - 抽奖系统` : '抽奖系统'
  
  if (!userStore.isLoggedIn && userStore.token) {
    userStore.loadStoredUser()
  }
  
  if (to.meta.requiresAuth && !userStore.isLoggedIn) {
    next({
      path: '/login',
      query: { redirect: to.fullPath }
    })
    return
  }
  
  if (to.meta.requiresAdmin && !userStore.isAdmin) {
    next('/login')
    return
  }
  
  if (to.path === '/login' && userStore.isLoggedIn && userStore.isAdmin) {
    next('/')
    return
  }
  
  next()
})

export default router
