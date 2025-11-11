<template>
  <div class="map-container">
    <div ref="mapContainer" class="map"></div>

    <!-- 地图控制面板 -->
    <div v-if="showControls" class="map-controls">
      <el-button
        v-if="currentLocation"
        type="primary"
        size="small"
        @click="centerToCurrentLocation"
        :icon="Location"
      >
        定位
      </el-button>
      <el-button
        v-if="markers.length > 1"
        type="primary"
        size="small"
        @click="fitView"
      >
        显示全部
      </el-button>
    </div>

    <!-- 景点列表侧边栏 -->
    <div v-if="showSidebar && markers.length > 0" class="marker-list">
      <div class="marker-list-header">
        <h4>景点列表</h4>
        <el-button text @click="showSidebar = false">
          <el-icon><Close /></el-icon>
        </el-button>
      </div>
      <div class="marker-list-content">
        <div
          v-for="(marker, index) in markers"
          :key="index"
          class="marker-item"
          @click="focusMarker(index)"
        >
          <div class="marker-icon">{{ index + 1 }}</div>
          <div class="marker-info">
            <div class="marker-name">{{ marker.name }}</div>
            <div class="marker-address">{{ marker.address || marker.location }}</div>
          </div>
          <el-button
            type="primary"
            size="small"
            @click.stop="navigateTo(marker)"
          >
            导航
          </el-button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted, watch } from 'vue'
import AMapLoader from '@amap/amap-jsapi-loader'
import { ElMessage } from 'element-plus'
import { Location, Close } from '@element-plus/icons-vue'

interface MapMarker {
  name: string
  location: string
  address?: string
  longitude?: number
  latitude?: number
}

interface Props {
  markers?: MapMarker[]
  center?: [number, number] // [lng, lat]
  zoom?: number
  showControls?: boolean
}

const props = withDefaults(defineProps<Props>(), {
  markers: () => [],
  center: () => [116.397428, 39.90923], // 默认北京
  zoom: 13,
  showControls: true,
})

const mapContainer = ref<HTMLDivElement>()
const map = ref<any>(null)
const amap = ref<any>(null)
const mapMarkers = ref<any[]>([])
const currentLocation = ref<[number, number] | null>(null)
const showSidebar = ref(true)

// 高德地图 API Key（需要在高德开放平台申请）
const AMAP_KEY = import.meta.env.VITE_AMAP_KEY || 'your-amap-api-key'
const AMAP_SECRET = import.meta.env.VITE_AMAP_SECRET || ''

// 初始化地图
const initMap = async () => {
  try {
    // 加载高德地图 API
    amap.value = await AMapLoader.load({
      key: AMAP_KEY,
      version: '2.0',
      plugins: ['AMap.Geocoder', 'AMap.Geolocation', 'AMap.Marker', 'AMap.InfoWindow'],
    })

    // 创建地图实例
    map.value = new amap.value.Map(mapContainer.value, {
      zoom: props.zoom,
      center: props.center,
      mapStyle: 'amap://styles/normal',
      viewMode: '3D',
    })

    // 获取当前位置
    getCurrentLocation()

    // 添加标记
    if (props.markers.length > 0) {
      addMarkers(props.markers)
    }
  } catch (error) {
    console.error('地图加载失败:', error)
    ElMessage.error('地图加载失败，请检查网络连接')
  }
}

// 获取当前位置
const getCurrentLocation = () => {
  const geolocation = new amap.value.Geolocation({
    enableHighAccuracy: true,
    timeout: 10000,
  })

  geolocation.getCurrentPosition((status: string, result: any) => {
    if (status === 'complete') {
      currentLocation.value = [result.position.lng, result.position.lat]
    }
  })
}

// 定位到当前位置
const centerToCurrentLocation = () => {
  if (currentLocation.value) {
    map.value.setCenter(currentLocation.value)
    map.value.setZoom(15)
  } else {
    ElMessage.warning('无法获取当前位置')
  }
}

// 添加标记
const addMarkers = async (markers: MapMarker[]) => {
  console.log('🗺️ 开始添加标记，总数:', markers.length, markers)

  // 清除旧标记
  mapMarkers.value.forEach(marker => marker.setMap(null))
  mapMarkers.value = []

  if (!amap.value || !map.value) {
    console.error('❌ 地图未初始化，无法添加标记')
    return
  }

  const geocoder = new amap.value.Geocoder()
  console.log('✅ Geocoder 已创建')

  for (let i = 0; i < markers.length; i++) {
    const markerData = markers[i]
    let position: [number, number] | null = null

    // 如果有经纬度，直接使用
    if (markerData.longitude && markerData.latitude) {
      position = [markerData.longitude, markerData.latitude]
      console.log(`使用提供的坐标: ${markerData.name}`, position)
      createMarker(position, markerData, i)
    } else {
      // 否则通过地址解析获取经纬度
      try {
        const geocodeResult = await new Promise<[number, number] | null>((resolve, reject) => {
          const searchAddress = markerData.address || markerData.location
          console.log(`正在解析地址: ${markerData.name} - ${searchAddress}`)

          // 设置5秒超时
          const timeout = setTimeout(() => {
            console.warn(`地址解析超时: ${markerData.name}`)
            resolve(null)
          }, 5000)

          geocoder.getLocation(
            searchAddress,
            (status: string, result: any) => {
              clearTimeout(timeout)
              console.log(`地址解析回调: ${markerData.name} - status: ${status}`, result)

              if (status === 'complete' && result.info === 'OK' && result.geocodes.length > 0) {
                const location = result.geocodes[0].location
                const coords: [number, number] = [location.lng, location.lat]
                console.log(`✅ 地址解析成功: ${markerData.name}`, coords)
                resolve(coords)
              } else {
                console.warn(`❌ 地址解析失败: ${markerData.name} - status: ${status}, info: ${result.info}`)
                resolve(null)
              }
            }
          )
        })

        if (geocodeResult) {
          position = geocodeResult
          console.log(`📍 准备创建标记: ${markerData.name} at`, position)
          createMarker(position, markerData, i)
        } else {
          // 地理编码失败，使用地图中心点作为默认位置
          const mapCenter = map.value.getCenter()
          position = [mapCenter.lng, mapCenter.lat]
          console.log(`🎯 使用地图中心点作为默认位置: ${markerData.name}`, position)
          createMarker(position, markerData, i)
        }
      } catch (error) {
        console.error(`💥 标记创建失败: ${markerData.name}`, error)
        // 出错时也使用地图中心点
        const mapCenter = map.value.getCenter()
        position = [mapCenter.lng, mapCenter.lat]
        console.log(`🎯 错误恢复-使用地图中心点: ${markerData.name}`, position)
        createMarker(position, markerData, i)
      }
    }
  }

  // 自动调整视野以显示所有标记
  console.log(`✅ 标记添加完成，成功创建 ${mapMarkers.value.length} 个标记`)
  if (mapMarkers.value.length > 0) {
    fitView()
  } else {
    console.warn('⚠️ 没有成功创建任何标记')
  }
}

// 创建单个标记
const createMarker = (position: [number, number], data: MapMarker, index: number) => {
  try {
    console.log(`🔨 开始创建标记: ${data.name}, 索引: ${index}, 位置:`, position)

    const marker = new amap.value.Marker({
      position,
      title: data.name,
      label: {
        content: `<div class="marker-label">${index + 1}</div>`,
        direction: 'top',
      },
      extData: {
        ...data,
        position: position, // 保存坐标信息
        index: index,
      },
    })

    // 创建信息窗体
    const infoWindow = new amap.value.InfoWindow({
      content: `
        <div class="info-window">
          <h4>${data.name}</h4>
          <p>${data.address || data.location}</p>
          <button class="nav-button" onclick="window.navigateToMarker(${index})">
            开始导航
          </button>
        </div>
      `,
      offset: new amap.value.Pixel(0, -30),
    })

    // 点击标记显示信息窗体
    marker.on('click', () => {
      infoWindow.open(map.value, position)
    })

    marker.setMap(map.value)
    mapMarkers.value.push(marker)

    console.log(`✅ 标记创建成功: ${data.name} at [${position[0]}, ${position[1]}], 当前总数: ${mapMarkers.value.length}`)
  } catch (error) {
    console.error(`❌ 创建标记时发生错误: ${data.name}`, error)
  }
}

// 聚焦到某个标记
const focusMarker = (index: number) => {
  if (mapMarkers.value[index]) {
    const position = mapMarkers.value[index].getPosition()
    map.value.setCenter([position.lng, position.lat])
    map.value.setZoom(16)

    // 触发点击事件显示信息窗体
    mapMarkers.value[index].emit('click')
  }
}

// 自动调整视野
const fitView = () => {
  if (mapMarkers.value.length > 0) {
    map.value.setFitView(mapMarkers.value, false, [100, 100, 100, 100])
  }
}

// 导航到指定位置
const navigateTo = (marker: MapMarker, index?: number) => {
  console.log('导航请求:', marker)
  console.log('当前地图标记数量:', mapMarkers.value.length)

  let lng: number | undefined
  let lat: number | undefined

  // 方法1: 如果提供了索引，直接从 mapMarkers 获取
  if (typeof index === 'number' && mapMarkers.value[index]) {
    const position = mapMarkers.value[index].getPosition()
    lng = position.lng
    lat = position.lat
    console.log(`方法1成功 - 通过索引 ${index} 获取坐标:`, [lng, lat])
  }

  // 方法2: 通过名称查找
  if (lng === undefined || lat === undefined) {
    const targetMarker = mapMarkers.value.find(m => {
      const extData = m.getExtData()
      return extData.name === marker.name
    })

    if (targetMarker) {
      const position = targetMarker.getPosition()
      lng = position.lng
      lat = position.lat
      console.log(`方法2成功 - 通过名称查找获取坐标:`, [lng, lat])
    } else {
      console.log('方法2失败 - 未找到匹配的标记，尝试查看 extData...')
      // 打印所有标记的名称用于调试
      mapMarkers.value.forEach((m, i) => {
        const extData = m.getExtData()
        console.log(`  标记 ${i}: ${extData.name}`)
      })
    }
  }

  // 方法3: 通过名称模糊匹配（包含关系）
  if (lng === undefined || lat === undefined) {
    const targetMarker = mapMarkers.value.find(m => {
      const extData = m.getExtData()
      return extData.name.includes(marker.name) || marker.name.includes(extData.name)
    })

    if (targetMarker) {
      const position = targetMarker.getPosition()
      lng = position.lng
      lat = position.lat
      console.log(`方法3成功 - 通过模糊匹配获取坐标:`, [lng, lat])
    }
  }

  // 方法4: 使用提供的经纬度
  if (lng === undefined || lat === undefined) {
    if (marker.longitude && marker.latitude) {
      lng = marker.longitude
      lat = marker.latitude
      console.log(`方法4成功 - 使用提供的坐标:`, [lng, lat])
    }
  }

  // 方法5: 如果还是没有，使用第一个标记的位置（最后的后备方案）
  if ((lng === undefined || lat === undefined) && mapMarkers.value.length > 0) {
    const position = mapMarkers.value[0].getPosition()
    lng = position.lng
    lat = position.lat
    console.log(`方法5成功 - 使用第一个标记的坐标作为后备:`, [lng, lat])
    ElMessage.warning(`无法精确定位"${marker.name}"，将导航到附近区域`)
  }

  // 如果所有方法都失败
  if (lng === undefined || lat === undefined) {
    console.error('所有方法都失败，无法获取坐标信息:', marker)
    console.error('mapMarkers 内容:', mapMarkers.value)
    ElMessage.error('无法获取目标位置坐标，请稍后重试')
    return
  }

  console.log(`✅ 准备导航到: ${marker.name} [经度: ${lng}, 纬度: ${lat}]`)

  // 判断是否在移动设备上
  const isMobile = /Android|webOS|iPhone|iPad|iPod|BlackBerry|IEMobile|Opera Mini/i.test(
    navigator.userAgent
  )

  try {
    if (isMobile) {
      // 移动设备：尝试调起高德地图 APP
      const amapUrl = `amapuri://route/plan/?dlat=${lat}&dlon=${lng}&dname=${encodeURIComponent(
        marker.name
      )}&dev=0&t=0`

      console.log('📱 尝试打开高德地图 APP:', amapUrl)
      console.log(`   目标坐标: 经度=${lng}, 纬度=${lat}`)
      window.location.href = amapUrl

      // 如果 APP 未安装，2秒后跳转到 Web 版
      setTimeout(() => {
        const webUrl = `https://uri.amap.com/navigation?to=${lng},${lat},${encodeURIComponent(
          marker.name
        )}&mode=car&policy=1&src=myapp&coordinate=gaode&callnative=1`
        console.log('🌐 打开 Web 版地图:', webUrl)
        window.open(webUrl)
      }, 2000)
    } else {
      // PC 端：打开 Web 版地图
      const webUrl = `https://uri.amap.com/navigation?to=${lng},${lat},${encodeURIComponent(
        marker.name
      )}&mode=car&policy=1&src=myapp&coordinate=gaode&callnative=0`
      console.log('🌐 打开 Web 版地图:', webUrl)
      console.log(`   完整URL: ${webUrl}`)
      console.log(`   目标坐标: 经度=${lng}, 纬度=${lat}`)
      window.open(webUrl, '_blank')
      ElMessage.success(`正在打开导航到：${marker.name}`)
    }
  } catch (error) {
    console.error('导航失败:', error)
    ElMessage.error('导航功能出错，请稍后重试')
  }
}

// 暴露导航方法给全局使用
;(window as any).navigateToMarker = (index: number) => {
  console.log('全局导航方法被调用, index:', index)
  if (props.markers[index]) {
    navigateTo(props.markers[index], index)
  } else {
    console.error('标记索引无效:', index)
  }
}

// 监听标记变化
watch(
  () => props.markers,
  (newMarkers) => {
    if (map.value && newMarkers.length > 0) {
      addMarkers(newMarkers)
    }
  },
  { deep: true }
)

onMounted(() => {
  initMap()
})

onUnmounted(() => {
  map.value?.destroy()
})
</script>

<style scoped>
.map-container {
  position: relative;
  width: 100%;
  height: 100%;
  min-height: 400px;
}

.map {
  width: 100%;
  height: 100%;
}

.map-controls {
  position: absolute;
  top: 10px;
  right: 10px;
  z-index: 1000;
  display: flex;
  gap: 10px;
}

.marker-list {
  position: absolute;
  left: 10px;
  top: 10px;
  bottom: 10px;
  width: 300px;
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.15);
  z-index: 1000;
  display: flex;
  flex-direction: column;
}

.marker-list-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 15px;
  border-bottom: 1px solid #eee;
}

.marker-list-header h4 {
  margin: 0;
}

.marker-list-content {
  flex: 1;
  overflow-y: auto;
  padding: 10px;
}

.marker-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 12px;
  margin-bottom: 8px;
  background: #f5f7fa;
  border-radius: 6px;
  cursor: pointer;
  transition: all 0.3s;
}

.marker-item:hover {
  background: #e6f7ff;
  transform: translateX(5px);
}

.marker-icon {
  width: 30px;
  height: 30px;
  background: #409eff;
  color: white;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: bold;
  flex-shrink: 0;
}

.marker-info {
  flex: 1;
  min-width: 0;
}

.marker-name {
  font-weight: 500;
  color: #303133;
  margin-bottom: 4px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.marker-address {
  font-size: 12px;
  color: #909399;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

/* 信息窗体样式 */
:deep(.info-window) {
  padding: 10px;
  min-width: 200px;
}

:deep(.info-window h4) {
  margin: 0 0 8px 0;
  color: #303133;
}

:deep(.info-window p) {
  margin: 0 0 10px 0;
  color: #606266;
  font-size: 14px;
}

:deep(.nav-button) {
  width: 100%;
  padding: 8px 16px;
  background: #409eff;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 14px;
}

:deep(.nav-button:hover) {
  background: #66b1ff;
}

/* 标记标签样式 */
:deep(.marker-label) {
  width: 26px;
  height: 26px;
  background: #409eff;
  color: white;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: bold;
  font-size: 14px;
  border: 2px solid white;
  box-shadow: 0 2px 6px rgba(0, 0, 0, 0.3);
}

@media (max-width: 768px) {
  .marker-list {
    width: calc(100% - 20px);
    bottom: auto;
    max-height: 40%;
  }

  .map-controls {
    top: auto;
    bottom: 10px;
  }
}
</style>
