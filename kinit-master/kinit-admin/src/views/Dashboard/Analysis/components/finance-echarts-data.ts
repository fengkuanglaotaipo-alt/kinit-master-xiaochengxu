import { EChartsOption } from 'echarts'
import { useI18n } from '@/hooks/web/useI18n'

const { t } = useI18n()

export const line2Options: EChartsOption = {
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
    boundaryGap: false,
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
    data: ['巡查次数', '整改完成数'],
    bottom: -5
  },
  series: [
    {
      name: '巡查次数',
      smooth: false, // true 有弧度 ，false 没弧度（直线）
      symbol: 'circle', // 将小圆点改成实心 不写symbol默认空心
      symbolSize: 8, // 小圆点的大小
      type: 'line',
      data: [45, 52, 48, 61, 58, 66, 72, 69, 75, 82, 78, 86],
      animationDuration: 2800,
      animationEasing: 'quadraticOut',
      itemStyle: {
        color: 'rgba(110,199,30)' // 整体颜色
      },
      lineStyle: {
        width: 1, //设置线条粗细
        opacity: 1
      },
      areaStyle: {
        color: 'rgba(110,199,30, 0.2)' // 区域填充颜色
      }
    },
    {
      name: '整改完成数',
      smooth: false, // true 有弧度 ，false 没弧度（直线）
      symbol: 'circle', // 将小圆点改成实心 不写symbol默认空心
      symbolSize: 8, // 小圆点的大小
      type: 'line',
      data: [31, 38, 35, 45, 43, 51, 56, 54, 61, 68, 64, 72],
      animationDuration: 2800,
      animationEasing: 'quadraticOut',
      itemStyle: {
        color: 'rgba(79,168,249)' // 整体颜色
      },
      lineStyle: {
        width: 1, //设置线条粗细
        opacity: 1
      },
      areaStyle: {
        color: 'rgba(79,168,249, 0.2)' // 区域填充颜色
      }
    }
  ]
}

export const lineOptions: EChartsOption = {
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
    boundaryGap: false,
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
    data: ['卫生问题', '占道经营', '噪音扰民', '食品安全', '证照信息', '其他问题'],
    bottom: -5
  },
  series: [
    {
      name: '卫生问题',
      smooth: false, // true 有弧度 ，false 没弧度（直线）
      type: 'line',
      data: [18, 21, 19, 25, 22, 28, 26, 24, 30, 32, 29, 31],
      animationDuration: 2800,
      animationEasing: 'quadraticOut'
    },
    {
      name: '占道经营',
      smooth: false, // true 有弧度 ，false 没弧度（直线）
      type: 'line',
      data: [12, 16, 15, 18, 17, 20, 22, 19, 21, 24, 22, 23]
    },
    {
      name: '噪音扰民',
      smooth: false, // true 有弧度 ，false 没弧度（直线）
      type: 'line',
      data: [8, 9, 11, 10, 12, 14, 13, 12, 15, 16, 14, 15]
    },
    {
      name: '食品安全',
      smooth: false, // true 有弧度 ，false 没弧度（直线）
      type: 'line',
      data: [5, 6, 7, 6, 8, 9, 10, 8, 9, 11, 10, 12]
    },
    {
      name: '证照信息',
      smooth: false, // true 有弧度 ，false 没弧度（直线）
      type: 'line',
      data: [4, 5, 4, 6, 5, 7, 8, 7, 8, 9, 8, 9]
    },
    {
      name: '其他问题',
      smooth: false, // true 有弧度 ，false 没弧度（直线）
      type: 'line',
      data: [6, 7, 8, 7, 9, 10, 9, 8, 11, 12, 10, 11]
    }
  ]
}

export const pieOptions: EChartsOption = {
  tooltip: {
    trigger: 'item',
    formatter: '{a} <br/>{b} : {c} ({d}%)'
  },
  series: [
    {
      name: '问题来源',
      type: 'pie',
      radius: '55%',
      center: ['50%', '40%'],
      data: [
        { value: 46, name: '群众反馈' },
        { value: 28, name: '日常巡查' },
        { value: 16, name: '专项检查' },
        { value: 10, name: '热线转办' }
      ]
    }
  ]
}
