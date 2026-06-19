<template>
  <view class="page">
    <view class="toolbar">
      <input v-model="keyword" placeholder="搜索摊位名称" placeholder-class="placeholder" @confirm="reload" />
      <button @click="openCreate">新增</button>
    </view>

    <view v-if="list.length" class="list">
      <view v-for="item in list" :key="item.id" class="card">
        <view class="head">
          <view>
            <view class="name">{{ item.name }}</view>
            <view class="meta">{{ item.category }} · {{ item.owner_name }}</view>
          </view>
          <view class="badge" :class="item.status">{{ item.status === 'active' ? '启用' : '停用' }}</view>
        </view>
        <view class="row">电话：{{ item.phone || '-' }}</view>
        <view class="row">地址：{{ item.address }}</view>
        <button class="edit-btn" @click="openEdit(item)">编辑档案</button>
      </view>
    </view>

    <u-empty v-else mode="list" text="暂无摊位档案"></u-empty>

    <u-popup :show="popupVisible" mode="bottom" round="20" @close="popupVisible = false">
      <view class="popup">
        <view class="popup-title">{{ form.id ? '编辑摊位档案' : '新增摊位档案' }}</view>
        <view class="field">
          <view class="label">摊位名称</view>
          <input v-model="form.name" class="input" placeholder="请输入摊位名称" />
        </view>
        <view class="field">
          <view class="label">经营者</view>
          <input v-model="form.owner_name" class="input" placeholder="请输入经营者姓名" />
        </view>
        <view class="field">
          <view class="label">联系电话</view>
          <input v-model="form.phone" class="input" placeholder="请输入联系电话" />
        </view>
        <view class="field">
          <view class="label">经营品类</view>
          <input v-model="form.category" class="input" placeholder="请输入经营品类" />
        </view>
        <view class="field">
          <view class="label">经营地址</view>
          <input v-model="form.address" class="input" placeholder="请输入经营地址" />
        </view>
        <view class="field">
          <view class="label">档案状态</view>
          <picker :range="statusNames" @change="onStatusChange">
            <view class="picker-value">{{ statusNames[statusIndex] }}</view>
          </picker>
        </view>
        <button class="submit-btn" :loading="submitting" @click="submit">保存档案</button>
      </view>
    </u-popup>
  </view>
</template>

<script>
import {
  createVendorStall,
  getVendorStalls,
  updateVendorStall
} from '@/common/request/api/vendor.js'

const statuses = [
  { label: '启用', value: 'active' },
  { label: '停用', value: 'inactive' }
]

export default {
  data() {
    return {
      keyword: '',
      list: [],
      page: 1,
      limit: 20,
      finished: false,
      popupVisible: false,
      submitting: false,
      statusIndex: 0,
      form: this.getEmptyForm()
    }
  },
  computed: {
    statusNames() {
      return statuses.map((item) => item.label)
    }
  },
  onShow() {
    this.reload()
  },
  onPullDownRefresh() {
    this.reload().finally(() => uni.stopPullDownRefresh())
  },
  onReachBottom() {
    if (!this.finished) this.loadList()
  },
  methods: {
    getEmptyForm() {
      return {
        id: '',
        name: '',
        owner_name: '',
        phone: '',
        address: '',
        category: '',
        status: 'active'
      }
    },
    async reload() {
      this.page = 1
      this.finished = false
      this.list = []
      await this.loadList()
    },
    async loadList() {
      const params = {
        page: this.page,
        limit: this.limit
      }
      if (this.keyword.trim()) params.name = this.keyword.trim()
      const res = await getVendorStalls(params)
      const rows = res.data || []
      this.list = this.list.concat(rows)
      this.finished = rows.length < this.limit
      this.page += 1
    },
    openCreate() {
      this.form = this.getEmptyForm()
      this.statusIndex = 0
      this.popupVisible = true
    },
    openEdit(item) {
      this.form = { ...item }
      this.statusIndex = statuses.findIndex((status) => status.value === item.status)
      if (this.statusIndex < 0) this.statusIndex = 0
      this.popupVisible = true
    },
    onStatusChange(e) {
      this.statusIndex = Number(e.detail.value)
      this.form.status = statuses[this.statusIndex].value
    },
    async submit() {
      if (!this.form.name || !this.form.owner_name || !this.form.address || !this.form.category) {
        this.$modal.showToast('请补全摊位信息')
        return
      }
      this.submitting = true
      try {
        const payload = {
          name: this.form.name,
          owner_name: this.form.owner_name,
          phone: this.form.phone,
          address: this.form.address,
          category: this.form.category,
          status: this.form.status
        }
        if (this.form.id) {
          await updateVendorStall(this.form.id, payload)
        } else {
          await createVendorStall(payload)
        }
        this.$modal.showToast('保存成功')
        this.popupVisible = false
        this.reload()
      } finally {
        this.submitting = false
      }
    }
  }
}
</script>

<style lang="scss" scoped>
.page {
  min-height: 100vh;
  padding: 24rpx;
  background: #f5f7fb;
}

.toolbar {
  display: flex;
  gap: 16rpx;
  margin-bottom: 22rpx;
}

.toolbar input {
  flex: 1;
  height: 78rpx;
  padding: 0 24rpx;
  border-radius: 12rpx;
  background: #fff;
}

.toolbar button {
  width: 138rpx;
  height: 78rpx;
  line-height: 78rpx;
  border-radius: 12rpx;
  color: #fff;
  background: #2478ff;
}

.placeholder {
  color: #9aa5b5;
}

.list {
  display: flex;
  flex-direction: column;
}

.card {
  margin-bottom: 20rpx;
  padding: 24rpx;
  border-radius: 16rpx;
  background: #fff;
}

.head {
  display: flex;
  justify-content: space-between;
  gap: 20rpx;
}

.name {
  color: #172033;
  font-size: 32rpx;
  font-weight: 800;
}

.meta,
.row {
  margin-top: 10rpx;
  color: #667085;
  font-size: 25rpx;
}

.badge {
  align-self: flex-start;
  padding: 8rpx 16rpx;
  border-radius: 22rpx;
  font-size: 24rpx;
}

.badge.active {
  color: #087443;
  background: #d7f8e8;
}

.badge.inactive {
  color: #7a8599;
  background: #edf1f7;
}

.edit-btn {
  margin-top: 20rpx;
  height: 74rpx;
  line-height: 74rpx;
  border-radius: 38rpx;
  color: #2478ff;
  background: #edf5ff;
}

.popup {
  padding: 32rpx;
  padding-bottom: 48rpx;
  background: #fff;
}

.popup-title {
  margin-bottom: 24rpx;
  color: #172033;
  font-size: 34rpx;
  font-weight: 800;
}

.field {
  margin-bottom: 20rpx;
}

.label {
  margin-bottom: 10rpx;
  color: #172033;
  font-size: 27rpx;
  font-weight: 700;
}

.input,
.picker-value {
  box-sizing: border-box;
  width: 100%;
  min-height: 82rpx;
  padding: 22rpx;
  border-radius: 12rpx;
  border: 1rpx solid #e3e8f2;
  background: #f8fafc;
}

.submit-btn {
  margin-top: 16rpx;
  border-radius: 44rpx;
  color: #fff;
  background: #2478ff;
}
</style>
