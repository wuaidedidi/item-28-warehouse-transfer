import request from '../utils/request'

export const authApi = {
  login: (data) => request.post('/auth/login', data),
  register: (data) => request.post('/auth/register', data),
  me: () => request.get('/auth/me'),
  updateProfile: (data) => request.put('/auth/profile', data),
  changePassword: (data) => request.put('/auth/password', data)
}

export const dashboardApi = {
  stats: () => request.get('/dashboard/stats')
}

export const materialApi = {
  list: (params) => request.get('/materials', { params }),
  create: (data) => request.post('/materials', data),
  update: (id, data) => request.put(`/materials/${id}`, data),
  remove: (id) => request.delete(`/materials/${id}`)
}

export const supplierApi = {
  list: (params) => request.get('/suppliers', { params }),
  create: (data) => request.post('/suppliers', data),
  update: (id, data) => request.put(`/suppliers/${id}`, data),
  remove: (id) => request.delete(`/suppliers/${id}`)
}

export const inboundApi = {
  list: (params) => request.get('/inbounds', { params }),
  create: (data) => request.post('/inbounds', data)
}

export const transferApi = {
  list: (params) => request.get('/transfers', { params }),
  create: (data) => request.post('/transfers', data),
  review: (id, data) => request.put(`/transfers/${id}/review`, data)
}

export const outboundApi = {
  list: (params) => request.get('/outbounds', { params }),
  confirm: (id, data) => request.put(`/outbounds/${id}/confirm`, data)
}

export const warningApi = {
  list: (params) => request.get('/warnings', { params })
}

export const checkApi = {
  list: (params) => request.get('/checks', { params }),
  create: (data) => request.post('/checks', data)
}

export const adjustmentApi = {
  list: (params) => request.get('/adjustments', { params }),
  review: (id, data) => request.put(`/adjustments/${id}/review`, data)
}
