<template>
  <view class="page">
    <map class="map" :latitude="center.latitude" :longitude="center.longitude" :scale="5" :markers="markers" />

    <view class="panel">
      <view class="panel-title">用户分布概览</view>
      <view class="panel-subtitle">移动端使用小程序原生地图展示，数据口径对应 Web 用户分布页</view>
      <view class="city-grid">
        <view v-for="item in distribution" :key="item.name" class="city-card">
          <text>{{ item.name }}</text>
          <strong>{{ item.total }}</strong>
        </view>
      </view>
    </view>
  </view>
</template>

<script>
const distribution = [
  { name: '石家庄', latitude: 38.042007, longitude: 114.514976, total: 76 },
  { name: '保定', latitude: 38.873891, longitude: 115.464806, total: 63 },
  { name: '唐山', latitude: 39.63068, longitude: 118.180149, total: 55 },
  { name: '邯郸', latitude: 36.625849, longitude: 114.53915, total: 48 },
  { name: '秦皇岛', latitude: 39.935385, longitude: 119.600493, total: 36 },
  { name: '北京', latitude: 39.904211, longitude: 116.407394, total: 22 },
  { name: '天津', latitude: 39.084158, longitude: 117.200983, total: 18 }
]

export default {
  data() {
    return {
      distribution,
      center: {
        latitude: 38.042007,
        longitude: 114.514976
      }
    }
  },
  computed: {
    markers() {
      return this.distribution.map((item, index) => ({
        id: index + 1,
        latitude: item.latitude,
        longitude: item.longitude,
        title: `${item.name} ${item.total}`,
        label: {
          content: String(item.total),
          color: '#ffffff',
          fontSize: 12,
          borderRadius: 18,
          bgColor: '#f05b72',
          padding: 6
        },
        width: 18,
        height: 18
      }))
    }
  }
}
</script>

<style lang="scss" scoped>
.page {
  min-height: 100vh;
  background: #f5f7fb;
}

.map {
  width: 100%;
  height: 56vh;
}

.panel {
  position: relative;
  margin-top: -36rpx;
  padding: 28rpx;
  border-radius: 28rpx 28rpx 0 0;
  background: #fff;
}

.panel-title {
  color: #172033;
  font-size: 34rpx;
  font-weight: 800;
}

.panel-subtitle {
  margin-top: 10rpx;
  color: #7a8599;
  font-size: 24rpx;
  line-height: 1.5;
}

.city-grid {
  display: flex;
  flex-wrap: wrap;
  margin: 18rpx -8rpx 0;
}

.city-card {
  box-sizing: border-box;
  width: calc(50% - 16rpx);
  margin: 8rpx;
  padding: 20rpx;
  border-radius: 14rpx;
  background: #fff7f9;
  border: 1rpx solid #ffd9e0;
}

.city-card text {
  color: #2c3547;
  font-size: 26rpx;
}

.city-card strong {
  display: block;
  margin-top: 8rpx;
  color: #f05b72;
  font-size: 36rpx;
}
</style>
