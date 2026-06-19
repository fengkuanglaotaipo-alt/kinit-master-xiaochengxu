<template>
  <view class="page">
    <view class="search">
      <input
        v-model="keyword"
        confirm-type="search"
        placeholder="搜索摊位、经营者、地址"
        placeholder-class="placeholder"
        @confirm="reload"
      />
      <button @click="reload">搜索</button>
    </view>

    <view v-if="list.length" class="list">
      <view v-for="item in list" :key="item.id" class="card">
        <view class="card-head">
          <view>
            <view class="name">{{ item.name }}</view>
            <view class="category">{{ item.category }}</view>
          </view>
          <view class="badge" :class="item.status">{{ item.status === 'active' ? '备案中' : '停用' }}</view>
        </view>
        <view class="row">经营者：{{ item.owner_name || '-' }}</view>
        <view class="row">联系电话：{{ item.phone || '-' }}</view>
        <view class="row">经营地址：{{ item.address }}</view>
        <button class="feedback-btn" @click="goReport(item)">反馈问题</button>
      </view>
    </view>

    <u-empty v-else mode="list" text="暂无摊位档案"></u-empty>
  </view>
</template>

<script>
import { getVendorStalls } from '@/common/request/api/vendor.js'

export default {
  data() {
    return {
      keyword: '',
      page: 1,
      limit: 20,
      finished: false,
      list: []
    }
  },
  onLoad() {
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
    async reload() {
      this.page = 1
      this.finished = false
      this.list = []
      await this.loadList()
    },
    async loadList() {
      const params = {
        page: this.page,
        limit: this.limit,
        status: 'active'
      }
      if (this.keyword.trim()) {
        params.name = this.keyword.trim()
      }
      const res = await getVendorStalls(params)
      const rows = res.data || []
      this.list = this.list.concat(rows)
      this.finished = rows.length < this.limit
      this.page += 1
    },
    goReport(item) {
      uni.navigateTo({ url: `/pages/vendor/report/index?stall_id=${item.id}` })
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

.search {
  display: flex;
  gap: 16rpx;
  margin-bottom: 22rpx;
}

.search input {
  flex: 1;
  height: 78rpx;
  padding: 0 24rpx;
  border-radius: 12rpx;
  background: #fff;
  font-size: 28rpx;
}

.search button {
  width: 150rpx;
  height: 78rpx;
  line-height: 78rpx;
  border-radius: 12rpx;
  color: #fff;
  font-size: 28rpx;
  background: #2478ff;
}

.placeholder {
  color: #9aa5b5;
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
  justify-content: space-between;
  gap: 20rpx;
  margin-bottom: 18rpx;
}

.name {
  font-size: 34rpx;
  font-weight: 700;
  color: #172033;
}

.category {
  margin-top: 8rpx;
  font-size: 24rpx;
  color: #7a8599;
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

.row {
  margin-top: 12rpx;
  color: #3d485c;
  font-size: 28rpx;
  line-height: 1.5;
}

.feedback-btn {
  margin-top: 22rpx;
  height: 74rpx;
  line-height: 74rpx;
  border-radius: 38rpx;
  color: #2478ff;
  background: #edf5ff;
}
</style>
