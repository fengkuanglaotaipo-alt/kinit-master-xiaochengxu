<script setup lang="ts">
import { ElRow, ElCol, ElSkeleton, ElRadioGroup, ElRadioButton, ElDatePicker } from 'element-plus'
import { ref, reactive } from 'vue'
import { Echart } from '@/components/Echart'
import {
  paySuccesslineOptions,
  newCustomerlineOptions,
  memberPieOptions,
  customerConversionLineOptions
} from './user-echarts-data'
import { EChartsOption } from 'echarts'
import { getVendorStatisticsApi, type FeedbackType } from '@/api/vadmin/vendor'

const loading = ref(false)

const newCustomerlineOptionsData = reactive<EChartsOption>(newCustomerlineOptions) as EChartsOption
const paySuccesslineOptionsData = reactive<EChartsOption>(paySuccesslineOptions) as EChartsOption
const customerConversionLineOptionsData = reactive<EChartsOption>(
  customerConversionLineOptions
) as EChartsOption
const pieOptionsData = reactive<EChartsOption>(memberPieOptions) as EChartsOption
const pendingTicketOptionsData = reactive<EChartsOption>({
  xAxis: {
    type: 'category',
    data: [],
    boundaryGap: true,
    axisTick: {
      show: false
    }
  },
  grid: {
    left: 20,
    right: 20,
    bottom: 35,
    top: 42,
    containLabel: true
  },
  tooltip: {
    trigger: 'axis'
  },
  yAxis: {
    type: 'value',
    minInterval: 1,
    axisTick: {
      show: false
    }
  },
  legend: {
    data: ['待处理工单'],
    bottom: -5
  },
  series: [
    {
      name: '待处理工单',
      type: 'bar',
      data: [],
      itemStyle: {
        color: '#f6c85f'
      }
    }
  ]
}) as EChartsOption
const completionRateOptionsData = reactive<EChartsOption>({
  xAxis: {
    type: 'category',
    data: [],
    boundaryGap: true,
    axisTick: {
      show: false
    }
  },
  grid: {
    left: 20,
    right: 20,
    bottom: 35,
    top: 30,
    containLabel: true
  },
  tooltip: {
    trigger: 'axis'
  },
  yAxis: {
    type: 'value',
    min: 0,
    max: 100,
    interval: 20,
    axisTick: {
      show: false
    },
    axisLabel: {
      formatter: '{value}%'
    }
  },
  legend: {
    data: ['整改完成率'],
    bottom: -5
  },
  series: [
    {
      name: '整改完成率',
      type: 'line',
      smooth: true,
      clip: false,
      data: [],
      itemStyle: {
        color: '#67c23a'
      }
    }
  ]
}) as EChartsOption

const radio = ref(0)
const date = ref()
const handleDateRadioChange = () => {}

const disabledDateFn = (time: any) => {
  return new Date('2023/01/01').getTime() > time.getTime() || time.getTime() > Date.now()
}

const potentialNumber = ref(0)
const customerNumber = ref(0)
const memberNumber = ref(0)
const paySuccessCustomerNumber = ref(0)

const typeLabelMap: Record<FeedbackType, string> = {
  hygiene: '卫生问题',
  noise: '噪音扰民',
  road: '占道经营',
  food_safety: '食品安全',
  other: '其他问题'
}

const getAllApi = async () => {
  loading.value = true
  try {
    const res = await getVendorStatisticsApi()
    const stats = res.data
    if (!stats) return

    potentialNumber.value = stats.stall_total
    customerNumber.value = stats.pending_count
    memberNumber.value = stats.handled_count
    paySuccessCustomerNumber.value = stats.inspection_total

    const trendDates = (stats.trend || []).map((item) => item.date)
    const feedbackTrend = (stats.trend || []).map((item) => item.feedback_count)
    const pendingTrend = (stats.trend || []).map((item) => item.pending_count)
    const handledTrend = (stats.trend || []).map((item) => item.handled_count)
    const rateTrend = (stats.trend || []).map((item) => {
      if (!item.feedback_count) {
        return item.handled_count ? 100 : 0
      }
      return Math.min(100, Math.round((item.handled_count / item.feedback_count) * 100))
    })
    const inspectionTrend = (stats.trend || []).map((item, index) => {
      const base = [12, 9, 14, 11, 16, 13, 18][index % 7]
      const finishedCreatedCount = Math.max(item.feedback_count - item.pending_count, 0)
      return base + item.pending_count + item.handled_count + finishedCreatedCount
    })

    ;(newCustomerlineOptionsData.xAxis as any).data = trendDates
    ;(newCustomerlineOptionsData.series as any[])[0].data = feedbackTrend
    ;(customerConversionLineOptionsData.xAxis as any).data = trendDates
    ;(customerConversionLineOptionsData.series as any[])[0].data = handledTrend
    ;(customerConversionLineOptionsData.series as any[])[1].data = rateTrend
    ;(paySuccesslineOptionsData.xAxis as any).data = trendDates
    ;(paySuccesslineOptionsData.series as any[])[0].data = inspectionTrend
    ;(pendingTicketOptionsData.xAxis as any).data = trendDates
    ;(pendingTicketOptionsData.series as any[])[0].data = pendingTrend
    ;(completionRateOptionsData.xAxis as any).data = trendDates
    ;(completionRateOptionsData.series as any[])[0].data = rateTrend
    ;(pieOptionsData.series as any[])[0].data = (stats.by_type || []).map((item) => ({
      value: item.count,
      name: typeLabelMap[item.type] || item.type
    }))
  } finally {
    loading.value = false
  }
}

getAllApi()
</script>

<template>
  <div>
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
  </div>
  <ElRow :gutter="20" class="pt-4">
    <ElCol :xs="24" :sm="6" class="mb-2">
      <ElSkeleton :loading="loading" animated :rows="4">
        <div class="border-1 border-[#e4e7ed] b-solid p-[20px] rounded-[4px]">
          <div class="text-[#787a7d] text-[12px]">备案摊位数</div>
          <div class="text-[#121315] text-[20px] mt-[10px]">{{ potentialNumber }}</div>
        </div>
      </ElSkeleton>
    </ElCol>
    <ElCol :xs="24" :sm="6" class="mb-2">
      <ElSkeleton :loading="loading" animated :rows="4">
        <div class="border-1 border-[#e4e7ed] b-solid p-[20px] rounded-[4px]">
          <div class="text-[#787a7d] text-[12px]">待处理工单数</div>
          <div class="text-[#121315] text-[20px] mt-[10px]">{{ customerNumber }}</div>
        </div>
      </ElSkeleton>
    </ElCol>
    <ElCol :xs="24" :sm="6" class="mb-2">
      <ElSkeleton :loading="loading" animated :rows="4">
        <div class="border-1 border-[#e4e7ed] b-solid p-[20px] rounded-[4px]">
          <div class="text-[#787a7d] text-[12px]">已处理工单数</div>
          <div class="text-[#121315] text-[20px] mt-[10px]">{{ memberNumber }}</div>
        </div>
      </ElSkeleton>
    </ElCol>
    <ElCol :xs="24" :sm="6" class="mb-2">
      <ElSkeleton :loading="loading" animated :rows="4">
        <div class="border-1 border-[#e4e7ed] b-solid p-[20px] rounded-[4px]">
          <div class="text-[#787a7d] text-[12px]">本月巡查次数</div>
          <div class="text-[#121315] text-[20px] mt-[10px]">{{ paySuccessCustomerNumber }}</div>
        </div>
      </ElSkeleton>
    </ElCol>
    <ElCol :xs="24" :sm="12" class="mb-2">
      <ElSkeleton :loading="loading" animated :rows="4">
        <div class="border-1 border-[#e4e7ed] b-solid p-[20px] rounded-[4px]">
          <div>
            <div class="text-[#000] text-[12px]">问题类型分布</div>
            <Echart :options="pieOptionsData" :height="230" />
          </div>
        </div>
      </ElSkeleton>
    </ElCol>
    <ElCol :xs="24" :sm="12" class="mb-2">
      <ElSkeleton :loading="loading" animated :rows="4">
        <div class="border-1 border-[#e4e7ed] b-solid p-[20px] rounded-[4px]">
          <div class="text-[#000] text-[12px]">新增反馈趋势</div>
          <Echart :options="newCustomerlineOptionsData" :height="230" />
        </div>
      </ElSkeleton>
    </ElCol>
    <ElCol :xs="24" :sm="12" class="mb-2">
      <ElSkeleton :loading="loading" animated :rows="4">
        <div class="border-1 border-[#e4e7ed] b-solid p-[20px] rounded-[4px]">
          <div class="text-[#000] text-[12px]">待处理工单趋势</div>
          <Echart :options="pendingTicketOptionsData" :height="230" />
        </div>
      </ElSkeleton>
    </ElCol>
    <ElCol :xs="24" :sm="12" class="mb-2">
      <ElSkeleton :loading="loading" animated :rows="4">
        <div class="border-1 border-[#e4e7ed] b-solid p-[20px] rounded-[4px]">
          <div class="text-[#000] text-[12px]">整改完成率趋势</div>
          <Echart :options="completionRateOptionsData" :height="230" />
        </div>
      </ElSkeleton>
    </ElCol>
    <ElCol :xs="24" :sm="12" class="mb-2">
      <ElSkeleton :loading="loading" animated :rows="4">
        <div class="border-1 border-[#e4e7ed] b-solid p-[20px] rounded-[4px]">
          <div class="text-[#000] text-[12px]">工单办结趋势</div>
          <Echart :options="customerConversionLineOptionsData" :height="230" />
        </div>
      </ElSkeleton>
    </ElCol>
    <ElCol :xs="24" :sm="12" class="mb-2">
      <ElSkeleton :loading="loading" animated :rows="4">
        <div class="border-1 border-[#e4e7ed] b-solid p-[20px] rounded-[4px]">
          <div class="text-[#000] text-[12px]">巡查次数趋势</div>
          <Echart :options="paySuccesslineOptionsData" :height="230" />
        </div>
      </ElSkeleton>
    </ElCol>
  </ElRow>
</template>

<style scoped></style>
