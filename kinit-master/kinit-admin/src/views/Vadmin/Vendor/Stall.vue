<script setup lang="ts">
import { onMounted, reactive, ref } from 'vue'
import { ContentWrap } from '@/components/ContentWrap'
import {
  ElButton,
  ElDialog,
  ElForm,
  ElFormItem,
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
  addVendorStallApi,
  delVendorStallsApi,
  getVendorStallsApi,
  putVendorStallApi,
  seedVendorDemoDataApi,
  type StallStatus,
  type VendorStall,
  type VendorStallPayload
} from '@/api/vadmin/vendor'

defineOptions({
  name: 'VendorStall'
})

const loading = ref(false)
const saveLoading = ref(false)
const seedLoading = ref(false)
const dialogVisible = ref(false)
const dialogTitle = ref('新增摊贩')
const formRef = ref<FormInstance>()
const stallList = ref<VendorStall[]>([])
const total = ref(0)

const query = reactive<{
  page: number
  limit: number
  name: string
  owner_name: string
  category: string
  status: '' | StallStatus
}>({
  page: 1,
  limit: 10,
  name: '',
  owner_name: '',
  category: '',
  status: ''
})

const form = reactive<VendorStallPayload>({
  name: '',
  owner_name: '',
  phone: '',
  address: '',
  category: '',
  status: 'active'
})

const rules = reactive<FormRules>({
  name: [{ required: true, message: '请填写摊贩名称', trigger: 'blur' }],
  owner_name: [{ required: true, message: '请填写摊主姓名', trigger: 'blur' }],
  address: [{ required: true, message: '请填写摊位地址', trigger: 'blur' }],
  category: [{ required: true, message: '请填写经营类型', trigger: 'blur' }],
  status: [{ required: true, message: '请选择状态', trigger: 'change' }]
})

const statusOptions: Array<{ label: string; value: StallStatus }> = [
  { label: '正常', value: 'active' },
  { label: '停用', value: 'inactive' }
]

const getStatusMeta = (value?: StallStatus | string | null) => {
  if (value === 'active') return { label: '正常', type: 'success' as const }
  if (value === 'inactive') return { label: '停用', type: 'info' as const }
  return { label: value || '未知', type: 'info' as const }
}

const loadStalls = async () => {
  loading.value = true
  try {
    const res = await getVendorStallsApi({
      page: query.page,
      limit: query.limit,
      name: query.name || undefined,
      owner_name: query.owner_name || undefined,
      category: query.category || undefined,
      status: query.status || undefined
    })
    stallList.value = res.data || []
    total.value = res.count || 0
  } catch {
    ElMessage.error('摊贩列表加载失败')
  } finally {
    loading.value = false
  }
}

const resetForm = () => {
  form.id = undefined
  form.name = ''
  form.owner_name = ''
  form.phone = ''
  form.address = ''
  form.category = ''
  form.status = 'active'
  formRef.value?.clearValidate()
}

const openCreateDialog = () => {
  dialogTitle.value = '新增摊贩'
  resetForm()
  dialogVisible.value = true
}

const openEditDialog = (row: VendorStall) => {
  dialogTitle.value = '编辑摊贩'
  form.id = row.id
  form.name = row.name
  form.owner_name = row.owner_name
  form.phone = row.phone || ''
  form.address = row.address
  form.category = row.category
  form.status = row.status
  dialogVisible.value = true
}

const submitForm = async () => {
  const valid = await formRef.value?.validate().catch(() => false)
  if (!valid) return

  saveLoading.value = true
  try {
    if (form.id) {
      await putVendorStallApi({ ...form, id: form.id })
      ElMessage.success('摊贩信息已更新')
    } else {
      await addVendorStallApi(form)
      ElMessage.success('摊贩信息已新增')
    }
    dialogVisible.value = false
    await loadStalls()
  } catch {
    ElMessage.error('保存失败')
  } finally {
    saveLoading.value = false
  }
}

const deleteStall = async (row: VendorStall) => {
  try {
    await delVendorStallsApi([row.id])
    ElMessage.success('删除成功')
    await loadStalls()
  } catch {
    ElMessage.error('删除失败')
  }
}

const seedDemoData = async () => {
  seedLoading.value = true
  try {
    const res = await seedVendorDemoDataApi()
    ElMessage.success(
      `已生成：摊贩 ${res.data.created_stalls} 个，用户 ${res.data.created_users} 个，工单 ${res.data.created_feedbacks} 个`
    )
    await loadStalls()
  } catch {
    ElMessage.error('演示数据生成失败')
  } finally {
    seedLoading.value = false
  }
}

const search = () => {
  query.page = 1
  loadStalls()
}

const resetSearch = () => {
  query.name = ''
  query.owner_name = ''
  query.category = ''
  query.status = ''
  search()
}

const handlePageChange = (page: number) => {
  query.page = page
  loadStalls()
}

onMounted(() => {
  loadStalls()
})
</script>

<template>
  <ContentWrap title="摊贩信息管理">
    <div class="stall-toolbar">
      <ElInput v-model="query.name" class="toolbar-item" placeholder="摊贩名称" clearable />
      <ElInput v-model="query.owner_name" class="toolbar-item" placeholder="摊主姓名" clearable />
      <ElInput v-model="query.category" class="toolbar-item" placeholder="经营类型" clearable />
      <ElSelect v-model="query.status" class="toolbar-item" placeholder="状态" clearable>
        <ElOption
          v-for="item in statusOptions"
          :key="item.value"
          :label="item.label"
          :value="item.value"
        />
      </ElSelect>
      <ElButton type="primary" @click="search">查询</ElButton>
      <ElButton @click="resetSearch">重置</ElButton>
      <ElButton type="primary" plain @click="openCreateDialog">新增摊贩</ElButton>
      <ElButton :loading="seedLoading" @click="seedDemoData">生成演示数据</ElButton>
    </div>

    <ElTable v-loading="loading" :data="stallList" border class="stall-table">
      <ElTableColumn prop="id" label="编号" width="80" />
      <ElTableColumn prop="name" label="摊贩名称" min-width="160" show-overflow-tooltip />
      <ElTableColumn prop="owner_name" label="摊主" width="110" />
      <ElTableColumn prop="phone" label="联系方式" width="140">
        <template #default="{ row }">{{ row.phone || '-' }}</template>
      </ElTableColumn>
      <ElTableColumn prop="category" label="经营类型" width="120" />
      <ElTableColumn prop="address" label="摊位地址" min-width="220" show-overflow-tooltip />
      <ElTableColumn label="状态" width="100">
        <template #default="{ row }">
          <ElTag :type="getStatusMeta(row.status).type">
            {{ getStatusMeta(row.status).label }}
          </ElTag>
        </template>
      </ElTableColumn>
      <ElTableColumn prop="create_datetime" label="创建时间" width="180" />
      <ElTableColumn label="操作" width="150" fixed="right">
        <template #default="{ row }">
          <ElButton type="primary" link @click="openEditDialog(row)">编辑</ElButton>
          <ElButton type="danger" link @click="deleteStall(row)">删除</ElButton>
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

    <ElDialog v-model="dialogVisible" :title="dialogTitle" width="560px">
      <ElForm ref="formRef" :model="form" :rules="rules" label-position="top">
        <ElFormItem label="摊贩名称" prop="name">
          <ElInput v-model="form.name" maxlength="80" placeholder="请输入摊贩名称" />
        </ElFormItem>
        <ElFormItem label="摊主" prop="owner_name">
          <ElInput v-model="form.owner_name" maxlength="40" placeholder="请输入摊主姓名" />
        </ElFormItem>
        <ElFormItem label="联系方式" prop="phone">
          <ElInput v-model="form.phone" maxlength="30" placeholder="请输入联系方式" />
        </ElFormItem>
        <ElFormItem label="经营类型" prop="category">
          <ElInput v-model="form.category" maxlength="40" placeholder="如早餐、小吃、水果" />
        </ElFormItem>
        <ElFormItem label="摊位地址" prop="address">
          <ElInput
            v-model="form.address"
            type="textarea"
            :rows="3"
            maxlength="160"
            show-word-limit
            placeholder="请输入摊位地址"
          />
        </ElFormItem>
        <ElFormItem label="状态" prop="status">
          <ElSelect v-model="form.status" class="w-[100%]">
            <ElOption
              v-for="item in statusOptions"
              :key="item.value"
              :label="item.label"
              :value="item.value"
            />
          </ElSelect>
        </ElFormItem>
      </ElForm>
      <template #footer>
        <ElButton @click="dialogVisible = false">取消</ElButton>
        <ElButton type="primary" :loading="saveLoading" @click="submitForm">保存</ElButton>
      </template>
    </ElDialog>
  </ContentWrap>
</template>

<style lang="less" scoped>
.stall-toolbar {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  margin-bottom: 14px;
}

.toolbar-item {
  width: 180px;
}

.stall-table {
  width: 100%;
}

.pagination-wrap {
  display: flex;
  justify-content: flex-end;
  margin-top: 14px;
}
</style>
