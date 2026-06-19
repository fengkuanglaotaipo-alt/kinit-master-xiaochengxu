import { EChartsOption } from 'echarts'
import { useI18n } from '@/hooks/web/useI18n'

const { t } = useI18n()

export const newCustomerlineOptions: EChartsOption = {
  xAxis: {
    data: [
      t('analysis.january'),
      t('analysis.february'),
      t('analysis.march'),
      t('analysis.april'),
      t('analysis.may'),
      t('analysis.june'),
      t('analysis.july'),
      t('analysis.august'),
      t('analysis.september'),
      t('analysis.october'),
      t('analysis.november'),
      t('analysis.december')
    ],
    boundaryGap: true,
    axisTick: {
      show: false // 不限制坐标刻度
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
    trigger: 'axis',
    axisPointer: {
      type: 'cross'
    },
    padding: [5, 10]
  },
  yAxis: {
    type: 'value',
    axisTick: {
      show: false // 不限制坐标刻度
    }
  },
  legend: {
    data: ['新增反馈'],
    bottom: -5
  },
  series: [
    {
      name: '新增反馈',
      smooth: false, // true 有弧度 ，false 没弧度（直线）
      symbol: 'circle', // 将小圆点改成实心 不写symbol默认空心
      symbolSize: 8, // 小圆点的大小
      type: 'line',
      data: [18, 22, 35, 28, 31, 42, 39, 24, 33, 45, 29, 34],
      animationDuration: 2800,
      animationEasing: 'quadraticOut',
      itemStyle: {
        color: 'rgba(79,168,249)' // 整体颜色
      },
      lineStyle: {
        width: 1, //设置线条粗细
        opacity: 1
      }
    }
  ]
}

export const memberPieOptions: EChartsOption = {
  tooltip: {
    trigger: 'item',
    formatter: '{a} <br/>{b} : {c} ({d}%)'
  },
  series: [
    {
      name: '问题类型分布',
      type: 'pie',
      radius: '60%',
      center: ['50%', '50%'],
      data: [
        { value: 36, name: '卫生问题' },
        { value: 24, name: '占道经营' },
        { value: 18, name: '噪音扰民' },
        { value: 12, name: '食品安全' },
        { value: 10, name: '其他问题' }
      ]
    }
  ]
}

export const customerConversionLineOptions: EChartsOption = {
  xAxis: {
    data: [
      t('analysis.january'),
      t('analysis.february'),
      t('analysis.march'),
      t('analysis.april'),
      t('analysis.may'),
      t('analysis.june'),
      t('analysis.july'),
      t('analysis.august'),
      t('analysis.september'),
      t('analysis.october'),
      t('analysis.november'),
      t('analysis.december')
    ],
    boundaryGap: true,
    axisTick: {
      show: false // 不限制坐标刻度
    }
  },
  grid: {
    left: 20,
    right: 48,
    bottom: 35,
    top: 42,
    containLabel: true
  },
  tooltip: {
    trigger: 'axis',
    axisPointer: {
      type: 'cross'
    },
    padding: [5, 10]
  },
  yAxis: [
    {
      type: 'value',
      name: '件',
      minInterval: 1,
      axisTick: {
        show: false // 不限制坐标刻度
      }
    },
    {
      type: 'value',
      name: '%',
      min: 0,
      max: 100,
      interval: 20,
      axisTick: {
        show: false
      },
      axisLabel: {
        formatter: '{value}%'
      },
      splitLine: {
        show: false
      }
    }
  ],
  legend: {
    data: ['办结数量', '办结率'],
    bottom: -5
  },
  series: [
    {
      name: '办结数量',
      smooth: false, // true 有弧度 ，false 没弧度（直线）
      symbol: 'circle', // 将小圆点改成实心 不写symbol默认空心
      symbolSize: 8, // 小圆点的大小
      type: 'line',
      yAxisIndex: 0,
      data: [12, 18, 27, 22, 26, 31, 35, 28, 30, 37, 33, 36],
      animationDuration: 2800,
      animationEasing: 'quadraticOut',
      itemStyle: {
        color: 'rgba(110,199,30)' // 整体颜色
      },
      lineStyle: {
        width: 1, //设置线条粗细
        opacity: 1
      }
    },
    {
      name: '办结率',
      smooth: false, // true 有弧度 ，false 没弧度（直线）
      symbol: 'circle', // 将小圆点改成实心 不写symbol默认空心
      symbolSize: 8, // 小圆点的大小
      type: 'line',
      yAxisIndex: 1,
      clip: false,
      data: [68, 72, 76, 74, 78, 81, 85, 83, 84, 88, 86, 90],
      animationDuration: 2800,
      animationEasing: 'quadraticOut',
      itemStyle: {
        color: 'rgba(79,168,249)' // 整体颜色
      },
      lineStyle: {
        width: 1, //设置线条粗细
        opacity: 1
      }
    }
  ]
}

export const paySuccesslineOptions: EChartsOption = {
  xAxis: {
    data: [
      t('analysis.january'),
      t('analysis.february'),
      t('analysis.march'),
      t('analysis.april'),
      t('analysis.may'),
      t('analysis.june'),
      t('analysis.july'),
      t('analysis.august'),
      t('analysis.september'),
      t('analysis.october'),
      t('analysis.november'),
      t('analysis.december')
    ],
    boundaryGap: true,
    axisTick: {
      show: false // 不限制坐标刻度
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
    trigger: 'axis',
    axisPointer: {
      type: 'cross'
    },
    padding: [5, 10]
  },
  yAxis: {
    type: 'value',
    axisTick: {
      show: false // 不限制坐标刻度
    }
  },
  legend: {
    data: ['巡查次数'],
    bottom: -5
  },
  series: [
    {
      name: '巡查次数',
      smooth: false, // true 有弧度 ，false 没弧度（直线）
      symbol: 'circle', // 将小圆点改成实心 不写symbol默认空心
      symbolSize: 8, // 小圆点的大小
      type: 'line',
      data: [42, 48, 55, 51, 57, 64, 68, 59, 63, 72, 66, 70],
      animationDuration: 2800,
      animationEasing: 'quadraticOut',
      itemStyle: {
        color: 'rgba(79,168,249)' // 整体颜色
      },
      lineStyle: {
        width: 1, //设置线条粗细
        opacity: 1
      }
    }
  ]
}
