import request from '@/config/axios'

export type StallStatus = 'active' | 'inactive'
export type FeedbackType = 'hygiene' | 'noise' | 'road' | 'food_safety' | 'other'
export type FeedbackStatus = 'pending' | 'handled' | 'rejected'
export type FeedbackHandleStatus = 'handled' | 'rejected'

export interface VendorStall {
  id: number
  name: string
  owner_name: string
  phone: string | null
  address: string
  category: string
  status: StallStatus
  create_datetime: string
  update_datetime: string
}

export interface VendorFeedback {
  id: number
  user_id: number
  stall_id: number
  type: FeedbackType
  description: string
  images: string[] | string | null
  status: FeedbackStatus
  result: string | null
  handler_id: number | null
  handled_at: string | null
  create_datetime: string
  update_datetime: string
  stall?: VendorStall
  user?: {
    id: number
    name?: string
    nickname?: string
    telephone?: string
  }
  handler?: {
    id: number
    name?: string
    nickname?: string
    telephone?: string
  } | null
}

export interface VendorStatistics {
  total: number
  stall_total: number
  active_stall_total: number
  pending_count: number
  handled_count: number
  rejected_count: number
  completion_rate: number
  inspection_total: number
  by_status: Array<{ status: FeedbackStatus; count: number }>
  by_type: Array<{ type: FeedbackType; count: number }>
  top_stalls: Array<{
    stall_name: string
    category?: string
    count: number
    pending_count: number
    handled_count: number
    inspection_count: number
    completion_rate: number
  }>
  trend: Array<{
    date: string
    feedback_count: number
    pending_count: number
    handled_count: number
    rejected_count: number
  }>
  warning_tickets: Array<{
    id: number
    type: FeedbackType
    description: string
    stall_name: string
    address: string
    create_datetime: string
  }>
}

export interface VendorStallListParams {
  page?: number
  limit?: number
  name?: string
  owner_name?: string
  category?: string
  status?: StallStatus
}

export interface VendorFeedbackListParams {
  page?: number
  limit?: number
  stall_id?: number
  user_id?: number
  type?: FeedbackType
  status?: FeedbackStatus
  keyword?: string
}

export interface VendorStallPayload {
  id?: number
  name: string
  owner_name: string
  phone?: string | null
  address: string
  category: string
  status?: StallStatus
}

export interface VendorFeedbackPayload {
  stall_id: number
  type: FeedbackType
  description: string
  images?: string[]
}

export interface VendorFeedbackHandlePayload {
  status: FeedbackHandleStatus
  result?: string | null
}

export interface VendorFeedbackImage {
  image_url: string
}

export interface VendorSeedResult {
  created_stalls: number
  created_users: number
  created_feedbacks: number
  total_seed_stalls: number
  total_seed_users: number
  target_feedbacks: number
}

export const getVendorStallsApi = (
  params: VendorStallListParams
): Promise<IResponse<VendorStall[]>> => {
  return request.get<Promise<IResponse<VendorStall[]>>>({ url: '/vadmin/vendor/stalls', params })
}

export const addVendorStallApi = (data: VendorStallPayload): Promise<IResponse<VendorStall>> => {
  return request.post<Promise<IResponse<VendorStall>>>({ url: '/vadmin/vendor/stalls', data })
}

export const putVendorStallApi = (
  data: VendorStallPayload & { id: number }
): Promise<IResponse<VendorStall>> => {
  return request.put<Promise<IResponse<VendorStall>>>({
    url: `/vadmin/vendor/stalls/${data.id}`,
    data
  })
}

export const delVendorStallsApi = (data: number[]): Promise<IResponse> => {
  return request.delete<Promise<IResponse>>({ url: '/vadmin/vendor/stalls', data })
}

export const seedVendorDemoDataApi = (): Promise<IResponse<VendorSeedResult>> => {
  return request.post<Promise<IResponse<VendorSeedResult>>>({ url: '/vadmin/vendor/seed' })
}

export const createVendorFeedbackApi = (
  data: VendorFeedbackPayload
): Promise<IResponse<VendorFeedback>> => {
  return request.post<Promise<IResponse<VendorFeedback>>>({
    url: '/vadmin/vendor/feedbacks',
    data
  })
}

export const uploadVendorFeedbackImageApi = (
  data: FormData
): Promise<IResponse<VendorFeedbackImage>> => {
  return request.post<Promise<IResponse<VendorFeedbackImage>>>({
    url: '/vadmin/vendor/feedbacks/images',
    headersType: 'multipart/form-data',
    data
  })
}

export const getMyVendorFeedbacksApi = (
  params: Omit<VendorFeedbackListParams, 'user_id'>
): Promise<IResponse<VendorFeedback[]>> => {
  return request.get<Promise<IResponse<VendorFeedback[]>>>({
    url: '/vadmin/vendor/feedbacks/mine',
    params
  })
}

export const getVendorFeedbacksApi = (
  params: VendorFeedbackListParams
): Promise<IResponse<VendorFeedback[]>> => {
  return request.get<Promise<IResponse<VendorFeedback[]>>>({
    url: '/vadmin/vendor/feedbacks',
    params
  })
}

export const handleVendorFeedbackApi = (
  dataId: number,
  data: VendorFeedbackHandlePayload
): Promise<IResponse<VendorFeedback>> => {
  return request.put<Promise<IResponse<VendorFeedback>>>({
    url: `/vadmin/vendor/feedbacks/${dataId}/handle`,
    data
  })
}

export const delVendorFeedbacksApi = (data: number[]): Promise<IResponse> => {
  return request.delete<Promise<IResponse>>({ url: '/vadmin/vendor/feedbacks', data })
}

export const getVendorStatisticsApi = (): Promise<IResponse<VendorStatistics>> => {
  return request.get<Promise<IResponse<VendorStatistics>>>({
    url: '/vadmin/vendor/statistics'
  })
}
