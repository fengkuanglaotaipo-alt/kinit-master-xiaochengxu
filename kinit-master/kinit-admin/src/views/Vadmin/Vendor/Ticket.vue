<script setup lang="ts">
import { onMounted, reactive, ref } from 'vue'
import { ContentWrap } from '@/components/ContentWrap'
import {
  ElButton,
  ElDialog,
  ElForm,
  ElFormItem,
  ElImage,
  ElInput,
  ElMessage,
  ElOption,
  ElPagination,
  ElSelect,
  ElTable,
  ElTableColumn,
  ElTag
} from 'element-plus'
import type { FormInstance, FormRules } from 'element-plus'
import {
  getVendorFeedbacksApi,
  getVendorStallsApi,
  handleVendorFeedbackApi,
  type FeedbackStatus,
  type VendorFeedback,
  type VendorFeedbackHandlePayload,
  type VendorStall
} from '@/api/vadmin/vendor'

defineOptions({
  name: 'VendorTicket'
})

type TagType = 'success' | 'info' | 'warning' | 'danger'

const loading = ref(false)
const handleLoading = ref(false)
const dialogVisible = ref(false)
const currentRow = ref<VendorFeedback>()
const feedbackList = ref<VendorFeedback[]>([])
const stallOptions = ref<VendorStall[]>([])
const total = ref(0)
const formRef = ref<FormInstance>()

const query = reactive<{
  page: number
  limit: number
  status: '' | FeedbackStatus
  stall_id?: number
  keyword: string
}>({
  page: 1,
  limit: 10,
  status: '',
  stall_id: undefined,
  keyword: ''
})

const handleForm = reactive<VendorFeedbackHandlePayload>({
  status: 'handled',
  result: ''
})

const handleRules = reactive<FormRules>({
  status: [{ required: true, message: '请选择处理状态', trigger: 'change' }],
  result: [{ required: true, message: '请填写处理结果', trigger: 'blur' }]
})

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

const typeMap = {
  hygiene: '卫生问题',
  noise: '噪音扰民',
  road: '占道经营',
  food_safety: '食品安全',
  other: '其他问题'
}

const getStatusMeta = (value?: FeedbackStatus | string | null) => {
  return (
    statusMap[value as FeedbackStatus] || {
      label: value || '未知',
      type: 'info' as TagType
    }
  )
}

const normalizeImages = (value: VendorFeedback['images']): string[] => {
  if (Array.isArray(value)) return value.filter(Boolean)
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

const loadStalls = async () => {
  const res = await getVendorStallsApi({ page: 1, limit: 200 })
  stallOptions.value = res.data || []
}

const loadTickets = async () => {
  loading.value = true
  try {
    const res = await getVendorFeedbacksApi({
      page: query.page,
      limit: query.limit,
      status: query.status || undefined,
      stall_id: query.stall_id,
      keyword: query.keyword || undefined
    })
    feedbackList.value = res.data || []
    total.value = res.count || 0
  } catch {
    ElMessage.error('工单列表加载失败')
  } finally {
    loading.value = false
  }
}

const search = () => {
  query.page = 1
  loadTickets()
}

const resetSearch = () => {
  query.status = ''
  query.stall_id = undefined
  query.keyword = ''
  search()
}

const openHandleDialog = (row: VendorFeedback) => {
  if (row.status !== 'pending') {
    ElMessage.warning('该工单已结束，不能重复处理')
    return
  }
  currentRow.value = row
  handleForm.status = 'handled'
  handleForm.result = ''
  dialogVisible.value = true
}

const submitHandle = async () => {
  const valid = await formRef.value?.validate().catch(() => false)
  if (!valid || !currentRow.value) return
  if (currentRow.value.status !== 'pending') {
    ElMessage.warning('该工单已结束，不能重复处理')
    dialogVisible.value = false
    await loadTickets()
    return
  }

  handleLoading.value = true
  try {
    await handleVendorFeedbackApi(currentRow.value.id, {
      status: handleForm.status,
      result: handleForm.result
    })
    ElMessage.success('处理成功')
    dialogVisible.value = false
    await loadTickets()
  } catch {
    ElMessage.error('处理失败')
  } finally {
    handleLoading.value = false
  }
}

const handlePageChange = (page: number) => {
  query.page = page
  loadTickets()
}

onMounted(() => {
  loadStalls()
  loadTickets()
})
</script>

<template>
  <ContentWrap title="反馈工单处理">
    <div class="ticket-toolbar">
      <ElSelect v-model="query.status" class="toolbar-item" placeholder="状态" clearable>
        <ElOption
          v-for="item in statusOptions"
          :key="item.value"
          :label="item.label"
          :value="item.value"
        />
      </ElSelect>
      <ElSelect
        v-model="query.stall_id"
        class="toolbar-item"
        placeholder="摊贩"
        clearable
        filterable
      >
        <ElOption v-for="item in stallOptions" :key="item.id" :label="item.name" :value="item.id" />
      </ElSelect>
      <ElInput
        v-model="query.keyword"
        class="keyword-input"
        placeholder="问题描述关键词"
        clearable
      />
      <ElButton type="primary" @click="search">查询</ElButton>
      <ElButton @click="resetSearch">重置</ElButton>
    </div>

    <ElTable v-loading="loading" :data="feedbackList" border class="ticket-table">
      <ElTableColumn prop="id" label="编号" width="80" />
      <ElTableColumn label="摊贩" min-width="180">
        <template #default="{ row }">
          <div>{{ row.stall?.name || '-' }}</div>
          <div class="table-sub-text">{{ row.stall?.address || '' }}</div>
        </template>
      </ElTableColumn>
      <ElTableColumn label="反馈用户" min-width="120">
        <template #default="{ row }">
          {{ row.user?.name || row.user?.nickname || row.user?.telephone || '-' }}
        </template>
      </ElTableColumn>
      <ElTableColumn label="类型" width="120">
        <template #default="{ row }">
          {{ typeMap[row.type] || row.type }}
        </template>
      </ElTableColumn>
      <ElTableColumn prop="description" label="描述" min-width="220" show-overflow-tooltip />
      <ElTableColumn label="图片" min-width="140">
        <template #default="{ row }">
          <div v-if="normalizeImages(row.images).length" class="image-list">
            <ElImage
              v-for="image in normalizeImages(row.images)"
              :key="image"
              class="ticket-image"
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
      <ElTableColumn label="操作" width="120" fixed="right">
        <template #default="{ row }">
          <ElButton
            v-if="row.status === 'pending'"
            type="primary"
            link
            @click="openHandleDialog(row)"
          >
            处理
          </ElButton>
          <span v-else class="table-sub-text">已结束</span>
        </template>
      </ElTableColumn>
    </ElTable>

    <div class="pagination-wrap">
      <ElPagination
        v-model:current-page="query.page"
        :page-size="query.limit"
        layout="total, prev, pager, next"
        :total="total"
        @current-change="handlePageChange"
      />
    </div>

    <ElDialog v-model="dialogVisible" title="处理反馈工单" width="520px">
      <ElForm ref="formRef" :model="handleForm" :rules="handleRules" label-position="top">
        <ElFormItem label="处理状态" prop="status">
          <ElSelect v-model="handleForm.status" class="w-[100%]">
            <ElOption label="已处理" value="handled" />
            <ElOption label="已驳回" value="rejected" />
          </ElSelect>
        </ElFormItem>
        <ElFormItem label="处理结果" prop="result">
          <ElInput
            v-model="handleForm.result"
            type="textarea"
            :rows="4"
            maxlength="300"
            show-word-limit
            placeholder="请填写处理结果"
          />
        </ElFormItem>
      </ElForm>
      <template #footer>
        <ElButton @click="dialogVisible = false">取消</ElButton>
        <ElButton type="primary" :loading="handleLoading" @click="submitHandle">保存</ElButton>
      </template>
    </ElDialog>
  </ContentWrap>
</template>

<style lang="less" scoped>
.ticket-toolbar {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  margin-bottom: 14px;
}

.toolbar-item {
  width: 180px;
}

.keyword-input {
  width: 240px;
}

.ticket-table {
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

.ticket-image {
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
</style>
