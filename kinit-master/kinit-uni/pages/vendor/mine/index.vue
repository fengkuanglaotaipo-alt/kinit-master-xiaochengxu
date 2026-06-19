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
          <view class="stall">{{ item.stall ? item.stall.name : '未知摊位' }}</view>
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
        <view v-if="item.result" class="result">处理结果：{{ item.result }}</view>
      </view>
    </view>

    <u-empty v-else mode="list" text="暂无反馈记录"></u-empty>

    <view class="footer-action">
      <button class="report-btn" @click="goReport">新增反馈</button>
    </view>
  </view>
</template>

<script>
import {
  feedbackStatuses,
  getMyVendorFeedbacks,
  getStatusLabel,
  getTypeLabel,
  normalizeImageUrl
} from '@/common/request/api/vendor.js'

export default {
  data() {
    return {
      currentStatus: '',
      page: 1,
      limit: 20,
      finished: false,
      list: []
    }
  },
  computed: {
    tabs() {
      return [{ label: '全部', value: '' }].concat(feedbackStatuses)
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
      const params = {
        page: this.page,
        limit: this.limit
      }
      if (this.currentStatus) {
        params.status = this.currentStatus
      }
      const res = await getMyVendorFeedbacks(params)
      const rows = res.data || []
      this.list = this.list.concat(rows)
      this.finished = rows.length < this.limit
      this.page += 1
    },
    formatTime(value) {
      return value ? String(value).replace('T', ' ').slice(0, 16) : '-'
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
    goReport() {
      uni.navigateTo({ url: '/pages/vendor/report/index' })
    }
  }
}
</script>

<style lang="scss" scoped>
.page {
  min-height: 100vh;
  padding: 24rpx;
  padding-bottom: 140rpx;
  background: #f5f7fb;
}

.tabs {
  display: flex;
  gap: 12rpx;
  margin-bottom: 22rpx;
  overflow-x: auto;
}

.tab {
  flex: 0 0 auto;
  padding: 14rpx 28rpx;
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

.stall {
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

.meta {
  margin-top: 12rpx;
  color: #7a8599;
  font-size: 24rpx;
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
  flex-wrap: wrap;
  gap: 12rpx;
  margin-top: 18rpx;
}

.images image {
  width: 148rpx;
  height: 148rpx;
  border-radius: 10rpx;
  background: #edf1f7;
}

.result {
  padding: 18rpx;
  border-radius: 12rpx;
  background: #f4f7fb;
}

.footer-action {
  position: fixed;
  left: 0;
  right: 0;
  bottom: 0;
  padding: 20rpx 28rpx 34rpx;
  background: rgba(245, 247, 251, 0.96);
}

.report-btn {
  border-radius: 44rpx;
  color: #fff;
  background: #2478ff;
}
</style>
