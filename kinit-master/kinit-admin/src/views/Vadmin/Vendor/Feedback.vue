<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { ContentWrap } from '@/components/ContentWrap'
import {
  ElButton,
  ElForm,
  ElFormItem,
  ElImage,
  ElInput,
  ElMessage,
  ElOption,
  ElPagination,
  ElSelect,
  ElSpace,
  ElTable,
  ElTableColumn,
  ElTag,
  ElUpload
} from 'element-plus'
import type {
  FormInstance,
  FormRules,
  UploadFile,
  UploadRequestOptions,
  UploadUserFile
} from 'element-plus'
import {
  createVendorFeedbackApi,
  getMyVendorFeedbacksApi,
  getVendorStallsApi,
  uploadVendorFeedbackImageApi,
  type FeedbackStatus,
  type FeedbackType,
  type VendorFeedback,
  type VendorFeedbackImage,
  type VendorFeedbackPayload,
  type VendorStall
} from '@/api/vadmin/vendor'

defineOptions({
  name: 'VendorFeedback'
})

type TagType = 'success' | 'info' | 'warning' | 'danger'

const defaultType: FeedbackType = 'hygiene'

const formRef = ref<FormInstance>()
const stallOptions = ref<VendorStall[]>([])
const feedbackList = ref<VendorFeedback[]>([])
const uploadedImages = ref<string[]>([])
const uploadFiles = ref<UploadUserFile[]>([])
const stallLoading = ref(false)
const feedbackLoading = ref(false)
const submitLoading = ref(false)
const feedbackTotal = ref(0)

const form = reactive<{
  stall_id: number | undefined
  type: FeedbackType
  description: string
}>({
  stall_id: undefined,
  type: defaultType,
  description: ''
})

const feedbackQuery = reactive<{
  page: number
  limit: number
  status: '' | FeedbackStatus
}>({
  page: 1,
  limit: 10,
  status: ''
})

const rules = reactive<FormRules>({
  stall_id: [{ required: true, message: '请选择摊贩', trigger: 'change' }],
  type: [{ required: true, message: '请选择问题类型', trigger: 'change' }],
  description: [{ required: true, message: '请填写问题描述', trigger: 'blur' }]
})

const typeOptions: Array<{ label: string; value: FeedbackType }> = [
  { label: '卫生问题', value: 'hygiene' },
  { label: '噪音扰民', value: 'noise' },
  { label: '占道经营', value: 'road' },
  { label: '食品安全', value: 'food_safety' },
  { label: '其他问题', value: 'other' }
]

const statusOptions: Array<{ label: string; value: '' | FeedbackStatus }> = [
  { label: '全部状态', value: '' },
  { label: '待处理', value: 'pending' },
  { label: '已处理', value: 'handled' },
  { label: '已驳回', value: 'rejected' }
]

const statusMap: Record<FeedbackStatus, { label: string; type: TagType }> = {
  pending: { label: '待处理', type: 'warning' },
  handled: { label: '已处理', type: 'success' },
  rejected: { label: '已驳回', type: 'danger' }
}

const selectedStall = computed(() => {
  return stallOptions.value.find((item) => item.id === form.stall_id)
})

const normalizeImages = (value: VendorFeedback['images']): string[] => {
  if (Array.isArray(value)) {
    return value.filter(Boolean)
  }
  if (typeof value === 'string') {
    try {
      const data = JSON.parse(value)
      return Array.isArray(data) ? data.filter(Boolean) : []
    } catch {
      return value ? [value] : []
    }
  }
  return []
}

const getTypeLabel = (value: FeedbackType) => {
  return typeOptions.find((item) => item.value === value)?.label || value
}

const getStatusMeta = (value?: FeedbackStatus | string | null) => {
  return (
    statusMap[value as FeedbackStatus] || {
      label: value || '未知',
      type: 'info' as TagType
    }
  )
}

const loadStalls = async () => {
  stallLoading.value = true
  try {
    const res = await getVendorStallsApi({
      page: 1,
      limit: 200,
      status: 'active'
    })
    stallOptions.value = res.data || []
    if (!form.stall_id && stallOptions.value.length) {
      form.stall_id = stallOptions.value[0].id
    }
  } catch {
    ElMessage.error('摊贩列表加载失败')
  } finally {
    stallLoading.value = false
  }
}

const loadFeedbacks = async () => {
  feedbackLoading.value = true
  try {
    const res = await getMyVendorFeedbacksApi({
      page: feedbackQuery.page,
      limit: feedbackQuery.limit,
      status: feedbackQuery.status || undefined
    })
    feedbackList.value = res.data || []
    feedbackTotal.value = res.count || 0
  } catch {
    ElMessage.error('反馈记录加载失败')
  } finally {
    feedbackLoading.value = false
  }
}

const uploadFeedbackImage = async (options: UploadRequestOptions) => {
  const data = new FormData()
  data.append('file', options.file)
  try {
    const res = await uploadVendorFeedbackImageApi(data)
    const imageUrl = res.data?.image_url
    if (imageUrl) {
      uploadedImages.value.push(imageUrl)
      options.onSuccess?.(res)
    } else {
      throw new Error('empty image url')
    }
  } catch (error) {
    options.onError?.(error as any)
    ElMessage.error('图片上传失败')
  }
}

const beforeImageUpload = (rawFile: File) => {
  const isImage = ['image/jpeg', 'image/png', 'image/gif'].includes(rawFile.type)
  const isLt5M = rawFile.size / 1024 / 1024 < 5
  if (!isImage) {
    ElMessage.error('只能上传 JPG、PNG、GIF 图片')
  }
  if (!isLt5M) {
    ElMessage.error('图片大小不能超过 5MB')
  }
  return isImage && isLt5M
}

const handleImageRemove = (file: UploadFile) => {
  const response = file.response as IResponse<VendorFeedbackImage> | undefined
  const imageUrl = response?.data?.image_url
  if (!imageUrl) return
  uploadedImages.value = uploadedImages.value.filter((item) => item !== imageUrl)
}

const submitFeedback = async () => {
  const valid = await formRef.value?.validate().catch(() => false)
  if (!valid || form.stall_id === undefined) return

  const payload: VendorFeedbackPayload = {
    stall_id: form.stall_id,
    type: form.type,
    description: form.description.trim()
  }
  const images = uploadedImages.value
  if (images.length) {
    payload.images = images
  }

  submitLoading.value = true
  try {
    await createVendorFeedbackApi(payload)
    ElMessage.success('反馈提交成功')
    resetForm()
    feedbackQuery.page = 1
    await loadFeedbacks()
  } catch {
    ElMessage.error('反馈提交失败')
  } finally {
    submitLoading.value = false
  }
}

const resetForm = () => {
  formRef.value?.resetFields()
  form.stall_id = stallOptions.value[0]?.id
  form.type = defaultType
  form.description = ''
  uploadedImages.value = []
  uploadFiles.value = []
}

const handleStatusChange = () => {
  feedbackQuery.page = 1
  loadFeedbacks()
}

const handlePageChange = (page: number) => {
  feedbackQuery.page = page
  loadFeedbacks()
}

onMounted(() => {
  loadStalls()
  loadFeedbacks()
})
</script>

<template>
  <div class="vendor-feedback-page">
    <ContentWrap title="摊贩问题反馈">
      <ElForm
        ref="formRef"
        class="vendor-feedback-form"
        label-position="top"
        :model="form"
        :rules="rules"
      >
        <ElFormItem label="摊贩" prop="stall_id">
          <ElSelect
            v-model="form.stall_id"
            class="form-control"
            filterable
            :loading="stallLoading"
            placeholder="请选择摊贩"
          >
            <ElOption
              v-for="item in stallOptions"
              :key="item.id"
              :label="`${item.name} / ${item.address}`"
              :value="item.id"
            />
          </ElSelect>
        </ElFormItem>

        <div v-if="selectedStall" class="stall-summary">
          <div>
            <span class="summary-label">摊主</span>
            <span>{{ selectedStall.owner_name }}</span>
          </div>
          <div>
            <span class="summary-label">电话</span>
            <span>{{ selectedStall.phone || '-' }}</span>
          </div>
          <div>
            <span class="summary-label">类型</span>
            <span>{{ selectedStall.category }}</span>
          </div>
          <div>
            <span class="summary-label">地址</span>
            <span>{{ selectedStall.address }}</span>
          </div>
        </div>

        <ElFormItem label="问题类型" prop="type">
          <ElSelect v-model="form.type" class="form-control" placeholder="请选择问题类型">
            <ElOption
              v-for="item in typeOptions"
              :key="item.value"
              :label="item.label"
              :value="item.value"
            />
          </ElSelect>
        </ElFormItem>

        <ElFormItem label="问题描述" prop="description">
          <ElInput
            v-model="form.description"
            type="textarea"
            :rows="5"
            maxlength="500"
            show-word-limit
            placeholder="请描述具体问题"
          />
        </ElFormItem>

        <ElFormItem label="问题图片">
          <ElUpload
            v-model:file-list="uploadFiles"
            list-type="picture-card"
            :http-request="uploadFeedbackImage"
            :before-upload="beforeImageUpload"
            :on-remove="handleImageRemove"
            :limit="6"
            accept="image/jpeg,image/png,image/gif"
            multiple
          >
            <Icon icon="ep:plus" />
          </ElUpload>
        </ElFormItem>

        <ElSpace>
          <ElButton type="primary" :loading="submitLoading" @click="submitFeedback">
            <Icon icon="ep:check" class="mr-4px" />
            提交反馈
          </ElButton>
          <ElButton @click="resetForm">
            <Icon icon="ep:refresh-left" class="mr-4px" />
            清空
          </ElButton>
        </ElSpace>
      </ElForm>
    </ContentWrap>

    <ContentWrap title="我的反馈记录" class="mt-16px">
      <div class="feedback-toolbar">
        <ElSelect
          v-model="feedbackQuery.status"
          class="status-filter"
          placeholder="状态"
          @change="handleStatusChange"
        >
          <ElOption
            v-for="item in statusOptions"
            :key="item.value"
            :label="item.label"
            :value="item.value"
          />
        </ElSelect>
        <ElButton @click="loadFeedbacks">
          <Icon icon="ep:refresh" class="mr-4px" />
          刷新
        </ElButton>
      </div>

      <ElTable
        v-loading="feedbackLoading"
        :data="feedbackList"
        border
        class="feedback-table"
        empty-text="暂无反馈记录"
      >
        <ElTableColumn prop="id" label="编号" width="80" />
        <ElTableColumn label="摊贩" min-width="180">
          <template #default="{ row }">
            <div>{{ row.stall?.name || '-' }}</div>
            <div class="table-sub-text">{{ row.stall?.address || '' }}</div>
          </template>
        </ElTableColumn>
        <ElTableColumn label="类型" width="120">
          <template #default="{ row }">
            {{ getTypeLabel(row.type) }}
          </template>
        </ElTableColumn>
        <ElTableColumn prop="description" label="描述" min-width="220" show-overflow-tooltip />
        <ElTableColumn label="图片" min-width="150">
          <template #default="{ row }">
            <div v-if="normalizeImages(row.images).length" class="image-list">
              <ElImage
                v-for="image in normalizeImages(row.images)"
                :key="image"
                class="feedback-image"
                :src="image"
                :preview-src-list="normalizeImages(row.images)"
                fit="cover"
                preview-teleported
              />
            </div>
            <span v-else class="table-sub-text">无</span>
          </template>
        </ElTableColumn>
        <ElTableColumn label="状态" width="100">
          <template #default="{ row }">
            <ElTag :type="getStatusMeta(row.status).type">
              {{ getStatusMeta(row.status).label }}
            </ElTag>
          </template>
        </ElTableColumn>
        <ElTableColumn prop="result" label="处理结果" min-width="180" show-overflow-tooltip>
          <template #default="{ row }">
            {{ row.result || '-' }}
          </template>
        </ElTableColumn>
        <ElTableColumn prop="create_datetime" label="提交时间" width="180" />
      </ElTable>

      <div class="pagination-wrap">
        <ElPagination
          v-model:current-page="feedbackQuery.page"
          :page-size="feedbackQuery.limit"
          layout="total, prev, pager, next"
          :total="feedbackTotal"
          @current-change="handlePageChange"
        />
      </div>
    </ContentWrap>
  </div>
</template>

<style lang="less" scoped>
.vendor-feedback-page {
  .vendor-feedback-form {
    max-width: 720px;
  }

  .form-control {
    width: 100%;
  }

  .stall-summary {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 10px 18px;
    padding: 12px 14px;
    margin-bottom: 18px;
    font-size: 13px;
    color: var(--el-text-color-regular);
    background: var(--el-fill-color-light);
    border: 1px solid var(--el-border-color-lighter);
    border-radius: 6px;
  }

  .summary-label {
    display: inline-block;
    min-width: 42px;
    margin-right: 8px;
    color: var(--el-text-color-secondary);
  }

  .feedback-toolbar {
    display: flex;
    gap: 10px;
    margin-bottom: 14px;
  }

  .status-filter {
    width: 180px;
  }

  .feedback-table {
    width: 100%;
  }

  .table-sub-text {
    margin-top: 2px;
    font-size: 12px;
    color: var(--el-text-color-secondary);
  }

  .image-list {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
  }

  .feedback-image {
    width: 42px;
    height: 42px;
    border-radius: 4px;
    border: 1px solid var(--el-border-color-lighter);
  }

  .pagination-wrap {
    display: flex;
    justify-content: flex-end;
    margin-top: 14px;
  }

  @media (max-width: 768px) {
    .stall-summary {
      grid-template-columns: 1fr;
    }

    .feedback-toolbar {
      flex-direction: column;
      align-items: stretch;
    }

    .status-filter {
      width: 100%;
    }
  }
}
</style>
