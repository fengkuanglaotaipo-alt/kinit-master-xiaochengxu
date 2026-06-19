import request from '@/common/request/request.js'
import config from '@/config.js'
import { getToken } from '@/common/utils/auth'

export const feedbackTypes = [
  { label: '卫生问题', value: 'hygiene' },
  { label: '噪音扰民', value: 'noise' },
  { label: '占道经营', value: 'road' },
  { label: '食品安全', value: 'food_safety' },
  { label: '其他问题', value: 'other' }
]

export const feedbackStatuses = [
  { label: '待处理', value: 'pending' },
  { label: '已处理', value: 'handled' },
  { label: '已驳回', value: 'rejected' }
]

export function getTypeLabel(value) {
  const item = feedbackTypes.find((type) => type.value === value)
  return item ? item.label : value || '-'
}

export function getStatusLabel(value) {
  const item = feedbackStatuses.find((status) => status.value === value)
  return item ? item.label : value || '-'
}

export function normalizeImageUrl(url) {
  if (!url) return ''
  if (/^(https?:|wxfile:|blob:)/.test(url)) return url
  if (url.indexOf('/') === 0) return `${config.baseUrl}${url}`
  return `${config.baseUrl}/${url}`
}

export function getVendorStalls(params) {
  return request.get('/vadmin/vendor/stalls', { params })
}

export function createVendorStall(data) {
  return request.post('/vadmin/vendor/stalls', data)
}

export function updateVendorStall(id, data) {
  return request.put(`/vadmin/vendor/stalls/${id}`, data)
}

export function getMyVendorFeedbacks(params) {
  return request.get('/vadmin/vendor/feedbacks/mine', { params })
}

export function getVendorFeedbacks(params) {
  return request.get('/vadmin/vendor/feedbacks', { params })
}

export function createVendorFeedback(data) {
  return request.post('/vadmin/vendor/feedbacks', data)
}

export function handleVendorFeedback(id, data) {
  return request.put(`/vadmin/vendor/feedbacks/${id}/handle`, data)
}

export function getVendorStatistics() {
  return request.get('/vadmin/vendor/statistics')
}

export function uploadVendorFeedbackImage(filePath) {
  return new Promise((resolve, reject) => {
    uni.uploadFile({
      url: `${config.baseUrl}/vadmin/vendor/feedbacks/images`,
      filePath,
      name: 'file',
      header: {
        Authorization: getToken()
      },
      success: (res) => {
        let payload = res.data
        if (typeof payload === 'string') {
          try {
            payload = JSON.parse(payload)
          } catch (error) {
            reject(error)
            return
          }
        }
        if (payload.code && payload.code !== 200) {
          reject(payload)
          return
        }
        resolve(payload)
      },
      fail: reject
    })
  })
}
