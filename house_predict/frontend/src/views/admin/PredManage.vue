<template>
  <div class="admin-page">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>预测记录管理</span>
          <el-button type="primary" size="small" @click="fetchData" :loading="loading">
            <el-icon><Refresh /></el-icon> 刷新
          </el-button>
        </div>
      </template>
      <el-table :data="records" stripe v-loading="loading" style="width: 100%">
        <el-table-column prop="id" label="ID" width="60" />
        <el-table-column prop="username" label="用户" width="100" />
        <el-table-column prop="region" label="地区" width="80" />
        <el-table-column prop="area" label="面积(㎡)" width="90" />
        <el-table-column prop="floor_count" label="楼层" width="70" />
        <el-table-column prop="room_num" label="户型" width="70" />
        <el-table-column prop="renovation" label="装修" width="80" />
        <el-table-column prop="predicted_price" label="预测价(万元)" width="120">
          <template #default="{ row }">
            <span style="color: #F56C6C; font-weight: bold;">{{ row.predicted_price }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="时间" width="170" />
        <el-table-column label="操作" width="80">
          <template #default="{ row }">
            <el-button type="danger" size="small" link @click="handleDelete(row.id)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
      <div class="pagination-container">
        <el-pagination
          v-model:current-page="page"
          v-model:page-size="pageSize"
          :total="total"
          :page-sizes="[10, 20, 50]"
          layout="total, sizes, prev, pager, next"
          @size-change="fetchData"
          @current-change="fetchData"
        />
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { getAllPredictions, deletePrediction } from '@/api'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Refresh } from '@element-plus/icons-vue'

const loading = ref(false)
const records = ref([])
const page = ref(1)
const pageSize = ref(20)
const total = ref(0)

const fetchData = async () => {
  loading.value = true
  try {
    const res = await getAllPredictions({ page: page.value, page_size: pageSize.value })
    if (res.code === 200 && res.data) {
      records.value = res.data.data || []
      total.value = res.data.total || 0
    }
  } catch (error) {
    ElMessage.error('获取记录失败')
  } finally {
    loading.value = false
  }
}

const handleDelete = async (id) => {
  try {
    await ElMessageBox.confirm('确定删除该记录？', '提示', { type: 'warning' })
    await deletePrediction(id)
    ElMessage.success('已删除')
    fetchData()
  } catch { /* cancelled */ }
}

onMounted(() => fetchData())
</script>

<style scoped>
.admin-page { width: 100%; }
.card-header { display: flex; justify-content: space-between; align-items: center; font-weight: 600; font-size: 16px; }
.pagination-container { margin-top: 20px; display: flex; justify-content: flex-end; }
</style>
