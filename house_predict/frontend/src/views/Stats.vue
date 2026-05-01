<template>
  <div class="stats-page">
    <el-row :gutter="20">
      <el-col :xs="24" :lg="12" v-for="stat in statsList" :key="stat.id">
        <el-card class="stat-card">
          <div v-if="stat.loading" class="loading-placeholder">
            <el-icon class="is-loading" :size="30"><Loading /></el-icon>
            <span>加载中...</span>
          </div>
          <ChartPanel v-else-if="stat.chartData" :chartData="stat.chartData" height="350px" />
          <el-empty v-else description="暂无数据" />
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api from '@/api'
import { Loading } from '@element-plus/icons-vue'
import ChartPanel from '@/components/ChartPanel.vue'

// 统计图表配置
const statConfigs = [
  { id: 'price_dist', title: '价格分布直方图', type: 'bar' },
  { id: 'region_rank', title: '地区价格排行', type: 'bar' },
  { id: 'size_price', title: '面积-价格关系图', type: 'scatter' },
  { id: 'year_trend', title: '年均价趋势', type: 'line' }
]

const statsList = ref(statConfigs.map(config => ({
  ...config,
  loading: true,
  chartData: null
})))

// 将后端数据转换为图表配置
const transformChartData = (data, config) => {
  if (!data) return null

  switch (config.id) {
    case 'price_dist':
      return {
        id: config.id,
        title: data.title || config.title,
        type: 'bar',
        data: {
          xAxis: data.bins || [],
          yAxis: data.counts || [],
          yAxisName: '房源数量'
        }
      }
    case 'region_rank':
      return {
        id: config.id,
        title: data.title || config.title,
        type: 'bar',
        data: {
          xAxis: data.regions || [],
          yAxis: data.unit_prices || [],
          yAxisName: '平均单价(元/平)',
          rotate: 45
        }
      }
    case 'size_price':
      return {
        id: config.id,
        title: data.title || config.title,
        type: 'scatter',
        data: {
          data: (data.points || []).map(p => [p.area, p.total_price]),
          xAxisName: '面积(平方米)',
          yAxisName: '总价(万元)'
        }
      }
    case 'year_trend':
      return {
        id: config.id,
        title: data.title || config.title,
        type: 'line',
        data: {
          xAxis: (data.years || []).map(String),
          yAxis: data.unit_prices || [],
          yAxisName: '平均单价(元/平)'
        }
      }
    default:
      return null
  }
}

// 获取单个统计数据
const fetchStat = async (config, index) => {
  try {
    const res = await api.get('/stats', { params: { type: config.id } })

    let data = null
    // 适配多种响应格式
    if (res.code === 200 && res.data) {
      data = res.data
    } else if (res.data) {
      data = res.data
    } else {
      data = res
    }

    statsList.value[index].chartData = transformChartData(data, config)
  } catch (error) {
    console.error(`获取${config.title}失败:`, error)
  } finally {
    statsList.value[index].loading = false
  }
}

// 获取所有统计数据
const fetchAllStats = async () => {
  const promises = statConfigs.map((config, index) => fetchStat(config, index))
  await Promise.all(promises)
}

onMounted(() => {
  fetchAllStats()
})
</script>

<style scoped>
.stats-page {
  width: 100%;
}

.el-col {
  margin-bottom: 20px;
}

.stat-card {
  height: 100%;
  min-height: 432px;
}

.loading-placeholder {
  height: 350px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  color: #909399;
  gap: 10px;
}

.is-loading {
  animation: rotating 2s linear infinite;
}

@keyframes rotating {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}
</style>
