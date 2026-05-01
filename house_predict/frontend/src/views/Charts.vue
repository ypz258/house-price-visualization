<template>
  <div class="charts-page">
    <el-row :gutter="20" v-if="!loading && charts.length > 0">
      <el-col :xs="24" :lg="12" v-for="chart in charts" :key="chart.id">
        <ChartPanel :chartData="chart" height="350px" />
      </el-col>
    </el-row>

    <el-card v-if="loading" class="loading-card">
      <div class="loading-content">
        <el-icon class="is-loading" :size="40"><Loading /></el-icon>
        <p>加载图表数据中...</p>
      </div>
    </el-card>

    <el-card v-if="!loading && charts.length === 0" class="empty-card">
      <el-empty description="暂无图表数据" />
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { getCharts } from '@/api'
import { Loading } from '@element-plus/icons-vue'
import ChartPanel from '@/components/ChartPanel.vue'

const charts = ref([])
const loading = ref(false)

// 获取图表数据
const fetchCharts = async () => {
  loading.value = true
  try {
    const res = await getCharts()
    let rawCharts = []
    // 适配多种响应格式
    if (res.code === 200 && res.data) {
      rawCharts = res.data || []
    } else if (res.charts) {
      rawCharts = res.charts || []
    } else if (Array.isArray(res)) {
      rawCharts = res
    }

    // Only transform legacy chart types (bar, horizontalBar, line, histogram)
    const legacyTypes = ['bar', 'horizontalBar', 'line', 'histogram']
    charts.value = rawCharts.map(chart => {
      if (legacyTypes.includes(chart.type)) {
        const data = chart.data || {}
        if (data.series && data.series[0] && data.series[0].data) {
          return {
            ...chart,
            data: {
              ...data,
              yAxis: data.series[0].data,
              values: data.series[0].data
            }
          }
        }
      }
      return chart
    })
  } catch (error) {
    console.error('获取图表数据失败:', error)
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  fetchCharts()
})
</script>

<style scoped>
.charts-page {
  width: 100%;
}

.el-col {
  margin-bottom: 20px;
}

.loading-card, .empty-card {
  margin-top: 20px;
}

.loading-content {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 40px;
  color: #909399;
}

.loading-content p {
  margin-top: 15px;
  font-size: 14px;
}

.is-loading {
  animation: rotating 2s linear infinite;
}

@keyframes rotating {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}
</style>
