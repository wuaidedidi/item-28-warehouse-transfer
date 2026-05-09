import { defineStore } from 'pinia'
import { authApi } from '../api'

export const roleLabels = {
  admin: '系统管理员',
  warehouse: '仓库管理员',
  project: '项目负责人',
  recipient: '领用人员'
}

export const useAuthStore = defineStore('auth', {
  state: () => ({
    token: localStorage.getItem('warehouse_token') || '',
    user: null,
    loaded: false
  }),
  getters: {
    isLoggedIn: (state) => Boolean(state.token),
    roleLabel: (state) => roleLabels[state.user?.role] || '未登录'
  },
  actions: {
    async login(payload) {
      const data = await authApi.login(payload)
      this.token = data.accessToken
      this.user = data.user
      this.loaded = true
      localStorage.setItem('warehouse_token', data.accessToken)
    },
    async register(payload) {
      return authApi.register(payload)
    },
    async fetchMe() {
      if (!this.token) return null
      const user = await authApi.me()
      this.user = user
      this.loaded = true
      return user
    },
    async updateProfile(payload) {
      const user = await authApi.updateProfile(payload)
      this.user = user
      return user
    },
    logout() {
      this.token = ''
      this.user = null
      this.loaded = false
      localStorage.removeItem('warehouse_token')
    }
  }
})
