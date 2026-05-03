import { createRouter, createWebHistory, RouteRecordRaw } from 'vue-router'
import { useUserStore } from '../stores/userStore'

const routes: RouteRecordRaw[] = [
  {
    path: '/',
    redirect: '/lottery-list'
  },
  {
    path: '/login',
    name: 'Login',
    component: () => import('../views/Login.vue'),
    meta: { guestOnly: true }
  },
  {
    path: '/forgot-password',
    name: 'ForgotPassword',
    component: () => import('../views/ForgotPassword.vue'),
    meta: { guestOnly: true }
  },
  {
    path: '/register',
    name: 'Register',
    component: () => import('../views/Register.vue'),
    meta: { guestOnly: true }
  },
  {
    path: '/lottery',
    name: 'Lottery',
    component: () => import('../views/Lottery.vue'),
    meta: { requiresAuth: true }
  },
  {
    path: '/lottery-list',
    name: 'LotteryList',
    component: () => import('../views/LotteryList.vue'),
    meta: { requiresAuth: false }
  },
  {
    path: '/lottery/:id',
    name: 'LotteryDetail',
    component: () => import('../views/LotteryDetail.vue'),
    meta: { requiresAuth: false }
  },
  {
    path: '/admin',
    name: 'Admin',
    component: () => import('../views/Admin.vue'),
    meta: { requiresAuth: true, requiresAdmin: true }
  },
  {
    path: '/profile',
    name: 'Profile',
    component: () => import('../views/Profile.vue'),
    meta: { requiresAuth: true }
  },
  {
    path: '/lottery-history',
    name: 'LotteryHistory',
    component: () => import('../views/LotteryHistory.vue'),
    meta: { requiresAuth: true }
  },
  {
    path: '/prize-orders',
    name: 'PrizeOrders',
    component: () => import('../views/PrizeOrders.vue'),
    meta: { requiresAuth: true }
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach(async (to, _from, next) => {
  const userStore = useUserStore()
  
  if (!userStore.isLoggedIn && userStore.token) {
    userStore.loadStoredUser()
  }
  
  if (to.meta.requiresAuth && !userStore.isLoggedIn) {
    next({ name: 'Login', query: { redirect: to.fullPath } })
    return
  }
  
  if (to.meta.requiresAdmin && !userStore.isAdmin) {
    next({ name: 'LotteryList' })
    return
  }
  
  if (to.meta.guestOnly && userStore.isLoggedIn) {
    next({ name: 'LotteryList' })
    return
  }
  
  next()
})

export default router
