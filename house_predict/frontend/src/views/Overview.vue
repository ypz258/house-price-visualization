<template>
  <div class="overview-page">
    <!-- 统计卡片 -->
    <el-row :gutter="20" class="stat-cards">
      <el-col :xs="24" :sm="12" :md="6">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-content">
            <div class="stat-icon" style="background: #409EFF;">
              <el-icon :size="32"><House /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.totalHouses.toLocaleString() }}</div>
              <div class="stat-label">总房源数</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :xs="24" :sm="12" :md="6">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-content">
            <div class="stat-icon" style="background: #67C23A;">
              <el-icon :size="32"><Money /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.avgPrice }}</div>
              <div class="stat-label">平均价格 (万元)</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :xs="24" :sm="12" :md="6">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-content">
            <div class="stat-icon" style="background: #E6A23C;">
              <el-icon :size="32"><Grid /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.avgArea }}</div>
              <div class="stat-label">平均面积 (平方米)</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :xs="24" :sm="12" :md="6">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-content">
            <div class="stat-icon" style="background: #F56C6C;">
              <el-icon :size="32"><Location /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.regionCount }}</div>
              <div class="stat-label">地区数量</div>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 数据表格 -->
    <el-card class="table-card">
      <template #header>
        <div class="card-header">
          <span>房源列表</span>
          <el-button type="primary" @click="fetchData" :loading="loading">
            <el-icon><Refresh /></el-icon>
            刷新
          </el-button>
        </div>
      </template>

      <el-table
        :data="tableData"
        stripe
        v-loading="loading"
        style="width: 100%"
      >
        <el-table-column prop="description" label="房源标题" min-width="200" show-overflow-tooltip />
        <el-table-column prop="region" label="区域" width="80" />
        <el-table-column prop="total_price" label="总价(万元)" width="110" sortable>
          <template #default="{ row }">
            <span class="price">{{ row.total_price }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="unit_price" label="单价(元/平)" width="120" sortable>
          <template #default="{ row }">
            <span class="unit-price">{{ row.unit_price?.toLocaleString() }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="area" label="面积(平方米)" width="110" sortable />
        <el-table-column prop="layout" label="户型" width="100" />
        <el-table-column prop="floor_count" label="楼层" width="80" />
        <el-table-column prop="renovation" label="装修" width="100">
          <template #default="{ row }">
            <el-tag :type="getDecorationTagType(row.renovation)">
              {{ row.renovation || '未知' }}
            </el-tag>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination-container">
        <el-pagination
          v-model:current-page="pagination.page"
          v-model:page-size="pagination.pageSize"
          :page-sizes="[10, 20, 50, 100]"
          :total="pagination.total"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="handleSizeChange"
          @current-change="handleCurrentChange"
        />
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { getHouses, getRegions } from '@/api'
import { House, Money, Grid, Location, Refresh } from '@element-plus/icons-vue'

// 统计数据
const stats = reactive({
  totalHouses: 0,
  avgPrice: 0,
  avgArea: 0,
  regionCount: 0
})

// 表格数据
const tableData = ref([])
const loading = ref(false)

// 分页
const pagination = reactive({
  page: 1,
  pageSize: 20,
  total: 0
})

// 获取装修标签类型
const getDecorationTagType = (decoration) => {
  const typeMap = {
    '精装': 'success',
    '简装': 'warning',
    '毛坯': 'info',
    '其他': ''
  }
  return typeMap[decoration] || ''
}

// 获取数据
const fetchData = async () => {
  loading.value = true
  try {
    const res = await getHouses({
      page: pagination.page,
      page_size: pagination.pageSize
    })

    console.log('API Response:', res)  // 调试日志

    // 统一处理所有格式
    // 格式1: {code: 200, data: {list, total, stats}}
    // 格式2: {total, page, page_size, data: [...]}
    // 格式3: {data: {list: [...], total: ..., stats: ...}}

    let list = []
    let total = 0
    let statsData = null

    if (res.code === 200 && res.data) {
      // 新格式
      list = res.data.list || res.data || []
      total = res.data.total || res.total || 0
      statsData = res.data.stats
    } else if (res.data) {
      if (Array.isArray(res.data)) {
        // 旧格式 {total, data: [...]}
        list = res.data
        total = res.total || 0
      } else if (res.data.list) {
        // 格式3 {data: {list, total}}
        list = res.data.list
        total = res.data.total || 0
        statsData = res.data.stats
      }
    } else if (Array.isArray(res)) {
      // 直接返回数组
      list = res
      total = res.length
    }

    tableData.value = list
    pagination.total = total
    stats.totalHouses = total

    // 处理统计数据
    if (statsData) {
      stats.avgPrice = statsData.avgPrice || 0
      stats.avgArea = statsData.avgArea || 0
    } else if (list.length > 0) {
      // 从当前页数据计算统计
      const prices = list.map(h => h.total_price).filter(p => p)
      const areas = list.map(h => h.area).filter(a => a)
      stats.avgPrice = prices.length > 0 ? Math.round(prices.reduce((a, b) => a + b, 0) / prices.length) : 0
      stats.avgArea = areas.length > 0 ? Math.round(areas.reduce((a, b) => a + b, 0) / areas.length) : 0
    }

    console.log('Processed:', { listLength: list.length, total, stats })
  } catch (error) {
    console.error('获取数据失败:', error)
  } finally {
    loading.value = false
  }
}

// 获取地区数量
const fetchRegions = async () => {
  try {
    const res = await getRegions()
    console.log('Regions Response:', res)

    // 统一处理所有格式
    let regions = []
    if (res.code === 200 && res.data) {
      regions = Array.isArray(res.data) ? res.data : []
    } else if (Array.isArray(res)) {
      regions = res
    } else if (res.data && Array.isArray(res.data)) {
      regions = res.data
    }

    stats.regionCount = regions.length || 0
    console.log('Regions count:', stats.regionCount)
  } catch (error) {
    console.error('获取地区失败:', error)
  }
}

// 分页事件
const handleSizeChange = (size) => {
  pagination.pageSize = size
  fetchData()
}

const handleCurrentChange = (page) => {
  pagination.page = page
  fetchData()
}

onMounted(() => {
  fetchData()
  fetchRegions()
})
</script>

<style scoped>
.overview-page {
  width: 100%;
}

.stat-cards {
  margin-bottom: 20px;
}

.stat-card {
  margin-bottom: 20px;
}

.stat-content {
  display: flex;
  align-items: center;
  padding: 10px;
}

.stat-icon {
  width: 60px;
  height: 60px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  margin-right: 15px;
}

.stat-info {
  flex: 1;
}

.stat-value {
  font-size: 28px;
  font-weight: bold;
  color: #303133;
  line-height: 1.2;
}

.stat-label {
  font-size: 14px;
  color: #909399;
  margin-top: 5px;
}

.table-card {
  margin-top: 0;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-weight: 600;
  font-size: 16px;
}

.price {
  color: #F56C6C;
  font-weight: bold;
}

.unit-price {
  color: #E6A23C;
}

.pagination-container {
  margin-top: 20px;
  display: flex;
  justify-content: flex-end;
}

@media (max-width: 768px) {
  .stat-value {
    font-size: 22px;
  }
}
</style>
