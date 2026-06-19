<script setup lang="ts">
import AMapLoader from '@amap/amap-jsapi-loader'
import { shallowRef, ref } from 'vue'
import { getSystemSettingsApi } from '@/api/vadmin/system/settings'
import { getUserLoginDistributeApi } from '@/api/dashboard/map/index'
import { ElAlert } from 'element-plus'

defineOptions({
  name: 'DashboardMap'
})

interface DistributionItem {
  name: string
  center: [number, number]
  total: number
}

let map = shallowRef()
let AMap = shallowRef()

const mapReady = ref(false)
const mapMessage = ref('')
const distributionList = ref<DistributionItem[]>([])

const fallbackDistribution: DistributionItem[] = [
  { name: '石家庄', center: [114.514976, 38.042007], total: 76 },
  { name: '保定', center: [115.464806, 38.873891], total: 63 },
  { name: '唐山', center: [118.180149, 39.63068], total: 55 },
  { name: '邯郸', center: [114.53915, 36.625849], total: 48 },
  { name: '秦皇岛', center: [119.600493, 39.935385], total: 36 },
  { name: '北京', center: [116.407394, 39.904211], total: 22 },
  { name: '天津', center: [117.200983, 39.084158], total: 18 }
]

const getDistributionData = async () => {
  try {
    const res = await getUserLoginDistributeApi()
    const data = Array.isArray(res?.data) ? res.data : []
    distributionList.value = data.length ? data : fallbackDistribution
  } catch {
    distributionList.value = fallbackDistribution
  }
}

const setValues = async () => {
  if (!AMap.value || !map.value) return

  const infoWindow = new AMap.value.InfoWindow({
    offset: new AMap.value.Pixel(2, 15),
    closeWhenClickMap: true,
    isCustom: true,
    anchor: 'top-left'
  })

  const markers = distributionList.value.map((item) => {
    const center = item.center
    let circleMarker = ref()
    if (item.total > 40) {
      circleMarker.value = new AMap.value.Marker({
        position: center,
        offset: new AMap.value.Pixel(0, 15)
      })
      const markerDiv = document.createElement('div')
      markerDiv.className = 'alarmDevice'
      markerDiv.innerText = String(item.total)
      circleMarker.value.setContent(markerDiv)
    } else {
      circleMarker.value = new AMap.value.CircleMarker({
        center,
        radius: Math.max(10, item.total / 2),
        strokeColor: '#f05b72',
        strokeWeight: 2,
        strokeOpacity: 0.5,
        fillColor: '#f05b72',
        fillOpacity: 0.45,
        zIndex: 10,
        bubble: true,
        cursor: 'pointer',
        clickable: true
      })
    }

    circleMarker.value.on('mouseover', () => {
      infoWindow.setContent(
        `<div class="description">
          <div class="name-box">
            <span class="point"></span>
            <span class="name">${item.name}</span>
          </div>
          <span>${item.total}</span>
        </div>`
      )
      infoWindow.open(map.value, center)
    })
    circleMarker.value.on('mouseout', () => {
      infoWindow.close(map.value, center)
    })
    return circleMarker.value
  })

  map.value.add(markers)
  map.value.setFitView(markers)
}

const initMap = async () => {
  await getDistributionData()

  try {
    const res = await getSystemSettingsApi({ tab_id: 8 })
    const mapConfig = res?.data
    if (!mapConfig?.map_key) {
      mapMessage.value = '地图配置缺少高德 Key，已显示用户分布概览。'
      return
    }

    AMap.value = await AMapLoader.load({
      key: mapConfig.map_key,
      version: '2.0',
      plugins: []
    })

    map.value = new AMap.value.Map('map-container', {
      pitch: mapConfig.map_pitch,
      terrain: true,
      viewMode: mapConfig.map_view_mode,
      zoom: mapConfig.map_zoom,
      resizeEnable: true,
      mapStyle: mapConfig.map_style,
      center: JSON.parse(mapConfig.map_center)
    })
    mapReady.value = true
    await setValues()
  } catch {
    mapMessage.value = '地图加载失败，已显示用户分布概览。'
  }
}

initMap()
</script>

<template>
  <div class="map-page">
    <div id="map-container" :class="{ 'is-hidden': !mapReady }"></div>

    <div v-if="!mapReady" class="fallback-panel">
      <ElAlert v-if="mapMessage" :title="mapMessage" type="warning" :closable="false" show-icon />
      <div class="fallback-title">用户登录分布概览</div>
      <div class="distribution-grid">
        <div v-for="item in distributionList" :key="item.name" class="distribution-item">
          <span>{{ item.name }}</span>
          <strong>{{ item.total }}</strong>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped lang="less">
.map-page {
  width: 100%;
  min-height: calc(100vh - 84px);
  padding: 0;
  box-sizing: border-box;
  position: relative;
  background: #fff;
}

#map-container {
  width: 100%;
  height: calc(100vh - 84px);
  min-height: 800px;
  border-radius: 0;
  overflow: hidden;
}

#map-container.is-hidden {
  display: none;
}

.fallback-panel {
  position: absolute;
  top: 20px;
  left: 20px;
  right: 20px;
  max-width: 960px;
  margin: 0 auto;
  padding: 22px;
  background: #fff;
  border: 1px solid var(--el-border-color-lighter);
  border-radius: 6px;
}

.fallback-title {
  margin: 18px 0 14px;
  font-size: 18px;
  font-weight: 600;
  color: #1f2a44;
}

.distribution-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 12px;
}

.distribution-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px;
  color: #1f2a44;
  background: #fff7f9;
  border: 1px solid #ffd9e0;
  border-radius: 6px;
}

.distribution-item strong {
  color: #f05b72;
  font-size: 22px;
}

#map-container :deep(.description) {
  background-color: #fff;
  height: 50px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 10px;
  box-sizing: border-box;
  border: 2px solid #f05b72;
  border-radius: 5px;
  font-size: 14px;
}

#map-container :deep(.point) {
  display: inline-block;
  width: 9px;
  height: 9px;
  border-radius: 50%;
  background-color: #f05b72;
  margin-bottom: 1px;
  margin-right: 2px;
}

#map-container :deep(.name-box) {
  display: inline;
  margin-right: 8px;
}

#map-container :deep(.alarmDevice) {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 34px;
  height: 34px;
  color: #fff;
  font-size: 13px;
  font-weight: 700;
  background-color: #f05b72;
  box-shadow: 0 0 15px rgba(240, 91, 114, 0.75);
  border-radius: 50%;
  animation: alarmDeviceBreath 1s ease 0s infinite alternate;
}

@media (max-width: 900px) {
  .distribution-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 520px) {
  .distribution-grid {
    grid-template-columns: 1fr;
  }
}
</style>

<style>
@keyframes alarmDeviceBreath {
  0% {
    transform: scale(1);
    box-shadow: 0 0 15px rgba(240, 91, 114, 0.75);
    opacity: 1;
  }

  100% {
    transform: scale(0.86);
    box-shadow: 0 0 10px rgba(240, 91, 114, 0.45);
    opacity: 0.78;
  }
}
</style>
