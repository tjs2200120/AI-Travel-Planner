<template>
  <div class="debug-container">
    <el-card>
      <template #header>
        <h2>AI生成行程 - 诊断页面</h2>
      </template>

      <el-space direction="vertical" style="width: 100%" :size="20">
        <!-- 测试1: 检查后端连接 -->
        <el-card>
          <template #header>
            <h3>测试1: 检查后端API连接</h3>
          </template>
          <el-button @click="testBackendConnection" :loading="test1Loading">
            测试连接
          </el-button>
          <div v-if="test1Result" class="result" :class="test1Result.success ? 'success' : 'error'">
            <pre>{{ test1Result.message }}</pre>
          </div>
        </el-card>

        <!-- 测试2: 生成行程（带详细日志） -->
        <el-card>
          <template #header>
            <h3>测试2: 生成行程（带详细日志）</h3>
          </template>

          <el-form :model="testForm" label-width="120px">
            <el-form-item label="目的地">
              <el-input v-model="testForm.destination" placeholder="例如: 杭州" />
            </el-form-item>
            <el-form-item label="开始日期">
              <el-date-picker v-model="testForm.start_date" type="date" value-format="YYYY-MM-DD" />
            </el-form-item>
            <el-form-item label="结束日期">
              <el-date-picker v-model="testForm.end_date" type="date" value-format="YYYY-MM-DD" />
            </el-form-item>
            <el-form-item label="人数">
              <el-input-number v-model="testForm.traveler_count" :min="1" />
            </el-form-item>
            <el-form-item label="预算">
              <el-input-number v-model="testForm.budget" :min="0" :step="100" />
            </el-form-item>
          </el-form>

          <el-button type="primary" @click="testGenerateTrip" :loading="test2Loading">
            生成行程（测试）
          </el-button>

          <div v-if="test2Logs.length > 0" class="logs">
            <h4>详细日志:</h4>
            <div v-for="(log, index) in test2Logs" :key="index" class="log-item" :class="log.type">
              <span class="log-time">{{ log.time }}</span>
              <span class="log-message">{{ log.message }}</span>
            </div>
          </div>

          <div v-if="test2Result" class="result" :class="test2Result.success ? 'success' : 'error'">
            <h4>结果:</h4>
            <pre>{{ test2Result.message }}</pre>
          </div>
        </el-card>

        <!-- 网络信息 -->
        <el-card>
          <template #header>
            <h3>浏览器网络信息</h3>
          </template>
          <p>请打开浏览器开发者工具 (F12) → Network 标签页</p>
          <p>然后点击上面的"生成行程（测试）"按钮</p>
          <p>查看 <code>/api/trips/generate</code> 请求的详细信息</p>
        </el-card>
      </el-space>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive } from 'vue'
import axios from 'axios'
import { ElMessage } from 'element-plus'

const test1Loading = ref(false)
const test1Result = ref<any>(null)

const test2Loading = ref(false)
const test2Result = ref<any>(null)
const test2Logs = ref<Array<{time: string, type: string, message: string}>>([])

const testForm = reactive({
  destination: '杭州',
  start_date: '2025-11-15',
  end_date: '2025-11-17',
  traveler_count: 2,
  budget: 3000
})

const addLog = (type: string, message: string) => {
  const now = new Date()
  const time = `${now.getHours()}:${now.getMinutes()}:${now.getSeconds()}.${now.getMilliseconds()}`
  test2Logs.value.push({ time, type, message })
}

// 测试1: 检查后端连接
const testBackendConnection = async () => {
  test1Loading.value = true
  test1Result.value = null

  try {
    const response = await axios.get('/api/trips/', {
      headers: {
        'Authorization': `Bearer ${localStorage.getItem('access_token')}`
      }
    })

    test1Result.value = {
      success: true,
      message: `✅ 连接成功!\n状态码: ${response.status}\n数据: ${JSON.stringify(response.data, null, 2)}`
    }
  } catch (error: any) {
    test1Result.value = {
      success: false,
      message: `❌ 连接失败!\n错误: ${error.message}\n状态码: ${error.response?.status}\n响应: ${JSON.stringify(error.response?.data, null, 2)}`
    }
  } finally {
    test1Loading.value = false
  }
}

// 测试2: 生成行程
const testGenerateTrip = async () => {
  test2Loading.value = true
  test2Result.value = null
  test2Logs.value = []

  try {
    addLog('info', '开始准备请求数据...')

    const requestData = {
      destination: testForm.destination,
      start_date: testForm.start_date,
      end_date: testForm.end_date,
      traveler_count: testForm.traveler_count,
      budget: testForm.budget,
      preferences: {
        interests: ['美食'],
        travel_style: '休闲',
        accommodation_type: 'comfort'
      }
    }

    addLog('info', `请求数据: ${JSON.stringify(requestData, null, 2)}`)
    addLog('info', '发送请求到 /api/trips/generate...')
    addLog('info', '请耐心等待，AI生成通常需要30-60秒...')

    const startTime = Date.now()

    const response = await axios.post('/api/trips/generate', requestData, {
      headers: {
        'Authorization': `Bearer ${localStorage.getItem('access_token')}`,
        'Content-Type': 'application/json'
      },
      timeout: 120000
    })

    const endTime = Date.now()
    const duration = ((endTime - startTime) / 1000).toFixed(2)

    addLog('success', `✅ 请求成功! 耗时: ${duration}秒`)
    addLog('success', `状态码: ${response.status}`)
    addLog('success', `行程ID: ${response.data.id}`)

    test2Result.value = {
      success: true,
      message: `✅ 生成成功!\n耗时: ${duration}秒\n行程ID: ${response.data.id}\n目的地: ${response.data.destination}\n标题: ${response.data.title}`
    }

    ElMessage.success(`行程生成成功! 耗时${duration}秒`)

  } catch (error: any) {
    const endTime = Date.now()

    addLog('error', `❌ 请求失败!`)
    addLog('error', `错误类型: ${error.name}`)
    addLog('error', `错误信息: ${error.message}`)

    if (error.code) {
      addLog('error', `错误代码: ${error.code}`)
    }

    if (error.response) {
      addLog('error', `响应状态码: ${error.response.status}`)
      addLog('error', `响应数据: ${JSON.stringify(error.response.data, null, 2)}`)
    } else if (error.request) {
      addLog('error', '没有收到响应 - 可能是网络问题或超时')
      addLog('error', `请求对象: ${JSON.stringify({
        url: error.request.url,
        method: error.request.method,
        headers: error.request.headers
      }, null, 2)}`)
    }

    test2Result.value = {
      success: false,
      message: `❌ 生成失败!\n${error.message}`
    }

    ElMessage.error(`请求失败: ${error.message}`)
  } finally {
    test2Loading.value = false
  }
}
</script>

<style scoped>
.debug-container {
  padding: 20px;
  max-width: 1200px;
  margin: 0 auto;
}

.result {
  margin-top: 15px;
  padding: 15px;
  border-radius: 4px;
  font-family: monospace;
}

.result.success {
  background-color: #f0f9ff;
  border: 1px solid #67c23a;
}

.result.error {
  background-color: #fef0f0;
  border: 1px solid #f56c6c;
}

.logs {
  margin-top: 15px;
  padding: 15px;
  background-color: #1e1e1e;
  border-radius: 4px;
  max-height: 400px;
  overflow-y: auto;
}

.log-item {
  font-family: monospace;
  font-size: 12px;
  padding: 4px 0;
  color: #fff;
}

.log-item.info {
  color: #61afef;
}

.log-item.success {
  color: #98c379;
}

.log-item.error {
  color: #e06c75;
}

.log-time {
  color: #5c6370;
  margin-right: 10px;
}

pre {
  white-space: pre-wrap;
  word-wrap: break-word;
}
</style>
