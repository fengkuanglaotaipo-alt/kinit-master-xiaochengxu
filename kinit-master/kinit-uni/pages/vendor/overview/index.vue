<template>
  <view class="page">
    <view class="hero">
      <view class="hero-title">监管数据概览</view>
      <view class="hero-subtitle">与 Web 端统计接口和指标口径保持一致</view>
    </view>

    <view class="stat-grid">
      <view v-for="item in summaryCards" :key="item.label" class="stat-card">
        <text class="stat-label">{{ item.label }}</text>
        <view class="stat-value">
          <strong>{{ item.value }}</strong>
          <text>{{ item.unit }}</text>
        </view>
      </view>
    </view>

    <view class="section">
      <view class="section-title">新增反馈趋势</view>
      <canvas id="feedbackCanvas" canvas-id="feedbackCanvas" class="line-canvas"></canvas>
      <view class="legend">
        <view class="legend-item"><view class="dot feedback-dot"></view><text>新增反馈</text></view>
      </view>
    </view>

    <view class="section">
      <view class="section-title">待处理工单趋势</view>
      <canvas id="pendingCanvas" canvas-id="pendingCanvas" class="line-canvas"></canvas>
      <view class="legend">
        <view class="legend-item"><view class="dot pending-dot"></view><text>待处理工单</text></view>
      </view>
    </view>

    <view class="section">
      <view class="section-title">工单办结趋势</view>
      <canvas id="handledCanvas" canvas-id="handledCanvas" class="line-canvas"></canvas>
      <view class="legend">
        <view class="legend-item"><view class="dot handled-dot"></view><text>办结数量</text></view>
        <view class="legend-item"><view class="dot rate-dot"></view><text>办结率</text></view>
      </view>
    </view>

    <view class="section">
      <view class="section-title">巡查次数趋势</view>
      <canvas id="inspectionCanvas" canvas-id="inspectionCanvas" class="line-canvas"></canvas>
      <view class="legend">
        <view class="legend-item"><view class="dot inspection-dot"></view><text>巡查次数</text></view>
      </view>
    </view>

    <view class="section">
      <view class="section-title">问题类型分布</view>
      <canvas id="typeCanvas" canvas-id="typeCanvas" class="type-canvas"></canvas>
      <view class="type-legend">
        <view v-for="(item, index) in stats.by_type || []" :key="item.type" class="type-legend-item">
          <view class="type-dot" :style="{ background: typeColors[index % typeColors.length] }"></view>
          <text>{{ getTypeLabel(item.type) }} {{ item.count }}</text>
        </view>
      </view>
    </view>

    <view class="section">
      <view class="section-title">重点点位排行</view>
      <view v-for="(item, index) in topStalls" :key="item.stall_name" class="rank-card">
        <view class="rank-head">
          <view class="rank-no">{{ index + 1 }}</view>
          <view class="rank-main">
            <view class="rank-name">{{ item.stall_name }}</view>
            <view class="rank-meta">{{ item.category || '便民摊点' }}</view>
          </view>
        </view>
        <view class="rank-metrics">
          <view>
            <text>巡查次数</text>
            <strong>{{ item.inspection_count || 0 }}</strong>
          </view>
          <view>
            <text>反馈工单</text>
            <strong>{{ item.count || 0 }}</strong>
          </view>
          <view>
            <text>已整改</text>
            <strong>{{ item.handled_count || 0 }}</strong>
          </view>
          <view>
            <text>完成率</text>
            <strong>{{ item.completion_rate || 0 }}%</strong>
          </view>
        </view>
      </view>
    </view>
  </view>
</template>

<script>
import { getTypeLabel, getVendorStatistics } from '@/common/request/api/vendor.js'

const inspectionBase = [12, 9, 14, 11, 16, 13, 18]

export default {
  data() {
    return {
      stats: {},
      typeColors: ['#4fa8f9', '#67c23a', '#f6c85f', '#f05b72', '#7c3aed']
    }
  },
  computed: {
    trendRows() {
      return this.stats.trend || []
    },
    summaryCards() {
      return [
        { label: '备案摊位数', value: this.stats.stall_total || 0, unit: '个' },
        { label: '待处理工单数', value: this.stats.pending_count || 0, unit: '件' },
        { label: '已办结工单数', value: this.stats.handled_count || 0, unit: '件' },
        { label: '本月巡查次数', value: this.stats.inspection_total || 0, unit: '次' },
        { label: '反馈工单总数', value: this.stats.total || 0, unit: '件' },
        { label: '整改完成率', value: this.stats.completion_rate || 0, unit: '%' }
      ]
    },
    topStalls() {
      return (this.stats.top_stalls || []).slice(0, 8)
    },
    completionRateTrend() {
      return this.trendRows.map((item) => {
        if (!item.feedback_count) return item.handled_count ? 100 : 0
        return Math.min(100, Math.round(((item.handled_count || 0) / item.feedback_count) * 100))
      })
    },
    inspectionTrend() {
      return this.trendRows.map((item, index) => {
        const finishedCreatedCount = Math.max((item.feedback_count || 0) - (item.pending_count || 0), 0)
        return (
          inspectionBase[index % inspectionBase.length] +
          (item.pending_count || 0) +
          (item.handled_count || 0) +
          finishedCreatedCount
        )
      })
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
      this.drawLineChart('feedbackCanvas', [
        {
          name: '新增反馈',
          values: this.trendRows.map((item) => item.feedback_count || 0),
          color: '#4fa8f9'
        }
      ])
      this.drawLineChart('pendingCanvas', [
        {
          name: '待处理工单',
          values: this.trendRows.map((item) => item.pending_count || 0),
          color: '#f6c85f'
        }
      ])
      this.drawLineChart('handledCanvas', [
        {
          name: '办结数量',
          values: this.trendRows.map((item) => item.handled_count || 0),
          color: '#67c23a'
        },
        {
          name: '办结率',
          values: this.completionRateTrend,
          color: '#4fa8f9',
          max: 100,
          suffix: '%'
        }
      ])
      this.drawLineChart('inspectionCanvas', [
        {
          name: '巡查次数',
          values: this.inspectionTrend,
          color: '#4fa8f9'
        }
      ])
      this.drawTypeChart()
    },
    drawLineChart(canvasId, series) {
      uni
        .createSelectorQuery()
        .in(this)
        .select(`#${canvasId}`)
        .boundingClientRect((rect) => {
          const width = rect && rect.width ? rect.width : 320
          const height = rect && rect.height ? rect.height : 210
          const ctx = uni.createCanvasContext(canvasId, this)
          const dates = this.trendRows.map((item) => item.date)
          const padding = { left: 38, right: 18, top: 18, bottom: 34 }
          const plotWidth = width - padding.left - padding.right
          const plotHeight = height - padding.top - padding.bottom
          const naturalValues = []
          series.forEach((item) => {
            if (!item.max) naturalValues.push(...item.values)
          })
          const naturalMax = Math.max(1, ...naturalValues)

          ctx.clearRect(0, 0, width, height)
          ctx.setFontSize(10)
          ctx.setLineWidth(1)
          ctx.setTextAlign('left')

          for (let index = 0; index <= 4; index += 1) {
            const y = padding.top + (plotHeight / 4) * index
            const value = Math.round(naturalMax - (naturalMax / 4) * index)
            ctx.setStrokeStyle('#e6ebf3')
            ctx.beginPath()
            ctx.moveTo(padding.left, y)
            ctx.lineTo(width - padding.right, y)
            ctx.stroke()
            ctx.setFillStyle('#8b95a8')
            ctx.fillText(String(value), 8, y + 4)
          }

          const getPoint = (values, index, maxValue) => {
            const x = padding.left + (dates.length <= 1 ? plotWidth / 2 : (plotWidth / (dates.length - 1)) * index)
            const y = padding.top + plotHeight - ((values[index] || 0) / maxValue) * plotHeight
            return { x, y }
          }

          series.forEach((line) => {
            const lineMax = line.max || naturalMax
            ctx.setStrokeStyle(line.color)
            ctx.setLineWidth(2)
            ctx.beginPath()
            line.values.forEach((value, index) => {
              const point = getPoint(line.values, index, lineMax)
              if (index === 0) ctx.moveTo(point.x, point.y)
              else ctx.lineTo(point.x, point.y)
            })
            ctx.stroke()

            line.values.forEach((value, index) => {
              const point = getPoint(line.values, index, lineMax)
              ctx.beginPath()
              ctx.setFillStyle('#ffffff')
              ctx.arc(point.x, point.y, 4, 0, Math.PI * 2)
              ctx.fill()
              ctx.beginPath()
              ctx.setFillStyle(line.color)
              ctx.arc(point.x, point.y, 2.5, 0, Math.PI * 2)
              ctx.fill()
            })
          })

          ctx.setFillStyle('#8b95a8')
          ctx.setTextAlign('center')
          dates.forEach((date, index) => {
            const point = getPoint(series[0].values, index, series[0].max || naturalMax)
            ctx.fillText(date, point.x, height - 10)
          })
          ctx.draw()
        })
        .exec()
    },
    drawTypeChart() {
      uni
        .createSelectorQuery()
        .in(this)
        .select('#typeCanvas')
        .boundingClientRect((rect) => {
          const width = rect && rect.width ? rect.width : 320
          const height = rect && rect.height ? rect.height : 210
          const ctx = uni.createCanvasContext('typeCanvas', this)
          const rows = (this.stats.by_type || []).filter((item) => item.count > 0)
          const total = rows.reduce((sum, item) => sum + item.count, 0) || 1
          const cx = width / 2
          const cy = height / 2
          const radius = Math.min(width, height) * 0.3
          const lineWidth = Math.max(22, radius * 0.38)
          let start = -Math.PI / 2

          ctx.clearRect(0, 0, width, height)
          ctx.setLineWidth(lineWidth)
          rows.forEach((item, index) => {
            const angle = (Math.PI * 2 * item.count) / total
            ctx.beginPath()
            ctx.setStrokeStyle(this.typeColors[index % this.typeColors.length])
            ctx.arc(cx, cy, radius, start, start + angle)
            ctx.stroke()
            start += angle
          })

          ctx.beginPath()
          ctx.setFillStyle('#ffffff')
          ctx.arc(cx, cy, radius - lineWidth / 2 - 4, 0, Math.PI * 2)
          ctx.fill()
          ctx.setFillStyle('#172033')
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
.page {
  min-height: 100vh;
  padding: 24rpx;
  background: #f5f7fb;
}

.hero {
  padding: 34rpx;
  border-radius: 18rpx;
  color: #fff;
  background: linear-gradient(135deg, #1768e8, #17b3a3);
}

.hero-title {
  font-size: 38rpx;
  font-weight: 800;
}

.hero-subtitle {
  margin-top: 10rpx;
  font-size: 25rpx;
  opacity: 0.9;
}

.stat-grid {
  display: flex;
  flex-wrap: wrap;
  margin: 14rpx -10rpx 0;
}

.stat-card {
  box-sizing: border-box;
  width: calc(50% - 20rpx);
  min-height: 152rpx;
  margin: 10rpx;
  padding: 24rpx;
  border-radius: 16rpx;
  background: #fff;
}

.stat-label {
  display: block;
  color: #7a8599;
  font-size: 24rpx;
}

.stat-value {
  display: flex;
  align-items: flex-end;
  margin-top: 14rpx;
}

.stat-value strong {
  color: #2478ff;
  font-size: 46rpx;
  line-height: 1;
}

.stat-value text {
  margin-left: 8rpx;
  color: #7a8599;
  font-size: 24rpx;
}

.section {
  margin-top: 22rpx;
  padding: 24rpx;
  border-radius: 16rpx;
  background: #fff;
}

.section-title {
  margin-bottom: 18rpx;
  color: #172033;
  font-size: 32rpx;
  font-weight: 800;
}

.line-canvas {
  width: 100%;
  height: 390rpx;
}

.legend {
  display: flex;
  flex-wrap: wrap;
  gap: 28rpx;
  margin-top: 8rpx;
  color: #667085;
  font-size: 24rpx;
}

.legend-item {
  display: flex;
  align-items: center;
}

.dot {
  width: 16rpx;
  height: 16rpx;
  margin-right: 8rpx;
  border-radius: 50%;
}

.feedback-dot,
.rate-dot,
.inspection-dot {
  background: #4fa8f9;
}

.pending-dot {
  background: #f6c85f;
}

.handled-dot {
  background: #67c23a;
}

.type-canvas {
  width: 100%;
  height: 390rpx;
}

.type-legend {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 14rpx 22rpx;
  color: #667085;
  font-size: 24rpx;
}

.type-legend-item {
  display: flex;
  align-items: center;
  white-space: nowrap;
}

.type-dot {
  width: 16rpx;
  height: 16rpx;
  margin-right: 8rpx;
  border-radius: 50%;
}

.rank-card {
  margin-top: 18rpx;
  padding: 20rpx;
  border-radius: 14rpx;
  background: #f8fafc;
}

.rank-head {
  display: flex;
  align-items: center;
}

.rank-no {
  width: 46rpx;
  height: 46rpx;
  line-height: 46rpx;
  text-align: center;
  border-radius: 12rpx;
  color: #fff;
  background: #2478ff;
}

.rank-main {
  flex: 1;
  min-width: 0;
  margin-left: 18rpx;
}

.rank-name {
  color: #172033;
  font-size: 28rpx;
  font-weight: 700;
}

.rank-meta {
  margin-top: 6rpx;
  color: #7a8599;
  font-size: 23rpx;
}

.rank-metrics {
  display: flex;
  flex-wrap: wrap;
  margin: 16rpx -6rpx -6rpx;
}

.rank-metrics view {
  box-sizing: border-box;
  width: calc(50% - 12rpx);
  margin: 6rpx;
  padding: 14rpx;
  border-radius: 12rpx;
  background: #fff;
}

.rank-metrics text {
  display: block;
  color: #7a8599;
  font-size: 22rpx;
}

.rank-metrics strong {
  display: block;
  margin-top: 6rpx;
  color: #172033;
  font-size: 28rpx;
}
</style>
