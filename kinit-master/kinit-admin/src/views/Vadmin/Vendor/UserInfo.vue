<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { ContentWrap } from '@/components/ContentWrap'
import {
  ElButton,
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
import { getUserListApi, postCurrentUserUpdateInfo } from '@/api/vadmin/auth/user'
import { useAuthStore } from '@/store/modules/auth'

defineOptions({
  name: 'VendorUserInfo'
})

interface UserRow {
  id: number
  name: string
  nickname?: string
  telephone: string
  gender?: string
  is_active?: boolean
  is_staff?: boolean
  create_datetime?: string
  last_login?: string
}

const authStore = useAuthStore()
const isStaff = computed(() => authStore.getUser.is_staff === true)

const loading = ref(false)
const saveLoading = ref(false)
const formRef = ref<FormInstance>()
const userList = ref<UserRow[]>([])
const total = ref(0)

const query = reactive({
  page: 1,
  limit: 10,
  name: '',
  telephone: ''
})

const currentForm = reactive({
  name: '',
  nickname: '',
  telephone: '',
  gender: '0'
})

const phoneValidator = (_rule: unknown, value: string, callback: (error?: Error) => void) => {
  if (!/^1\d{10}$/.test(value || '')) {
    callback(new Error('请输入正确的手机号'))
    return
  }
  callback()
}

const rules = reactive<FormRules>({
  name: [{ required: true, message: '请填写姓名', trigger: 'blur' }],
  telephone: [
    { required: true, message: '请填写手机号', trigger: 'blur' },
    { validator: phoneValidator, trigger: 'blur' }
  ],
  gender: [{ required: true, message: '请选择性别', trigger: 'change' }]
})

const genderOptions = [
  { label: '男', value: '0' },
  { label: '女', value: '1' }
]

const formatGender = (value?: string) => {
  return genderOptions.find((item) => item.value === value)?.label || '未设置'
}

const syncCurrentForm = () => {
  const user = authStore.getUser
  currentForm.name = user.name || ''
  currentForm.nickname = user.nickname || ''
  currentForm.telephone = user.telephone || ''
  currentForm.gender = user.gender || '0'
}

const loadUsers = async () => {
  if (!isStaff.value) return
  loading.value = true
  try {
    const res = await getUserListApi({
      page: query.page,
      limit: query.limit,
      name: query.name || undefined,
      telephone: query.telephone || undefined,
      is_staff: false
    })
    userList.value = res.data || []
    total.value = res.count || 0
  } catch {
    ElMessage.error('用户列表加载失败')
  } finally {
    loading.value = false
  }
}

const search = () => {
  query.page = 1
  loadUsers()
}

const resetSearch = () => {
  query.name = ''
  query.telephone = ''
  search()
}

const handlePageChange = (page: number) => {
  query.page = page
  loadUsers()
}

const saveCurrentInfo = async () => {
  const valid = await formRef.value?.validate().catch(() => false)
  if (!valid) return

  saveLoading.value = true
  try {
    const res = await postCurrentUserUpdateInfo(currentForm)
    if (res) {
      authStore.updateUser(res.data)
      syncCurrentForm()
      ElMessage.success('用户信息已保存')
    }
  } finally {
    saveLoading.value = false
  }
}

onMounted(() => {
  syncCurrentForm()
  loadUsers()
})
</script>

<template>
  <ContentWrap v-if="isStaff" title="用户信息管理">
    <div class="user-toolbar">
      <ElInput v-model="query.name" class="toolbar-item" placeholder="姓名" clearable />
      <ElInput v-model="query.telephone" class="toolbar-item" placeholder="手机号" clearable />
      <ElButton type="primary" @click="search">查询</ElButton>
      <ElButton @click="resetSearch">重置</ElButton>
      <ElButton @click="loadUsers">刷新</ElButton>
    </div>

    <ElTable v-loading="loading" :data="userList" border class="user-table">
      <ElTableColumn prop="id" label="编号" width="80" />
      <ElTableColumn prop="name" label="姓名" min-width="120" />
      <ElTableColumn prop="nickname" label="昵称" min-width="120">
        <template #default="{ row }">{{ row.nickname || '-' }}</template>
      </ElTableColumn>
      <ElTableColumn prop="telephone" label="手机号" width="140" />
      <ElTableColumn label="性别" width="90">
        <template #default="{ row }">{{ formatGender(row.gender) }}</template>
      </ElTableColumn>
      <ElTableColumn label="状态" width="100">
        <template #default="{ row }">
          <ElTag :type="row.is_active ? 'success' : 'info'">
            {{ row.is_active ? '正常' : '停用' }}
          </ElTag>
        </template>
      </ElTableColumn>
      <ElTableColumn prop="last_login" label="最近登录" width="180">
        <template #default="{ row }">{{ row.last_login || '-' }}</template>
      </ElTableColumn>
      <ElTableColumn prop="create_datetime" label="注册时间" width="180" />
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
  </ContentWrap>

  <ContentWrap v-else title="用户信息">
    <ElForm
      ref="formRef"
      class="current-user-form"
      label-position="top"
      :model="currentForm"
      :rules="rules"
    >
      <ElFormItem label="姓名" prop="name">
        <ElInput v-model="currentForm.name" maxlength="30" placeholder="请输入姓名" />
      </ElFormItem>
      <ElFormItem label="昵称" prop="nickname">
        <ElInput v-model="currentForm.nickname" maxlength="30" placeholder="请输入昵称" />
      </ElFormItem>
      <ElFormItem label="手机号" prop="telephone">
        <ElInput v-model="currentForm.telephone" maxlength="11" placeholder="请输入手机号" />
      </ElFormItem>
      <ElFormItem label="性别" prop="gender">
        <ElSelect v-model="currentForm.gender" class="w-[100%]">
          <ElOption
            v-for="item in genderOptions"
            :key="item.value"
            :label="item.label"
            :value="item.value"
          />
        </ElSelect>
      </ElFormItem>
      <ElButton type="primary" :loading="saveLoading" @click="saveCurrentInfo">保存</ElButton>
    </ElForm>
  </ContentWrap>
</template>

<style lang="less" scoped>
.user-toolbar {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  margin-bottom: 14px;
}

.toolbar-item {
  width: 180px;
}

.user-table {
  width: 100%;
}

.current-user-form {
  max-width: 560px;
}

.pagination-wrap {
  display: flex;
  justify-content: flex-end;
  margin-top: 14px;
}
</style>
