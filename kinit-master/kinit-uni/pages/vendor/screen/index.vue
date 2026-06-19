<template>
  <view class="screen">
    <view class="screen-title">流动摊贩“一户一档”监管大屏</view>

    <view class="metric-grid">
      <view v-for="item in metrics" :key="item.label" class="metric-card">
        <text>{{ item.label }}</text>
        <view>
          <strong>{{ item.value }}</strong>
          <span>{{ item.unit }}</span>
        </view>
        <small>实时</small>
      </view>
    </view>

    <view class="panel">
      <view class="panel-title">近7日问题趋势</view>
      <canvas id="trendCanvas" canvas-id="trendCanvas" class="chart-canvas"></canvas>
      <view class="chart-legend">
        <view class="legend-item"><view class="dot total-dot"></view><text>问题总数</text></view>
        <view class="legend-item"><view class="dot handled-dot"></view><text>已整改</text></view>
      </view>
    </view>

    <view class="panel">
      <view class="panel-title">问题类型分布</view>
      <canvas id="ringCanvas" canvas-id="ringCanvas" class="ring-canvas"></canvas>
      <view class="ring-legend">
        <view v-for="(item, index) in stats.by_type || []" :key="item.type" class="ring-legend-item">
          <view class="ring-dot" :style="{ background: ringColors[index % ringColors.length] }"></view>
          <text>{{ getTypeLabel(item.type) }} {{ item.count }}</text>
        </view>
      </view>
    </view>

    <view class="panel">
      <view class="panel-title">重点点位排行</view>
      <view v-for="(item, index) in topStalls" :key="item.stall_name" class="rank-line">
        <text class="no">{{ index + 1 }}</text>
        <text class="name">{{ item.stall_name }}</text>
        <text class="count">{{ item.pending_count }} 件待处理</text>
      </view>
    </view>

    <view class="panel">
      <view class="panel-title">逾期整改提醒</view>
      <view v-for="item in stats.warning_tickets || []" :key="item.id" class="warning-line">
        <text>GD-{{ String(item.id).padStart(3, '0') }}</text>
        <text>{{ getTypeLabel(item.type) }}</text>
        <text>{{ item.stall_name }}</text>
      </view>
    </view>
  </view>
</template>

<script>
import { getTypeLabel, getVendorStatistics } from '@/common/request/api/vendor.js'

export default {
  data() {
    return {
      stats: {},
      ringColors: ['#637bd2', '#9fd27a', '#f6c85f', '#df6b65', '#87c4dd']
    }
  },
  computed: {
    metrics() {
      return [
        { label: '备案摊位', value: this.stats.stall_total || 0, unit: '个' },
        { label: '待处理工单', value: this.stats.pending_count || 0, unit: '件' },
        { label: '本周巡查', value: this.stats.inspection_total || 0, unit: '次' },
        { label: '整改完成率', value: this.stats.completion_rate || 0, unit: '%' }
      ]
    },
    topStalls() {
      return (this.stats.top_stalls || []).slice(0, 6)
    },
    maxTrendCount() {
      const rows = this.stats.trend || []
      return Math.max(1, ...rows.map((item) => Math.max(item.feedback_count || 0, item.handled_count || 0)))
    }
  },
  onShow() {
    this.loadData()
  },
  onPullDownRefresh() {
    this.loadData().finally(() => uni.stopPullDownRefresh())
  },
  methods: {
    getTypeLabel,
    async loadData() {
      const res = await getVendorStatistics()
      this.stats = res.data || {}
      this.$nextTick(() => {
        this.drawCharts()
      })
    },
    drawCharts() {
      this.drawTrendChart()
      this.drawRingChart()
    },
    drawTrendChart() {
      uni
        .createSelectorQuery()
        .in(this)
        .select('#trendCanvas')
        .boundingClientRect((rect) => {
          const width = rect && rect.width ? rect.width : 320
          const height = rect && rect.height ? rect.height : 190
          const ctx = uni.createCanvasContext('trendCanvas', this)
          const rows = this.stats.trend || []
          const padding = { left: 38, right: 18, top: 18, bottom: 34 }
          const plotWidth = width - padding.left - padding.right
          const plotHeight = height - padding.top - padding.bottom
          const max = this.maxTrendCount

          ctx.clearRect(0, 0, width, height)
          ctx.setFontSize(10)
          ctx.setLineWidth(1)

          for (let index = 0; index <= 4; index += 1) {
            const y = padding.top + (plotHeight / 4) * index
            ctx.setStrokeStyle('#153b73')
            ctx.beginPath()
            ctx.moveTo(padding.left, y)
            ctx.lineTo(width - padding.right, y)
            ctx.stroke()
            ctx.setFillStyle('#9fc6ff')
            ctx.fillText(String(Math.round(max - (max / 4) * index)), 8, y + 3)
          }

          const getPoint = (item, index, key) => {
            const x = padding.left + (rows.length <= 1 ? plotWidth / 2 : (plotWidth / (rows.length - 1)) * index)
            const y = padding.top + plotHeight - ((item[key] || 0) / max) * plotHeight
            return { x, y }
          }

          const drawLine = (key, color) => {
            ctx.setStrokeStyle(color)
            ctx.setLineWidth(2)
            ctx.beginPath()
            rows.forEach((item, index) => {
              const point = getPoint(item, index, key)
              if (index === 0) ctx.moveTo(point.x, point.y)
              else ctx.lineTo(point.x, point.y)
            })
            ctx.stroke()
            rows.forEach((item, index) => {
              const point = getPoint(item, index, key)
              ctx.beginPath()
              ctx.setFillStyle(color)
              ctx.arc(point.x, point.y, 3, 0, Math.PI * 2)
              ctx.fill()
            })
          }

          drawLine('feedback_count', '#6e8fff')
          drawLine('handled_count', '#9fd27a')

          ctx.setFillStyle('#9fc6ff')
          rows.forEach((item, index) => {
            const point = getPoint(item, index, 'feedback_count')
            ctx.fillText(item.date, point.x - 16, height - 10)
          })

          ctx.draw()
        })
        .exec()
    },
    drawRingChart() {
      uni
        .createSelectorQuery()
        .in(this)
        .select('#ringCanvas')
        .boundingClientRect((rect) => {
          const width = rect && rect.width ? rect.width : 320
          const height = rect && rect.height ? rect.height : 210
          const ctx = uni.createCanvasContext('ringCanvas', this)
          const rows = (this.stats.by_type || []).filter((item) => item.count > 0)
          const total = rows.reduce((sum, item) => sum + item.count, 0) || 1
          const cx = width / 2
          const cy = height / 2
          const radius = Math.min(width, height) * 0.28
          const lineWidth = Math.max(24, radius * 0.42)
          let start = -Math.PI / 2

          ctx.clearRect(0, 0, width, height)
          ctx.setLineWidth(lineWidth)
          rows.forEach((item, index) => {
            const angle = (Math.PI * 2 * item.count) / total
            ctx.beginPath()
            ctx.setStrokeStyle(this.ringColors[index % this.ringColors.length])
            ctx.arc(cx, cy, radius, start, start + angle)
            ctx.stroke()
            start += angle
          })

          ctx.beginPath()
          ctx.setFillStyle('#050b18')
          ctx.arc(cx, cy, radius - lineWidth / 2 - 4, 0, Math.PI * 2)
          ctx.fill()
          ctx.setFillStyle('#dcecff')
          ctx.setFontSize(13)
          ctx.setTextAlign('center')
          ctx.fillText('问题类型', cx, cy - 4)
          ctx.setFontSize(18)
          ctx.fillText(String(total), cx, cy + 20)
          ctx.draw()
        })
        .exec()
    }
  }
}
</script>

<style lang="scss" scoped>
.screen {
  min-height: 100vh;
  padding: 24rpx;
  color: #dcecff;
  background: #050b18;
}

.screen-title {
  padding: 22rpx 0 30rpx;
  text-align: center;
  color: #fff;
  font-size: 34rpx;
  font-weight: 800;
  text-shadow: 0 0 18rpx #1d8cff;
}

.metric-grid {
  display: flex;
  flex-wrap: wrap;
  margin: -8rpx;
}

.metric-card {
  box-sizing: border-box;
  width: calc(50% - 16rpx);
  min-height: 150rpx;
  margin: 8rpx;
  padding: 22rpx;
  border: 1rpx solid rgba(74, 132, 255, 0.55);
  border-radius: 12rpx;
  background: linear-gradient(180deg, rgba(42, 92, 190, 0.35), rgba(9, 18, 40, 0.72));
  box-shadow: inset 0 0 28rpx rgba(30, 101, 255, 0.35);
}

.metric-card text,
.metric-card small {
  display: block;
  color: #9fc6ff;
  font-size: 24rpx;
}

.metric-card strong {
  margin-right: 8rpx;
  color: #35d8ff;
  font-size: 48rpx;
}

.metric-card span {
  color: #dcecff;
  font-size: 24rpx;
}

.metric-card small {
  color: #7ff0b5;
}

.panel {
  margin-top: 18rpx;
  padding: 24rpx;
  border: 1rpx solid rgba(74, 132, 255, 0.5);
  border-radius: 14rpx;
  background: rgba(7, 18, 42, 0.78);
}

.panel-title {
  margin-bottom: 20rpx;
  text-align: center;
  color: #fff;
  font-size: 30rpx;
  font-weight: 700;
}

.rank-line,
.warning-line {
  display: flex;
  align-items: center;
  margin-top: 16rpx;
  font-size: 24rpx;
}

.chart-canvas {
  width: 100%;
  height: 360rpx;
}

.ring-canvas {
  width: 100%;
  height: 380rpx;
}

.chart-legend,
.ring-legend {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 18rpx;
  color: #b9d7ff;
  font-size: 23rpx;
}

.legend-item,
.ring-legend-item {
  display: flex;
  align-items: center;
  white-space: nowrap;
}

.dot,
.ring-dot {
  display: inline-block;
  width: 18rpx;
  height: 18rpx;
  margin-right: 8rpx;
  border-radius: 50%;
}

.total-dot {
  background: #6e8fff;
}

.handled-dot {
  background: #9fd27a;
}


.no {
  width: 42rpx;
  height: 42rpx;
  line-height: 42rpx;
  text-align: center;
  border-radius: 10rpx;
  color: #fff;
  background: #1d8cff;
}

.name {
  flex: 1;
  min-width: 0;
  margin-left: 16rpx;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.count {
  color: #ffcf5a;
  white-space: nowrap;
}

.warning-line {
  justify-content: space-between;
  gap: 14rpx;
  padding: 14rpx;
  border-radius: 10rpx;
  background: rgba(23, 84, 160, 0.24);
}

.warning-line text {
  min-width: 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
</style>
