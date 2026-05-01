<template>
  <div class="valuation-page">
    <el-tabs v-model="activeTab" type="border-card">
      <!-- ==================== Tab 1: 单房源估值 ==================== -->
      <el-tab-pane label="单房源估值" name="single">
        <div class="tab-content">
          <el-row :gutter="20">
            <el-col :span="10">
              <el-card>
                <template #header><span class="section-title">输入房源信息</span></template>
                <el-form :model="singleForm" label-width="100px">
                  <el-form-item label="地区">
                    <el-select v-model="singleForm.region" placeholder="请选择" filterable style="width:100%">
                      <el-option v-for="r in regions" :key="r" :label="r" :value="r" />
                    </el-select>
                  </el-form-item>
                  <el-form-item label="面积">
                    <el-input-number v-model="singleForm.area" :min="10" :max="1000" :step="10" style="width:100%" />
                    <span class="unit">m2</span>
                  </el-form-item>
                  <el-form-item label="总楼层">
                    <el-input-number v-model="singleForm.floor_count" :min="1" :max="100" style="width:100%" />
                  </el-form-item>
                  <el-form-item label="室数">
                    <el-input-number v-model="singleForm.room_num" :min="1" :max="10" style="width:100%" />
                  </el-form-item>
                  <el-form-item label="装修">
                    <el-select v-model="singleForm.renovation" style="width:100%">
                      <el-option v-for="r in renovations" :key="r" :label="r" :value="r" />
                    </el-select>
                  </el-form-item>
                  <el-form-item label="实际挂牌价">
                    <el-input-number v-model="singleForm.actual_price" :min="1" :max="99999" :step="10" style="width:100%" />
                    <span class="unit">万元</span>
                  </el-form-item>
                  <el-form-item>
                    <el-button type="primary" @click="handleSingleValuation" :loading="singleLoading" style="width:100%">
                      开始估值分析
                    </el-button>
                  </el-form-item>
                </el-form>
              </el-card>
            </el-col>
            <el-col :span="14">
              <el-card v-if="singleResult">
                <template #header><span class="section-title">估值结果</span></template>
                <div class="valuation-result">
                  <div class="result-row">
                    <div class="result-item">
                      <div class="label">实际挂牌价</div>
                      <div class="value">{{ singleResult.actual_price }} 万</div>
                    </div>
                    <div class="result-item">
                      <div class="label">模型估值</div>
                      <div class="value blue">{{ singleResult.predicted_price }} 万</div>
                    </div>
                    <div class="result-item">
                      <div class="label">偏差</div>
                      <div class="value" :class="singleResult.level">{{ singleResult.deviation_pct }}%</div>
                    </div>
                  </div>
                  <el-divider />
                  <div class="judgment-box" :class="'bg-' + singleResult.level">
                    <div class="judgment-label">估值判断</div>
                    <div class="judgment-value">{{ singleResult.judgment }}</div>
                  </div>
                  <div class="suggestion">
                    <el-icon><InfoFilled /></el-icon>
                    <span>{{ singleResult.suggestion }}</span>
                  </div>
                  <el-divider />
                  <div class="price-bar-wrap">
                    <div class="price-bar">
                      <div class="bar-bg">
                        <div class="bar-predicted" :style="{ left: barPredictedLeft + '%' }"></div>
                        <div class="bar-actual" :style="{ left: barActualLeft + '%' }"></div>
                      </div>
                      <div class="bar-labels">
                        <span>0万</span>
                        <span>{{ Math.round(barMax / 2) }}万</span>
                        <span>{{ barMax }}万</span>
                      </div>
                    </div>
                    <div class="bar-legend">
                      <span class="legend-item"><i class="dot predicted"></i>模型估值</span>
                      <span class="legend-item"><i class="dot actual"></i>实际挂牌价</span>
                    </div>
                  </div>
                </div>
              </el-card>
              <el-card v-else>
                <el-empty description="请输入房源信息进行估值分析" />
              </el-card>
            </el-col>
          </el-row>
        </div>
      </el-tab-pane>

      <!-- ==================== Tab 2: 批量偏差分析 ==================== -->
      <el-tab-pane label="批量偏差分析" name="batch">
        <div class="tab-content">
          <div class="filter-bar">
            <el-select v-model="batchFilter.region" placeholder="全部地区" clearable filterable style="width:160px" @change="fetchBatchData">
              <el-option v-for="r in regions" :key="r" :label="r" :value="r" />
            </el-select>
            <el-select v-model="batchFilter.sort_by" style="width:140px" @change="fetchBatchData">
              <el-option label="偏差率" value="deviation" />
              <el-option label="实际价" value="total_price" />
              <el-option label="预测价" value="predicted_price" />
            </el-select>
            <el-select v-model="batchFilter.order" style="width:100px" @change="fetchBatchData">
              <el-option label="降序" value="desc" />
              <el-option label="升序" value="asc" />
            </el-select>
          </div>

          <el-row :gutter="16" class="stat-cards" v-if="batchStats">
            <el-col :span="6">
              <el-card shadow="hover"><el-statistic title="总房源" :value="batchStats.total" /></el-card>
            </el-col>
            <el-col :span="6">
              <el-card shadow="hover"><el-statistic title="高估房源" :value="batchStats.overpriced">
                <template #suffix><span class="stat-tag danger">溢价>15%</span></template>
              </el-statistic></el-card>
            </el-col>
            <el-col :span="6">
              <el-card shadow="hover"><el-statistic title="合理定价" :value="batchStats.reasonable">
                <template #suffix><span class="stat-tag warning">偏差<=15%</span></template>
              </el-statistic></el-card>
            </el-col>
            <el-col :span="6">
              <el-card shadow="hover"><el-statistic title="低估房源" :value="batchStats.underpriced">
                <template #suffix><span class="stat-tag success">低于15%</span></template>
              </el-statistic></el-card>
            </el-col>
          </el-row>

          <el-table :data="batchData" stripe v-loading="batchLoading" style="margin-top:16px" max-height="500">
            <el-table-column prop="description" label="房源" min-width="200" show-overflow-tooltip />
            <el-table-column prop="region" label="地区" width="80" />
            <el-table-column prop="area" label="面积" width="70" />
            <el-table-column prop="total_price" label="实际价(万)" width="100" sortable />
            <el-table-column prop="predicted_price" label="估值(万)" width="100" sortable />
            <el-table-column prop="deviation" label="偏差%" width="90" sortable>
              <template #default="{ row }">
                <span :class="getDeviationClass(row.deviation)">{{ row.deviation }}%</span>
              </template>
            </el-table-column>
            <el-table-column prop="judgment" label="判断" width="80">
              <template #default="{ row }">
                <el-tag :type="getJudgmentType(row.judgment)" size="small">{{ row.judgment }}</el-tag>
              </template>
            </el-table-column>
          </el-table>
          <el-pagination
            v-model:current-page="batchPage"
            :page-size="20"
            :total="batchTotal"
            layout="total, prev, pager, next"
            @current-change="fetchBatchData"
            style="margin-top:16px;justify-content:center"
          />
        </div>
      </el-tab-pane>

      <!-- ==================== Tab 3: 特征重要性 ==================== -->
      <el-tab-pane label="特征重要性" name="importance">
        <div class="tab-content">
          <el-row :gutter="20">
            <el-col :span="12">
              <el-card>
                <template #header><span class="section-title">特征贡献度排名</span></template>
                <div ref="importanceChartRef" style="height:400px"></div>
              </el-card>
            </el-col>
            <el-col :span="12">
              <el-card>
                <template #header><span class="section-title">特征分组贡献度</span></template>
                <div ref="groupChartRef" style="height:400px"></div>
              </el-card>
            </el-col>
          </el-row>
          <el-card style="margin-top:16px" v-if="importanceData">
            <template #header><span class="section-title">解读：各因素如何影响北京房价？</span></template>
            <div class="interpretation">
              <p v-for="(item, idx) in importanceData.group_importance" :key="idx" class="interp-item">
                <el-tag :type="idx === 0 ? 'danger' : idx === 1 ? 'warning' : 'info'" size="small">
                  TOP {{ idx + 1 }}
                </el-tag>
                <strong>{{ item.feature_group }}</strong> — 贡献度 {{ (item.total_importance * 100).toFixed(1) }}%，
                说明{{ getInterpretation(item.feature_group, item.total_importance) }}
              </p>
            </div>
          </el-card>
        </div>
      </el-tab-pane>

      <!-- ==================== Tab 4: What-if 分析 ==================== -->
      <el-tab-pane label="What-if 分析" name="whatif">
        <div class="tab-content">
          <div class="filter-bar">
            <el-select v-model="whatifForm.region" placeholder="选择地区" filterable style="width:140px">
              <el-option v-for="r in regions" :key="r" :label="r" :value="r" />
            </el-select>
            <el-select v-model="whatifForm.renovation" style="width:120px">
              <el-option v-for="r in renovations" :key="r" :label="r" :value="r" />
            </el-select>
            <el-input-number v-model="whatifForm.room_num" :min="1" :max="5" style="width:120px" />
            <span class="unit">室</span>
            <el-button type="primary" @click="fetchWhatif" :loading="whatifLoading">生成价格矩阵</el-button>
          </div>
          <el-card v-if="whatifData">
            <template #header>
              <span class="section-title">{{ whatifData.region }} / {{ whatifData.renovation }} / {{ whatifData.room_num }}室 — 面积x楼层价格矩阵（万元）</span>
            </template>
            <div class="whatif-table-wrap">
              <table class="whatif-table">
                <thead>
                  <tr>
                    <th>楼层\\面积</th>
                    <th v-for="label in whatifData.area_labels" :key="label">{{ label }}</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="(row, ri) in whatifData.price_matrix" :key="ri">
                    <td class="row-header">{{ whatifData.floor_labels[ri] }}</td>
                    <td v-for="(val, ci) in row" :key="ci"
                        :style="{ backgroundColor: getHeatColor(val, whatifMin, whatifMax) }">
                      {{ val }}
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
          </el-card>
        </div>
      </el-tab-pane>

      <!-- ==================== Tab 5: 偏差分布统计 ==================== -->
      <el-tab-pane label="偏差分布" name="deviation">
        <div class="tab-content">
          <div class="filter-bar">
            <span>按</span>
            <el-select v-model="deviationGroupBy" style="width:140px" @change="fetchDeviationStats">
              <el-option label="地区" value="region" />
              <el-option label="装修" value="renovation" />
              <el-option label="室数" value="room_num" />
            </el-select>
            <span>分组</span>
          </div>
          <el-row :gutter="20">
            <el-col :span="14">
              <el-card>
                <template #header><span class="section-title">平均偏差率分布</span></template>
                <div ref="deviationChartRef" style="height:400px"></div>
              </el-card>
            </el-col>
            <el-col :span="10">
              <el-card>
                <template #header><span class="section-title">分组偏差详情</span></template>
                <el-table :data="deviationData" stripe max-height="400" v-loading="deviationLoading">
                  <el-table-column prop="group" label="分组" min-width="100" />
                  <el-table-column prop="count" label="数量" width="80" />
                  <el-table-column prop="avg_deviation" label="平均偏差%" width="110" sortable>
                    <template #default="{ row }">
                      <span :class="getDeviationClass(row.avg_deviation)">{{ row.avg_deviation }}%</span>
                    </template>
                  </el-table-column>
                  <el-table-column prop="std_deviation" label="标准差" width="100" />
                </el-table>
              </el-card>
            </el-col>
          </el-row>
        </div>
      </el-tab-pane>
    </el-tabs>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, nextTick, computed, watch } from 'vue'
import { valuationSingle, valuationBatch, getFeatureImportance, getWhatifAnalysis, getDeviationStats } from '@/api'
import { getPredictOptions } from '@/api'
import { ElMessage } from 'element-plus'
import { InfoFilled } from '@element-plus/icons-vue'
import * as echarts from 'echarts'

const activeTab = ref('single')
const regions = ref([])
const renovations = ref(['精装', '简装', '毛坯', '其他'])

// ─── Tab 1: 单房源估值 ───
const singleForm = reactive({
  region: '', area: 80, floor_count: 12, room_num: 2, renovation: '精装', actual_price: 500
})
const singleLoading = ref(false)
const singleResult = ref(null)

const barMax = computed(() => {
  if (!singleResult.value) return 1000
  return Math.ceil(Math.max(singleResult.value.actual_price, singleResult.value.predicted_price) * 1.3 / 100) * 100
})
const barPredictedLeft = computed(() => singleResult.value ? (singleResult.value.predicted_price / barMax.value * 100) : 0)
const barActualLeft = computed(() => singleResult.value ? (singleResult.value.actual_price / barMax.value * 100) : 0)

const handleSingleValuation = async () => {
  if (!singleForm.region) { ElMessage.warning('请选择地区'); return }
  singleLoading.value = true
  try {
    const res = await valuationSingle(singleForm)
    singleResult.value = res.data
  } catch { ElMessage.error('估值分析失败') }
  finally { singleLoading.value = false }
}

// ─── Tab 2: 批量偏差 ───
const batchFilter = reactive({ region: null, sort_by: 'deviation', order: 'desc' })
const batchData = ref([])
const batchStats = ref(null)
const batchTotal = ref(0)
const batchPage = ref(1)
const batchLoading = ref(false)

const fetchBatchData = async () => {
  batchLoading.value = true
  try {
    const res = await valuationBatch({ ...batchFilter, page: batchPage.value, page_size: 20 })
    batchData.value = res.data.records
    batchStats.value = res.data.stats
    batchTotal.value = res.data.total
  } catch { ElMessage.error('获取批量数据失败') }
  finally { batchLoading.value = false }
}

// ─── Tab 3: 特征重要性 ───
const importanceData = ref(null)
const importanceChartRef = ref(null)
const groupChartRef = ref(null)

const importanceLoaded = ref(false)

const fetchImportance = async () => {
  if (importanceLoaded.value) return
  try {
    const res = await getFeatureImportance()
    importanceData.value = res.data
    importanceLoaded.value = true
  } catch { ElMessage.error('获取特征重要性失败') }
}

const getInterpretation = (feature, importance) => {
  const pct = (importance * 100).toFixed(1)
  const map = {
    '面积(area)': `面积每增加1平方米，房价影响显著，是定价的核心因素，贡献了${pct}%的决策权重`,
    '地区(region)': `地理位置对房价影响极大，不同区域房价差异可达数倍，贡献了${pct}%的决策权重`,
    '楼层(floor_count)': `总楼层数反映了建筑类型（板楼/塔楼/高层），间接影响公摊面积和居住体验，贡献了${pct}%的权重`,
    '户型(room_num)': `卧室数量反映了房屋的功能定位，贡献了${pct}%的决策权重`,
    '装修情况(renovation)': `装修状况直接影响居住成本，精装比毛坯价差明显，贡献了${pct}%的权重`,
  }
  for (const [key, val] of Object.entries(map)) {
    if (feature.includes(key.split('(')[0])) return val
  }
  return `该因素贡献了${pct}%的决策权重`
}

// ─── Tab 4: What-if ───
const whatifForm = reactive({ region: '朝阳', renovation: '精装', room_num: 2 })
const whatifData = ref(null)
const whatifLoading = ref(false)
const whatifMin = computed(() => whatifData.value ? Math.min(...whatifData.value.price_matrix.flat()) : 0)
const whatifMax = computed(() => whatifData.value ? Math.max(...whatifData.value.price_matrix.flat()) : 1)

const fetchWhatif = async () => {
  if (!whatifForm.region) { ElMessage.warning('请选择地区'); return }
  whatifLoading.value = true
  try {
    const res = await getWhatifAnalysis(whatifForm)
    whatifData.value = res.data
  } catch { ElMessage.error('获取数据失败') }
  finally { whatifLoading.value = false }
}

const getHeatColor = (val, min, max) => {
  if (max === min) return '#f0f9eb'
  const ratio = (val - min) / (max - min)
  const r = Math.round(64 + ratio * 191)
  const g = Math.round(158 - ratio * 100)
  const b = Math.round(255 - ratio * 200)
  return `rgba(${r}, ${g}, ${b}, 0.35)`
}

// ─── Tab 5: 偏差分布 ───
const deviationGroupBy = ref('region')
const deviationData = ref([])
const deviationLoading = ref(false)
const deviationChartRef = ref(null)
const deviationLoaded = ref(false)

const fetchDeviationStats = async () => {
  deviationLoading.value = true
  try {
    const res = await getDeviationStats({ group_by: deviationGroupBy.value })
    deviationData.value = res.data.groups
    deviationLoaded.value = true
    await nextTick()
    renderDeviationChart()
  } catch { ElMessage.error('获取偏差统计失败') }
  finally { deviationLoading.value = false }
}

const renderDeviationChart = () => {
  if (!deviationChartRef.value || !deviationData.value.length) return
  deviationChart?.dispose()
  deviationChart = echarts.init(deviationChartRef.value)
  const data = deviationData.value
  deviationChart.setOption({
    tooltip: { trigger: 'axis', formatter: '{b}: {c}%' },
    grid: { left: '15%', right: '5%', bottom: '15%', top: '10%' },
    xAxis: { type: 'category', data: data.map(d => d.group), axisLabel: { rotate: 30 } },
    yAxis: { type: 'value', name: '平均偏差(%)' },
    series: [{
      type: 'bar',
      data: data.map(d => ({
        value: d.avg_deviation,
        itemStyle: { color: d.avg_deviation > 15 ? '#F56C6C' : d.avg_deviation < -15 ? '#67C23A' : '#E6A23C' }
      })),
      barMaxWidth: 40,
      label: { show: true, formatter: '{c}%', position: 'top', fontSize: 11 }
    }]
  })
  window.addEventListener('resize', () => deviationChart?.resize())
}

// ─── Tab 切换监听 ───
let importanceChart = null
let groupChart = null
let deviationChart = null

watch(activeTab, async (tab) => {
  if (tab === 'importance') {
    if (!importanceLoaded.value) await fetchImportance()
    await nextTick()
    // Re-init charts on visible container
    if (importanceData.value) {
      if (importanceChartRef.value) {
        importanceChart?.dispose()
        importanceChart = echarts.init(importanceChartRef.value)
        const top = importanceData.value.top_features.slice(0, 10)
        importanceChart.setOption({
          tooltip: { trigger: 'axis' },
          grid: { left: '30%', right: '10%', bottom: '10%', top: '10%' },
          xAxis: { type: 'value', name: '贡献度' },
          yAxis: { type: 'category', data: top.map(f => f.feature).reverse(), axisLabel: { fontSize: 12 } },
          series: [{
            type: 'bar',
            data: top.map(f => f.importance).reverse(),
            itemStyle: { color: '#409EFF' },
            barMaxWidth: 20
          }]
        })
      }
      if (groupChartRef.value) {
        groupChart?.dispose()
        groupChart = echarts.init(groupChartRef.value)
        const groups = importanceData.value.group_importance
        groupChart.setOption({
          tooltip: { trigger: 'item', formatter: '{b}: {d}%' },
          legend: { orient: 'vertical', left: 'left', top: 'center' },
          series: [{
            type: 'pie', radius: ['40%', '70%'], center: ['60%', '50%'],
            data: groups.map(g => ({ name: g.feature_group, value: +(g.total_importance * 100).toFixed(1) })),
            label: { formatter: '{b}\n{d}%' },
            emphasis: { itemStyle: { shadowBlur: 10, shadowColor: 'rgba(0,0,0,0.3)' } }
          }]
        })
      }
    }
  } else if (tab === 'deviation') {
    if (!deviationLoaded.value) await fetchDeviationStats()
    else {
      await nextTick()
      // Re-render chart if data already loaded (e.g. group_by changed before)
      if (deviationData.value.length && deviationChartRef.value) {
        deviationChart?.dispose()
        renderDeviationChart()
      }
    }
  }
})

// ─── 工具函数 ───
const getDeviationClass = (val) => val > 15 ? 'text-danger' : val < -15 ? 'text-success' : 'text-warning'
const getJudgmentType = (j) => j === '高估' ? 'danger' : j === '低估' ? 'success' : 'warning'

// ─── 初始化 ───
onMounted(async () => {
  try {
    const res = await getPredictOptions()
    if (res.code === 200 && res.data) {
      regions.value = res.data.regions || []
      renovations.value = res.data.renovations || renovations.value
      if (regions.value.length && !singleForm.region) singleForm.region = regions.value[0]
      if (regions.value.length && !whatifForm.region) whatifForm.region = regions.value[0]
    }
  } catch {}
  fetchImportance()
  fetchBatchData()
})
</script>

<style scoped>
.valuation-page { width: 100%; }
.tab-content { padding: 10px 0; }

.section-title { font-weight: 600; font-size: 15px; }
.unit { margin-left: 8px; color: #909399; font-size: 13px; }

/* 单房源估值 */
.valuation-result { padding: 10px; }
.result-row { display: flex; gap: 30px; justify-content: center; margin: 20px 0; }
.result-item { text-align: center; }
.result-item .label { font-size: 13px; color: #909399; margin-bottom: 8px; }
.result-item .value { font-size: 28px; font-weight: bold; }
.result-item .value.blue { color: #409EFF; }
.result-item .value.danger { color: #F56C6C; }
.result-item .value.success { color: #67C23A; }
.result-item .value.warning { color: #E6A23C; }

.judgment-box { text-align: center; padding: 15px; border-radius: 8px; margin: 10px 0; }
.judgment-box.bg-danger { background: #fef0f0; }
.judgment-box.bg-success { background: #f0f9eb; }
.judgment-box.bg-warning { background: #fdf6ec; }
.judgment-label { font-size: 13px; color: #909399; }
.judgment-value { font-size: 32px; font-weight: bold; margin-top: 5px; }

.suggestion { padding: 12px 16px; background: #f4f4f5; border-radius: 6px; margin-top: 12px; font-size: 14px; display: flex; align-items: center; gap: 8px; }

.price-bar-wrap { margin-top: 10px; }
.price-bar { position: relative; }
.bar-bg { height: 30px; background: #ebeef5; border-radius: 15px; position: relative; }
.bar-predicted { position: absolute; top: -4px; width: 4px; height: 38px; background: #409EFF; border-radius: 2px; }
.bar-actual { position: absolute; top: -4px; width: 4px; height: 38px; background: #F56C6C; border-radius: 2px; }
.bar-labels { display: flex; justify-content: space-between; font-size: 12px; color: #909399; margin-top: 4px; }
.bar-legend { margin-top: 12px; display: flex; gap: 20px; justify-content: center; }
.legend-item { font-size: 13px; display: flex; align-items: center; gap: 6px; }
.dot { display: inline-block; width: 10px; height: 10px; border-radius: 50%; }
.dot.predicted { background: #409EFF; }
.dot.actual { background: #F56C6C; }

/* 批量 */
.filter-bar { display: flex; align-items: center; gap: 10px; margin-bottom: 16px; flex-wrap: wrap; }
.stat-cards .el-card { text-align: center; }
.stat-tag { font-size: 11px; padding: 2px 6px; border-radius: 4px; }
.stat-tag.danger { background: #fef0f0; color: #F56C6C; }
.stat-tag.success { background: #f0f9eb; color: #67C23A; }
.stat-tag.warning { background: #fdf6ec; color: #E6A23C; }

.text-danger { color: #F56C6C; font-weight: bold; }
.text-success { color: #67C23A; font-weight: bold; }
.text-warning { color: #E6A23C; font-weight: bold; }

/* What-if */
.whatif-table-wrap { overflow-x: auto; }
.whatif-table { border-collapse: collapse; width: 100%; font-size: 13px; }
.whatif-table th, .whatif-table td { border: 1px solid #ebeef5; padding: 8px 12px; text-align: center; }
.whatif-table th { background: #f5f7fa; font-weight: 600; }
.whatif-table .row-header { background: #f5f7fa; font-weight: 600; }
.whatif-table td { transition: background 0.2s; }

/* 特征解读 */
.interpretation { line-height: 2; }
.interp-item { margin-bottom: 8px; display: flex; align-items: center; gap: 8px; }
</style>
