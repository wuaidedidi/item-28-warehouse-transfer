import axios from 'axios'
import { ElMessage } from 'element-plus'

const recentMessages = new Set()

export const showError = (message) => {
  if (!message || recentMessages.has(message)) return
  recentMessages.add(message)
  window.setTimeout(() => recentMessages.delete(message), 2000)
  ElMessage.error({ message, grouping: true })
}

export const showSuccess = (message) => {
  if (!message) return
  ElMessage.success({ message, grouping: true })
}

const request = axios.create({
  baseURL: '/api',
  timeout: 12000
})

request.interceptors.request.use((config) => {
  const token = localStorage.getItem('warehouse_token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

request.interceptors.response.use(
  (response) => {
    const res = response.data
    if (res && typeof res.code !== 'undefined') {
      if (res.code !== 200) {
        const message = res.message || '操作失败，请稍后重试'
        showError(message)
        const error = new Error(message)
        error._isBusinessError = true
        error.code = res.code
        if (res.code === 401) {
          localStorage.removeItem('warehouse_token')
        }
        return Promise.reject(error)
      }
      return res.data
    }
    return res
  },
  (error) => {
    if (error._isBusinessError) {
      return Promise.reject(error)
    }
    let message = '服务器错误，请稍后重试'
    if (!error.response) {
      message = '网络错误，请检查网络连接'
    } else if (error.response?.data?.message) {
      message = error.response.data.message
    } else if (error.response?.status === 401) {
      message = '登录已过期，请重新登录'
    } else if (error.response?.status === 403) {
      message = '您没有权限访问该功能'
    }
    showError(message)
    return Promise.reject(error)
  }
)

export default request
