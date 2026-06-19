<script lang="ts" setup>
import { Echart } from '@/components/Echart'
import { ref, onBeforeUnmount } from 'vue'
import { FullScreenContainer, Decoration8, BorderBox11 } from '@kjgl77/datav-vue3'
import { getVendorStatisticsApi, type FeedbackType } from '@/api/vadmin/vendor'

const typeLabelMap: Record<FeedbackType, string> = {
  hygiene: '卫生问题',
  noise: '噪音扰民',
  road: '占道经营',
  food_safety: '食品安全',
  other: '其他问题'
}

const statCards = ref([
  { label: '备案摊位', value: 0, unit: '个', trend: '实时' },
  { label: '待处理工单', value: 0, unit: '件', trend: '实时' },
  { label: '本周巡查', value: 0, unit: '次', trend: '实时' },
  { label: '整改完成率', value: 0, unit: '%', trend: '实时' }
])

const areaRows = ref<string[][]>([])
const warningRows = ref<string[][]>([])
const trendOptions = ref({})
const categoryOptions = ref({})

const buildData = async () => {
  const res = await getVendorStatisticsApi()
  const stats = res.data
  if (!stats) return

  statCards.value = [
    { label: '备案摊位', value: stats.stall_total, unit: '个', trend: '实时' },
    { label: '待处理工单', value: stats.pending_count, unit: '件', trend: '实时' },
    { label: '本周巡查', value: stats.inspection_total, unit: '次', trend: '实时' },
    { label: '整改完成率', value: stats.completion_rate, unit: '%', trend: '实时' }
  ]

  areaRows.value = (stats.top_stalls || [])
    .slice(0, 6)
    .map((item) => [
      item.stall_name,
      String(item.inspection_count),
      String(item.pending_count),
      String(item.handled_count),
      `${item.completion_rate}%`
    ])

  warningRows.value = (stats.warning_tickets || [])
    .slice(0, 6)
    .map((item) => [
      `GD-${String(item.id).padStart(3, '0')}`,
      typeLabelMap[item.type] || item.type,
      item.stall_name || item.address,
      '待处理'
    ])

  trendOptions.value = {
    tooltip: { trigger: 'axis' },
    legend: {
      data: ['问题总数', '已整改', '新增问题'],
      textStyle: { color: '#b9d7ff' }
    },
    grid: { left: 40, right: 20, top: 55, bottom: 35 },
    xAxis: {
      type: 'category',
      data: (stats.trend || []).map((item) => item.date),
      axisLabel: { color: '#9fc6ff' }
    },
    yAxis: {
      type: 'value',
      axisLabel: { color: '#9fc6ff' },
      splitLine: { lineStyle: { color: '#153b73' } }
    },
    series: [
      {
        name: '问题总数',
        type: 'line',
        smooth: true,
        data: (stats.trend || []).map((item) => item.feedback_count)
      },
      {
        name: '已整改',
        type: 'line',
        smooth: true,
        data: (stats.trend || []).map((item) => item.handled_count)
      },
      {
        name: '新增问题',
        type: 'bar',
        data: (stats.trend || []).map((item) => item.feedback_count)
      }
    ]
  }

  categoryOptions.value = {
    tooltip: { trigger: 'item' },
    legend: {
      type: 'scroll',
      orient: 'horizontal',
      left: 'center',
      bottom: 14,
      itemWidth: 14,
      itemHeight: 10,
      itemGap: 8,
      pageIconColor: '#35d8ff',
      pageIconInactiveColor: '#244d82',
      pageTextStyle: { color: '#b9d7ff' },
      textStyle: {
        color: '#b9d7ff',
        fontSize: 12,
        width: 64,
        overflow: 'truncate'
      }
    },
    series: [
      {
        name: '问题类型',
        type: 'pie',
        radius: ['32%', '52%'],
        center: ['50%', '40%'],
        avoidLabelOverlap: true,
        label: {
          color: '#dcecff',
          width: 68,
          overflow: 'truncate'
        },
        labelLine: {
          length: 8,
          length2: 10
        },
        data: (stats.by_type || []).map((item) => ({
          value: item.count,
          name: typeLabelMap[item.type] || item.type
        }))
      }
    ]
  }
}

buildData()

const timer = setInterval(buildData, 8000)

onBeforeUnmount(() => {
  clearInterval(timer)
})
</script>

<template>
  <div id="vendor-screen">
    <div class="screen-stage">
      <FullScreenContainer>
        <div class="screen-header">
          <Decoration8 class="header-decoration" />
          <div class="screen-title">流动摊贩“一户一档”监管大屏</div>
          <Decoration8 :reverse="true" class="header-decoration" />
        </div>

        <div class="screen-content">
          <div class="stat-grid">
            <div v-for="item in statCards" :key="item.label" class="stat-card">
              <div class="stat-label">{{ item.label }}</div>
              <div class="stat-value">
                {{ item.value }}<span>{{ item.unit }}</span>
              </div>
              <div class="stat-trend">较上周 {{ item.trend }}</div>
            </div>
          </div>

          <div class="main-grid">
            <BorderBox11 title="近30日问题趋势" class="panel">
              <Echart :options="trendOptions" height="100%" />
            </BorderBox11>
            <BorderBox11 title="问题类型分布" class="panel">
              <Echart :options="categoryOptions" height="100%" />
            </BorderBox11>
          </div>

          <div class="bottom-grid">
            <BorderBox11 title="重点点位排行" class="panel">
              <div class="rank-list">
                <div v-for="(row, index) in areaRows" :key="row[0]" class="rank-item">
                  <span class="rank-no">{{ index + 1 }}</span>
                  <span class="rank-name">{{ row[0] }}</span>
                  <span class="rank-value">{{ row[2] }} 件待处理</span>
                </div>
              </div>
            </BorderBox11>
            <BorderBox11 title="逾期整改提醒" class="panel">
              <div class="warning-list">
                <div v-for="row in warningRows" :key="row[0]" class="warning-item">
                  <span>{{ row[0] }}</span>
                  <span>{{ row[1] }}</span>
                  <span>{{ row[2] }}</span>
                  <strong>{{ row[3] }}</strong>
                </div>
              </div>
            </BorderBox11>
          </div>
        </div>
      </FullScreenContainer>
    </div>
  </div>
</template>

<style lang="less">
#vendor-screen {
  width: 100%;
  min-height: calc(100vh - 96px);
  padding: 18px;
  overflow: auto;
  color: #dcecff;
  background: #f3f6fb;

  .screen-stage {
    width: min(100%, 1600px);
    aspect-ratio: 16 / 9;
    min-height: 720px;
    margin: 0 auto;
    border-radius: 8px;
    overflow: hidden;
    background-color: #030409;
    box-shadow: 0 14px 40px rgba(21, 45, 95, 0.22);
  }

  #dv-full-screen-container {
    position: relative !important;
    width: 100% !important;
    height: 100% !important;
    transform: none !important;
    background-image: url('@/assets/imgs/bg.png');
    background-size: 100% 100%;
    display: flex;
    flex-direction: column;
    padding: 0 18px 18px;
  }

  .screen-header {
    height: 72px;
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  .header-decoration {
    width: 30%;
    height: 52px;
  }

  .screen-title {
    flex: 1;
    text-align: center;
    font-size: 30px;
    font-weight: 700;
    letter-spacing: 0;
    color: #fff;
    text-shadow: 0 0 14px #1d8cff;
  }

  .screen-content {
    flex: 1;
    min-height: 0;
    display: grid;
    grid-template-rows: 120px minmax(0, 1fr) minmax(190px, 0.6fr);
    gap: 12px;
  }

  .stat-grid {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 12px;
    min-height: 0;
  }

  .stat-card {
    position: relative;
    box-sizing: border-box;
    min-height: 0;
    padding: 18px 24px;
    overflow: hidden;
    border: 1px solid rgba(74, 132, 255, 0.55);
    border-radius: 6px;
    background: linear-gradient(180deg, rgba(42, 92, 190, 0.35), rgba(9, 18, 40, 0.72)),
      rgba(7, 18, 42, 0.72);
    box-shadow:
      inset 0 0 24px rgba(30, 101, 255, 0.45),
      0 0 18px rgba(30, 101, 255, 0.18);
  }

  .stat-label {
    position: relative;
    z-index: 1;
    font-size: 16px;
    line-height: 1.3;
    white-space: nowrap;
    color: #9fc6ff;
  }

  .stat-value {
    position: relative;
    z-index: 1;
    margin-top: 10px;
    font-size: 36px;
    line-height: 1;
    font-weight: 700;
    color: #35d8ff;

    span {
      margin-left: 6px;
      font-size: 15px;
      color: #dcecff;
    }
  }

  .stat-trend {
    position: relative;
    z-index: 1;
    margin-top: 8px;
    color: #7ff0b5;
  }

  .main-grid {
    display: grid;
    grid-template-columns: minmax(0, 1.45fr) minmax(0, 1fr);
    gap: 12px;
    min-height: 0;
  }

  .bottom-grid {
    display: grid;
    grid-template-columns: minmax(0, 1fr) minmax(0, 1fr);
    gap: 12px;
    min-height: 0;
  }

  .panel {
    box-sizing: border-box;
    min-height: 0;

    .border-box-content {
      box-sizing: border-box;
      padding: 48px 24px 28px;
    }
  }

  .rank-list,
  .warning-list {
    display: flex;
    flex-direction: column;
    gap: 10px;
    height: 100%;
    overflow: hidden;
    font-size: 16px;
    padding-right: 10px;
  }

  .rank-item,
  .warning-item {
    display: grid;
    grid-template-columns: 44px minmax(0, 1fr) 110px;
    align-items: center;
    min-height: 34px;
    padding: 6px 10px;
    background: rgba(23, 84, 160, 0.25);
    border-radius: 4px;
  }

  .warning-item {
    grid-template-columns: 82px 96px minmax(0, 1fr) 76px;
    column-gap: 10px;
  }

  .rank-name,
  .warning-item span {
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }

  .rank-no {
    width: 26px;
    height: 26px;
    line-height: 26px;
    text-align: center;
    border-radius: 4px;
    background: #1d8cff;
    color: #fff;
  }

  .rank-value,
  .warning-item strong {
    color: #ffcf5a;
    min-width: 3.5em;
    overflow: visible;
    white-space: nowrap;
    text-align: right;
  }

  @media (max-width: 1200px) {
    .screen-stage {
      min-height: 640px;
    }

    .screen-title {
      font-size: 24px;
    }

    .stat-value {
      font-size: 30px;
    }
  }
}
</style>
