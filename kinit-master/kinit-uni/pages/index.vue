<template>
  <view class="page">
    <view class="hero">
      <view>
        <view class="hello">你好，{{ name || '用户' }}</view>
        <view class="title">流动摊贩“一户一档”</view>
        <view class="subtitle">反馈上报、整改跟进、摊位档案查询</view>
      </view>
    </view>

    <view class="quick-grid">
      <view
        v-for="item in quickActions"
        :key="item.title"
        class="quick-card"
        :class="{ primary: item.primary }"
        @click="go(item.url)"
      >
        <view class="quick-title">{{ item.title }}</view>
        <view class="quick-desc">{{ item.desc }}</view>
      </view>
    </view>

    <view class="section">
      <view class="section-title">我的反馈概览</view>
      <view class="summary">
        <view class="summary-item">
          <text>{{ summary.total }}</text>
          <text>全部反馈</text>
        </view>
        <view class="summary-item">
          <text>{{ summary.pending }}</text>
          <text>待处理</text>
        </view>
        <view class="summary-item">
          <text>{{ summary.finished }}</text>
          <text>已办结</text>
        </view>
      </view>
    </view>
  </view>
</template>

<script>
import { wxShareMixins } from '@/common/mixins/share.js'
import { getMyVendorFeedbacks } from '@/common/request/api/vendor.js'

export default {
  mixins: [wxShareMixins],
  data() {
    return {
      summary: {
        total: 0,
        pending: 0,
        finished: 0
      }
    }
  },
  computed: {
    name() {
      return this.$store.state.auth.name
    },
    isStaff() {
      return this.$store.state.auth.isStaff
    },
    quickActions() {
      const userActions = [
        {
          title: '上报问题',
          desc: '提交本人反馈',
          url: '/pages/vendor/report/index',
          primary: true
        },
        {
          title: '我的反馈',
          desc: '只查看本人进度',
          url: '/pages/vendor/mine/index'
        },
        {
          title: '个人信息',
          desc: '查看和维护资料',
          url: '/pages/mine/info/index'
        }
      ]
      if (!this.isStaff) return userActions
      return userActions.concat([
        {
          title: '摊位档案',
          desc: '查询备案信息',
          url: '/pages/vendor/stalls/index'
        },
        {
          title: '监管工单',
          desc: '处理反馈工单',
          url: '/pages/vendor/tickets/index'
        },
        {
          title: '监管概览',
          desc: '数据趋势与排行',
          url: '/pages/vendor/overview/index'
        },
        {
          title: '智慧大屏',
          desc: '移动版监管看板',
          url: '/pages/vendor/screen/index'
        }
      ])
    }
  },
  onShow() {
    this.loadSummary()
  },
  methods: {
    go(url) {
      uni.navigateTo({ url })
    },
    async loadSummary() {
      const res = await getMyVendorFeedbacks({ page: 1, limit: 100 })
      const rows = res.data || []
      this.summary.total = rows.length
      this.summary.pending = rows.filter((item) => item.status === 'pending').length
      this.summary.finished = rows.filter((item) => item.status !== 'pending').length
    }
  }
}
</script>

<style lang="scss" scoped>
.page {
  min-height: 100vh;
  padding: 28rpx;
  background: #f5f7fb;
}

.hero {
  min-height: 240rpx;
  padding: 34rpx;
  border-radius: 20rpx;
  color: #fff;
  background: linear-gradient(135deg, #1768e8, #17b3a3);
}

.hello {
  font-size: 26rpx;
  opacity: 0.9;
}

.title {
  margin-top: 18rpx;
  font-size: 42rpx;
  font-weight: 800;
}

.subtitle {
  margin-top: 12rpx;
  font-size: 26rpx;
  opacity: 0.9;
}

.quick-grid {
  display: flex;
  flex-wrap: wrap;
  margin: -10rpx;
  margin-top: 24rpx;
}

.quick-card {
  box-sizing: border-box;
  width: calc(50% - 20rpx);
  min-height: 150rpx;
  margin: 10rpx;
  padding: 24rpx;
  border-radius: 18rpx;
  background: #fff;
}

.quick-card.primary {
  color: #fff;
  background: #2478ff;
}

.quick-title {
  font-size: 32rpx;
  font-weight: 700;
}

.quick-desc {
  margin-top: 12rpx;
  font-size: 24rpx;
  color: #7a8599;
}

.quick-card.primary .quick-desc {
  color: rgba(255, 255, 255, 0.86);
}

.section {
  margin-top: 28rpx;
  padding: 26rpx;
  border-radius: 18rpx;
  background: #fff;
}

.section-title {
  font-size: 32rpx;
  font-weight: 700;
  color: #172033;
}

.summary {
  display: flex;
  margin-top: 24rpx;
}

.summary-item {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 8rpx;
  text-align: center;
}

.summary-item text:first-child {
  font-size: 42rpx;
  font-weight: 800;
  color: #2478ff;
}

.summary-item text:last-child {
  font-size: 24rpx;
  color: #7a8599;
}
</style>
