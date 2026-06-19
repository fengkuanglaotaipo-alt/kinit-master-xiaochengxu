<template>
  <view class="page">
    <view class="tabs">
      <view
        v-for="item in tabs"
        :key="item.value"
        class="tab"
        :class="{ active: currentStatus === item.value }"
        @click="switchStatus(item.value)"
      >
        {{ item.label }}
      </view>
    </view>

    <view v-if="list.length" class="list">
      <view v-for="item in list" :key="item.id" class="card">
        <view class="card-head">
          <view class="title">{{ item.stall ? item.stall.name : '未知摊位' }}</view>
          <view class="status" :class="item.status">{{ getStatusLabel(item.status) }}</view>
        </view>
        <view class="meta">{{ getTypeLabel(item.type) }} · {{ formatTime(item.create_datetime) }}</view>
        <view class="desc">{{ item.description }}</view>
        <view v-if="normalizeImages(item.images).length" class="images">
          <image
            v-for="image in normalizeImages(item.images)"
            :key="image"
            :src="image"
            mode="aspectFill"
            @click="previewImage(image, normalizeImages(item.images))"
          />
        </view>
        <view class="info">
          <view>地址：{{ item.stall ? item.stall.address : '-' }}</view>
          <view>反馈人：{{ item.user ? item.user.name || item.user.nickname || item.user.telephone : '-' }}</view>
        </view>
        <button v-if="item.status === 'pending'" class="handle-btn" @click="openHandle(item)">
          处理工单
        </button>
        <view v-else-if="item.result" class="result">处理结果：{{ item.result }}</view>
      </view>
    </view>

    <u-empty v-else mode="list" text="暂无工单"></u-empty>

    <u-popup :show="popupVisible" mode="bottom" round="20" @close="popupVisible = false">
      <view class="popup">
        <view class="popup-title">处理反馈工单</view>
        <view class="field">
          <view class="label">处理状态</view>
          <picker :range="handleStatusNames" @change="onHandleStatusChange">
            <view class="picker-value">{{ handleStatusNames[handleStatusIndex] }}</view>
          </picker>
        </view>
        <view class="field">
          <view class="label">处理结果</view>
          <textarea
            v-model="handleForm.result"
            class="textarea"
            maxlength="300"
            placeholder="填写现场核查、整改或驳回说明"
            placeholder-class="placeholder"
          />
        </view>
        <button class="submit-btn" :loading="submitting" @click="submitHandle">提交处理</button>
      </view>
    </u-popup>
  </view>
</template>

<script>
import {
  feedbackStatuses,
  getStatusLabel,
  getTypeLabel,
  getVendorFeedbacks,
  handleVendorFeedback,
  normalizeImageUrl
} from '@/common/request/api/vendor.js'

const handleStatuses = [
  { label: '已处理', value: 'handled' },
  { label: '已驳回', value: 'rejected' }
]

export default {
  data() {
    return {
      currentStatus: 'pending',
      page: 1,
      limit: 20,
      finished: false,
      list: [],
      currentTicket: null,
      popupVisible: false,
      submitting: false,
      handleStatusIndex: 0,
      handleForm: {
        status: 'handled',
        result: ''
      }
    }
  },
  computed: {
    tabs() {
      return feedbackStatuses
    },
    handleStatusNames() {
      return handleStatuses.map((item) => item.label)
    }
  },
  onShow() {
    this.reload()
  },
  onPullDownRefresh() {
    this.reload().finally(() => uni.stopPullDownRefresh())
  },
  onReachBottom() {
    if (!this.finished) {
      this.loadList()
    }
  },
  methods: {
    getStatusLabel,
    getTypeLabel,
    switchStatus(status) {
      this.currentStatus = status
      this.reload()
    },
    async reload() {
      this.page = 1
      this.finished = false
      this.list = []
      await this.loadList()
    },
    async loadList() {
      const res = await getVendorFeedbacks({
        page: this.page,
        limit: this.limit,
        status: this.currentStatus
      })
      const rows = res.data || []
      this.list = this.list.concat(rows)
      this.finished = rows.length < this.limit
      this.page += 1
    },
    normalizeImages(images) {
      if (!images) return []
      if (Array.isArray(images)) return images.map(normalizeImageUrl).filter(Boolean)
      try {
        const parsed = JSON.parse(images)
        return Array.isArray(parsed) ? parsed.map(normalizeImageUrl).filter(Boolean) : []
      } catch (error) {
        return images ? [normalizeImageUrl(images)] : []
      }
    },
    previewImage(current, urls) {
      uni.previewImage({ current, urls })
    },
    formatTime(value) {
      return value ? String(value).replace('T', ' ').slice(0, 16) : '-'
    },
    openHandle(item) {
      this.currentTicket = item
      this.handleStatusIndex = 0
      this.handleForm = {
        status: 'handled',
        result: ''
      }
      this.popupVisible = true
    },
    onHandleStatusChange(e) {
      this.handleStatusIndex = Number(e.detail.value)
      this.handleForm.status = handleStatuses[this.handleStatusIndex].value
    },
    async submitHandle() {
      if (!this.handleForm.result.trim()) {
        this.$modal.showToast('请填写处理结果')
        return
      }
      this.submitting = true
      try {
        await handleVendorFeedback(this.currentTicket.id, {
          status: this.handleForm.status,
          result: this.handleForm.result.trim()
        })
        this.$modal.showToast('处理成功')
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

.tabs {
  display: flex;
  gap: 12rpx;
  margin-bottom: 22rpx;
}

.tab {
  flex: 1;
  padding: 14rpx 0;
  text-align: center;
  border-radius: 34rpx;
  font-size: 26rpx;
  color: #596579;
  background: #fff;
}

.tab.active {
  color: #fff;
  background: #2478ff;
}

.list {
  display: flex;
  flex-direction: column;
  gap: 20rpx;
}

.card {
  padding: 24rpx;
  border-radius: 16rpx;
  background: #fff;
}

.card-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 20rpx;
}

.title {
  flex: 1;
  min-width: 0;
  font-size: 32rpx;
  font-weight: 700;
  color: #172033;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.status {
  padding: 8rpx 16rpx;
  border-radius: 22rpx;
  font-size: 24rpx;
}

.status.pending {
  color: #9a6600;
  background: #fff0c2;
}

.status.handled {
  color: #087443;
  background: #d7f8e8;
}

.status.rejected {
  color: #9b1c1c;
  background: #ffe0e0;
}

.meta,
.info {
  margin-top: 12rpx;
  color: #7a8599;
  font-size: 24rpx;
  line-height: 1.7;
}

.desc,
.result {
  margin-top: 18rpx;
  color: #2c3547;
  font-size: 28rpx;
  line-height: 1.6;
}

.images {
  display: flex;
  gap: 12rpx;
  margin-top: 18rpx;
}

.images image {
  width: 148rpx;
  height: 148rpx;
  border-radius: 10rpx;
}

.handle-btn {
  margin-top: 22rpx;
  height: 76rpx;
  line-height: 76rpx;
  border-radius: 38rpx;
  color: #fff;
  background: #2478ff;
}

.result {
  padding: 18rpx;
  border-radius: 12rpx;
  background: #f4f7fb;
}

.popup {
  padding: 32rpx;
  padding-bottom: 48rpx;
  background: #fff;
}

.popup-title {
  margin-bottom: 26rpx;
  font-size: 34rpx;
  font-weight: 700;
  color: #172033;
}

.field {
  margin-bottom: 26rpx;
}

.label {
  margin-bottom: 14rpx;
  font-size: 28rpx;
  font-weight: 600;
  color: #172033;
}

.picker-value,
.textarea {
  box-sizing: border-box;
  width: 100%;
  border-radius: 12rpx;
  border: 1rpx solid #e3e8f2;
  background: #f8fafc;
}

.picker-value {
  min-height: 84rpx;
  padding: 22rpx;
  font-size: 28rpx;
}

.textarea {
  height: 200rpx;
  padding: 22rpx;
  font-size: 28rpx;
}

.placeholder {
  color: #9aa5b5;
}

.submit-btn {
  border-radius: 44rpx;
  color: #fff;
  background: #2478ff;
}
</style>
