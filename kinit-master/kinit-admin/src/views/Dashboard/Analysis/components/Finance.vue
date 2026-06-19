<script setup lang="ts">
import {
  ElRow,
  ElCol,
  ElDivider,
  ElSkeleton,
  ElTable,
  ElTableColumn,
  ElRadioGroup,
  ElRadioButton,
  ElDatePicker
} from 'element-plus'
import { ref, reactive } from 'vue'
import { Echart } from '@/components/Echart'
import { lineOptions, line2Options, pieOptions } from './finance-echarts-data'
import { EChartsOption } from 'echarts'
import { getVendorStatisticsApi, type FeedbackStatus, type FeedbackType } from '@/api/vadmin/vendor'

const loading = ref(false)

const lineOptionsData = reactive<EChartsOption>(lineOptions) as EChartsOption
const line2OptionsData = reactive<EChartsOption>(line2Options) as EChartsOption
const pieOptionsData = reactive<EChartsOption>(pieOptions) as EChartsOption

const tableData = ref<any[]>([])
const stallTotal = ref(0)
const inspectionTotal = ref(0)
const feedbackTotal = ref(0)
const completionRate = ref(0)

const typeLabelMap: Record<FeedbackType, string> = {
  hygiene: '卫生问题',
  noise: '噪音扰民',
  road: '占道经营',
  food_safety: '食品安全',
  other: '其他问题'
}

const statusLabelMap: Record<FeedbackStatus, string> = {
  pending: '待处理',
  handled: '已处理',
  rejected: '已驳回'
}

const radio = ref(0)
const date = ref()
const handleDateRadioChange = () => {}

const disabledDateFn = (time: any) => {
  return new Date('2023/01/01').getTime() > time.getTime() || time.getTime() > Date.now()
}

const loadStatistics = async () => {
  loading.value = true
  try {
    const res = await getVendorStatisticsApi()
    const stats = res.data
    if (!stats) return

    stallTotal.value = stats.stall_total
    inspectionTotal.value = stats.inspection_total
    feedbackTotal.value = stats.total
    completionRate.value = stats.completion_rate

    tableData.value = (stats.top_stalls || []).map((item) => ({
      name: item.stall_name,
      category: item.category || '便民摊点',
      order_quantity: String(item.inspection_count),
      buy_user_number: String(item.count),
      sales: String(item.handled_count),
      sales_volume: `${item.completion_rate}%`
    }))

    const trendDates = (stats.trend || []).map((item) => item.date)
    const feedbackTrend = (stats.trend || []).map((item) => item.feedback_count)
    const handledTrend = (stats.trend || []).map((item) => item.handled_count)
    ;(line2OptionsData.xAxis as any).data = trendDates
    ;(line2OptionsData.series as any[])[0].data = feedbackTrend.map((value) => value * 2 + 6)
    ;(line2OptionsData.series as any[])[1].data = handledTrend
    ;(pieOptionsData.series as any[])[0].data = (stats.by_status || []).map((item) => ({
      value: item.count,
      name: statusLabelMap[item.status] || item.status
    }))
    ;(lineOptionsData.xAxis as any).data = (stats.by_type || []).map(
      (item) => typeLabelMap[item.type] || item.type
    )
    ;(lineOptionsData.legend as any).data = ['问题数量']
    ;(lineOptionsData as any).series = [
      {
        name: '问题数量',
        type: 'bar',
        data: (stats.by_type || []).map((item) => item.count)
      }
    ]
  } finally {
    loading.value = false
  }
}

loadStatistics()
</script>

<template>
  <ElRadioGroup v-model="radio" @change="handleDateRadioChange">
    <ElRadioButton label="0">全部</ElRadioButton>
    <ElRadioButton label="1">今天</ElRadioButton>
    <ElRadioButton label="2">昨天</ElRadioButton>
    <ElRadioButton label="3">最近7天</ElRadioButton>
    <ElRadioButton label="4">最近30天</ElRadioButton>
    <ElDatePicker
      class="ml-2"
      v-model="date"
      type="daterange"
      range-separator="-"
      start-placeholder="开始时间"
      end-placeholder="结束时间"
      :disabled-date="disabledDateFn"
      :unlink-panels="true"
      size="default"
    />
  </ElRadioGroup>
  <ElDivider />
  <ElRow :gutter="20" class="pt-4">
    <ElCol :xs="12" :sm="6" class="border-r-1 border-r-[#f0f0f0] b-r-solid mb-2">
      <ElSkeleton :loading="loading" animated :rows="4">
        <div>
          <div class="text-[#787a7d] text-[12px]">备案摊位</div>
          <div class="text-[#121315] text-[20px] mt-[10px]">{{ stallTotal }} 个</div>
        </div>
      </ElSkeleton>
    </ElCol>
    <ElCol :xs="12" :sm="6" class="border-r-1 border-r-[#f0f0f0] b-r-solid mb-2">
      <ElSkeleton :loading="loading" animated :rows="4">
        <div>
          <div class="text-[#787a7d] text-[12px]">本月巡查</div>
          <div class="text-[#121315] text-[20px] mt-[10px]">{{ inspectionTotal }} 次</div>
        </div>
      </ElSkeleton>
    </ElCol>
    <ElCol :xs="12" :sm="6" class="border-r-1 border-r-[#f0f0f0] b-r-solid mb-2">
      <ElSkeleton :loading="loading" animated :rows="4">
        <div>
          <div class="text-[#787a7d] text-[12px]">反馈工单</div>
          <div class="text-[#121315] text-[20px] mt-[10px]">{{ feedbackTotal }} 件</div>
        </div>
      </ElSkeleton>
    </ElCol>
    <ElCol :xs="12" :sm="6" class="border-r-1 border-r-[#f0f0f0] b-r-solid">
      <ElSkeleton :loading="loading" animated :rows="4">
        <div>
          <div class="text-[#787a7d] text-[12px]">整改完成率</div>
          <div class="text-[#121315] text-[20px] mt-[10px]">{{ completionRate }}%</div>
        </div>
      </ElSkeleton>
    </ElCol>
    <ElCol :xs="12" :sm="6" />
  </ElRow>
  <ElDivider />
  <ElSkeleton :loading="loading" animated :rows="4">
    <Echart :options="line2OptionsData" :height="350" />
  </ElSkeleton>
  <ElDivider />
  <ElRow :gutter="20" class="pt-4">
    <ElCol :xs="24" :sm="6">
      <ElSkeleton :loading="loading" animated :rows="4">
        <Echart :options="pieOptionsData" :height="350" />
      </ElSkeleton>
    </ElCol>
    <ElCol :xs="24" :sm="18">
      <ElSkeleton :loading="loading" animated :rows="4">
        <Echart :options="lineOptionsData" :height="350" />
      </ElSkeleton>
    </ElCol>
  </ElRow>

  <ElDivider />

  <div class="mt-8">
    <ElTable
      :data="tableData"
      v-loading="loading"
      style="width: 100%"
      :headerCellStyle="{
        'background-color': '#f5f7fa',
        color: '#787a7d',
        'font-size': '12px'
      }"
    >
      <ElTableColumn type="index" width="50" />
      <ElTableColumn prop="name" label="重点点位" />
      <ElTableColumn prop="category" label="点位类型" />
      <ElTableColumn prop="order_quantity" label="巡查次数" />
      <ElTableColumn prop="buy_user_number" label="反馈工单" />
      <ElTableColumn prop="sales" label="已整改" align="center" />
      <ElTableColumn prop="sales_volume" label="整改完成率" align="center" />
    </ElTable>
  </div>
</template>

<style scoped></style>
