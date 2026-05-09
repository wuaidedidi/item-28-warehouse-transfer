import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '../stores/auth'

const routes = [
  { path: '/login', name: 'login', component: () => import('../views/LoginView.vue'), meta: { guest: true } },
  { path: '/', component: () => import('../layouts/AppLayout.vue'), meta: { requiresAuth: true }, children: [
    { path: '', redirect: '/dashboard' },
    { path: 'dashboard', name: 'dashboard', component: () => import('../views/DashboardView.vue') },
    { path: 'materials', name: 'materials', component: () => import('../views/MaterialsView.vue') },
    { path: 'inbounds', name: 'inbounds', component: () => import('../views/InboundView.vue'), meta: { roles: ['admin', 'warehouse'] } },
    { path: 'transfers', name: 'transfers', component: () => import('../views/TransfersView.vue') },
    { path: 'outbounds', name: 'outbounds', component: () => import('../views/OutboundView.vue') },
    { path: 'warnings', name: 'warnings', component: () => import('../views/WarningsView.vue'), meta: { roles: ['admin', 'warehouse'] } },
    { path: 'checks', name: 'checks', component: () => import('../views/ChecksView.vue'), meta: { roles: ['admin', 'warehouse'] } },
    { path: 'adjustments', name: 'adjustments', component: () => import('../views/AdjustmentsView.vue'), meta: { roles: ['admin', 'warehouse'] } },
    { path: 'suppliers', name: 'suppliers', component: () => import('../views/SuppliersView.vue'), meta: { roles: ['admin', 'warehouse'] } },
    { path: 'profile', name: 'profile', component: () => import('../views/ProfileView.vue') }
  ] },
  { path: '/:pathMatch(.*)*', redirect: '/dashboard' }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach(async (to) => {
  const auth = useAuthStore()
  if (to.meta.guest && auth.isLoggedIn) {
    return '/dashboard'
  }
  if (to.meta.requiresAuth || to.matched.some((item) => item.meta.requiresAuth)) {
    if (!auth.isLoggedIn) {
      return { path: '/login', query: { redirect: to.fullPath } }
    }
    if (!auth.user) {
      try {
        await auth.fetchMe()
      } catch (error) {
        auth.logout()
        return { path: '/login', query: { redirect: to.fullPath } }
      }
    }
    const roles = to.meta.roles || to.matched.find((item) => item.meta.roles)?.meta.roles
    if (roles && auth.user?.role !== 'admin' && !roles.includes(auth.user?.role)) {
      return '/dashboard'
    }
  }
  return true
})

export default router
