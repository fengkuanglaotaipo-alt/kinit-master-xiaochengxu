<template>
  <view class="page">
    <view class="header">
      <view class="header-title">移动监管工作台</view>
      <view class="header-desc">面向摊贩、公众和监管人员的日常办理入口</view>
    </view>

    <view class="section-title">业务办理</view>
    <view class="grid">
      <view v-for="item in userActions" :key="item.title" class="action" @click="go(item.url)">
        <view class="icon" :style="{ background: item.color }">{{ item.icon }}</view>
        <view class="action-title">{{ item.title }}</view>
        <view class="action-desc">{{ item.desc }}</view>
      </view>
    </view>

    <template v-if="isStaff">
      <view class="section-title">监管后台</view>
      <view class="grid">
        <view v-for="item in adminActions" :key="item.title" class="action" @click="go(item.url)">
          <view class="icon" :style="{ background: item.color }">{{ item.icon }}</view>
          <view class="action-title">{{ item.title }}</view>
          <view class="action-desc">{{ item.desc }}</view>
        </view>
      </view>
    </template>

    <view class="notice">
      <view class="notice-title">使用提示</view>
      <view class="notice-row">摊贩或公众可提交问题反馈并查看处理进度。</view>
      <view v-if="isStaff" class="notice-row">监管人员使用有权限的账号登录后，可进入监管工单处理。</view>
      <view v-else class="notice-row">当前为普通用户账号，仅展示本人反馈和个人资料相关功能。</view>
    </view>
  </view>
</template>

<script>
export default {
  data() {
    return {
      userActions: [
        {
          title: '问题反馈',
          desc: '现场问题上报',
          icon: '报',
          color: '#2478ff',
          url: '/pages/vendor/report/index'
        },
        {
          title: '我的反馈',
          desc: '进度和结果查询',
          icon: '查',
          color: '#15b8a6',
          url: '/pages/vendor/mine/index'
        },
        {
          title: '个人信息',
          desc: '查看和维护资料',
          icon: '人',
          color: '#f59e0b',
          url: '/pages/mine/info/index'
        }
      ],
      adminActions: [
        {
          title: '摊位管理',
          desc: '新增和编辑档案',
          icon: '摊',
          color: '#0ea5e9',
          url: '/pages/vendor/stall-admin/index'
        },
        {
          title: '监管工单',
          desc: '待处理反馈单',
          icon: '管',
          color: '#7c3aed',
          url: '/pages/vendor/tickets/index'
        },
        {
          title: '监管概览',
          desc: '数据概览和排行',
          icon: '数',
          color: '#2478ff',
          url: '/pages/vendor/overview/index'
        },
        {
          title: '用户分布',
          desc: '地图与分布概览',
          icon: '图',
          color: '#f05b72',
          url: '/pages/vendor/map/index'
        },
        {
          title: '智慧大屏',
          desc: '移动版监管大屏',
          icon: '屏',
          color: '#111827',
          url: '/pages/vendor/screen/index'
        }
      ]
    }
  },
  computed: {
    isStaff() {
      return this.$store.state.auth.isStaff
    }
  },
  methods: {
    go(url) {
      uni.navigateTo({ url })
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

.header {
  padding: 32rpx;
  border-radius: 18rpx;
  background: #fff;
}

.header-title {
  font-size: 38rpx;
  font-weight: 800;
  color: #172033;
}

.header-desc {
  margin-top: 12rpx;
  font-size: 26rpx;
  color: #7a8599;
}

.grid {
  display: flex;
  flex-wrap: wrap;
  margin: -10rpx;
  margin-top: 24rpx;
}

.section-title {
  margin-top: 28rpx;
  color: #172033;
  font-size: 31rpx;
  font-weight: 800;
}

.action {
  box-sizing: border-box;
  width: calc(50% - 20rpx);
  min-height: 210rpx;
  margin: 10rpx;
  padding: 24rpx;
  border-radius: 18rpx;
  background: #fff;
}

.icon {
  width: 72rpx;
  height: 72rpx;
  line-height: 72rpx;
  text-align: center;
  border-radius: 18rpx;
  color: #fff;
  font-size: 30rpx;
  font-weight: 700;
}

.action-title {
  margin-top: 18rpx;
  font-size: 32rpx;
  font-weight: 700;
  color: #172033;
}

.action-desc {
  margin-top: 8rpx;
  font-size: 24rpx;
  color: #7a8599;
}

.notice {
  margin-top: 26rpx;
  padding: 26rpx;
  border-radius: 18rpx;
  background: #fff;
}

.notice-title {
  margin-bottom: 14rpx;
  font-size: 30rpx;
  font-weight: 700;
  color: #172033;
}

.notice-row {
  margin-top: 10rpx;
  font-size: 26rpx;
  line-height: 1.6;
  color: #596579;
}
</style>
