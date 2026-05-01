<template>
  <el-card class="chart-card">
    <template #header>
      <div class="card-header">
        <span>{{ chartData.title }}</span>
      </div>
    </template>
    <div class="chart-panel" ref="chartRef"></div>
  </el-card>
</template>

<script setup>
import { ref, onMounted, onUnmounted, watch, computed } from 'vue'
import * as echarts from 'echarts'

const props = defineProps({
  chartData: {
    type: Object,
    required: true,
    // chartData format: { id, title, type, data }
    // type: 'bar', 'line', 'scatter', 'pie'
    // data: { xAxis, yAxis, series, labels, values } depends on chart type
  },
  height: {
    type: String,
    default: '350px'
  }
})

const chartRef = ref(null)
let chartInstance = null

// Generate ECharts option based on chartData
const chartOption = computed(() => {
  const { type, data } = props.chartData

  if (!data) return {}

  const baseOption = {
    tooltip: {
      trigger: ['scatter', 'scatterWithLine', 'boxplot', 'pie', 'radar', 'treemap', 'funnel', 'sunburst', 'gauge'].includes(type) ? 'item' : 'axis'
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '3%',
      containLabel: true
    }
  }

  switch (type) {
    case 'bar':
      return {
        ...baseOption,
        xAxis: {
          type: 'category',
          data: data.xAxis || data.labels || [],
          axisLabel: {
            rotate: data.rotate || 0
          }
        },
        yAxis: {
          type: 'value',
          name: data.yAxisName || ''
        },
        series: [{
          type: 'bar',
          data: data.yAxis || data.values || [],
          itemStyle: {
            color: '#409EFF'
          },
          barMaxWidth: 50
        }]
      }

    case 'horizontalBar':
      return {
        ...baseOption,
        xAxis: {
          type: 'value',
          name: data.xAxisName || ''
        },
        yAxis: {
          type: 'category',
          data: data.yAxis || data.labels || []
        },
        series: [{
          type: 'bar',
          data: data.xAxis || data.values || [],
          itemStyle: {
            color: '#67C23A'
          },
          barMaxWidth: 30
        }]
      }

    case 'line':
      return {
        ...baseOption,
        xAxis: {
          type: 'category',
          data: data.xAxis || data.labels || []
        },
        yAxis: {
          type: 'value',
          name: data.yAxisName || ''
        },
        series: [{
          type: 'line',
          data: data.yAxis || data.values || [],
          smooth: true,
          itemStyle: {
            color: '#409EFF'
          }
        }]
      }

    case 'scatter':
      return {
        ...baseOption,
        xAxis: {
          type: 'value',
          name: data.xAxisName || '',
          scale: true
        },
        yAxis: {
          type: 'value',
          name: data.yAxisName || '',
          scale: true
        },
        series: [{
          type: 'scatter',
          data: data.data || [],
          symbolSize: data.symbolSize || 10,
          itemStyle: {
            color: '#E6A23C'
          }
        }]
      }

    case 'histogram':
      // histogram 类型使用 bins 和 counts 字段，转换为 bar 图表
      return {
        ...baseOption,
        xAxis: {
          type: 'category',
          data: data.bins || data.xAxis || data.labels || [],
          axisLabel: {
            rotate: data.rotate || 0
          }
        },
        yAxis: {
          type: 'value',
          name: data.yAxisName || '房屋数量'
        },
        series: [{
          type: 'bar',
          data: data.counts || data.yAxis || data.values || [],
          itemStyle: {
            color: '#409EFF'
          },
          barMaxWidth: 50
        }]
      }

    case 'pie':
      return {
        tooltip: {
          trigger: 'item',
          formatter: '{b}: {c} ({d}%)'
        },
        legend: {
          orient: 'vertical',
          left: 'left'
        },
        series: [{
          type: 'pie',
          radius: '50%',
          data: data.data || [],
          emphasis: {
            itemStyle: {
              shadowBlur: 10,
              shadowOffsetX: 0,
              shadowColor: 'rgba(0, 0, 0, 0.5)'
            }
          }
        }]
      }

    case 'radar':
      return {
        tooltip: { trigger: 'item' },
        radar: {
          indicator: data.indicators || [],
          shape: 'circle'
        },
        series: [{
          type: 'radar',
          data: [{ value: data.values || [], name: props.chartData.title }],
          areaStyle: { opacity: 0.2 }
        }]
      }

    case 'scatterWithLine':
      return {
        ...baseOption,
        xAxis: { type: 'value', name: data.xAxisName || '', scale: true },
        yAxis: { type: 'value', name: data.yAxisName || '', scale: true },
        series: [
          {
            type: 'scatter',
            data: data.scatter || [],
            symbolSize: 6,
            itemStyle: { color: 'rgba(64, 158, 255, 0.5)' }
          },
          {
            type: 'line',
            data: data.regression || [],
            smooth: false,
            lineStyle: { color: '#F56C6C', width: 2 },
            symbol: 'none',
            tooltip: { show: false }
          }
        ]
      }

    case 'heatmap':
      return {
        tooltip: { position: 'top' },
        grid: { left: '15%', right: '10%', bottom: '15%', top: '5%' },
        xAxis: { type: 'category', data: data.xAxis || [], splitArea: { show: true } },
        yAxis: { type: 'category', data: data.yAxis || [], splitArea: { show: true } },
        visualMap: { min: 0, max: data.max || 100, calculable: true, orient: 'horizontal', left: 'center', bottom: '0%' },
        series: [{
          type: 'heatmap',
          data: data.data || [],
          label: { show: true },
          emphasis: { itemStyle: { shadowBlur: 10, shadowColor: 'rgba(0, 0, 0, 0.5)' } }
        }]
      }

    case 'boxplot':
      return {
        ...baseOption,
        tooltip: { trigger: 'item', axisPointer: { type: 'shadow' } },
        xAxis: { type: 'category', data: data.xAxis || [] },
        yAxis: { type: 'value', name: '单价(元/平)' },
        series: [
          { type: 'boxplot', data: data.boxData || [] },
          { type: 'scatter', data: data.outliers || [], symbolSize: 5, itemStyle: { color: '#F56C6C' } }
        ]
      }

    case 'treemap':
      return {
        tooltip: { trigger: 'item' },
        series: [{
          type: 'treemap',
          data: data.children || [],
          roam: false,
          label: { show: true, formatter: '{b}: {c}' },
          itemStyle: { borderColor: '#fff', borderWidth: 2, gapWidth: 2 }
        }]
      }

    case 'funnel':
      return {
        tooltip: { trigger: 'item', formatter: '{b}: {c}' },
        series: [{
          type: 'funnel',
          left: '10%',
          top: 20,
          bottom: 20,
          width: '80%',
          data: data.data || [],
          label: { show: true, position: 'inside' },
          itemStyle: { borderColor: '#fff', borderWidth: 1 }
        }]
      }

    case 'sunburst':
      return {
        tooltip: { trigger: 'item' },
        series: [{
          type: 'sunburst',
          data: data.data || [],
          radius: ['15%', '90%'],
          label: { rotate: 'radial', fontSize: 11 }
        }]
      }

    case 'gauge':
      return {
        series: [{
          type: 'gauge',
          detail: { formatter: '{value}', fontSize: 20 },
          data: [{ value: data.value || 0, name: data.name || '' }],
          max: data.max || 200000,
          axisLine: {
            lineStyle: {
              width: 15,
              color: [[0.3, '#67C23A'], [0.7, '#E6A23C'], [1, '#F56C6C']]
            }
          }
        }]
      }

    case 'multiLine':
      return {
        ...baseOption,
        tooltip: { trigger: 'axis' },
        legend: { data: (data.series || []).map(s => s.name) },
        xAxis: { type: 'category', data: data.xAxis || [] },
        yAxis: { type: 'value' },
        series: (data.series || []).map((s) => ({
          type: 'line',
          name: s.name,
          data: s.data,
          smooth: true
        }))
      }

    default:
      return baseOption
  }
})

const initChart = () => {
  if (chartRef.value) {
    chartInstance = echarts.init(chartRef.value)
    chartInstance.setOption(chartOption.value)
  }
}

const resizeChart = () => {
  if (chartInstance) {
    chartInstance.resize()
  }
}

const updateChart = () => {
  if (chartInstance) {
    chartInstance.setOption(chartOption.value, true)
  }
}

watch(() => props.chartData, () => {
  updateChart()
}, { deep: true })

onMounted(() => {
  initChart()
  window.addEventListener('resize', resizeChart)
})

onUnmounted(() => {
  if (chartInstance) {
    chartInstance.dispose()
  }
  window.removeEventListener('resize', resizeChart)
})

defineExpose({
  chartInstance,
  resize: resizeChart,
  update: updateChart
})
</script>

<style scoped>
.chart-card {
  height: 100%;
}

.card-header {
  font-weight: 600;
  font-size: 16px;
}

.chart-panel {
  width: 100%;
  height: v-bind(height);
}
</style>
