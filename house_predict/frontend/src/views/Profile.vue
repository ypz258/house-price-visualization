<template>
  <div class="profile-page">
    <el-card class="profile-card">
      <template #header>
        <div class="card-header"><span>个人信息</span></div>
      </template>
      <el-form ref="profileFormRef" :model="profileForm" :rules="profileRules" label-width="100px" style="max-width: 500px;">
        <el-form-item label="用户名" prop="username">
          <el-input v-model="profileForm.username" />
        </el-form-item>
        <el-form-item label="新密码" prop="password">
          <el-input v-model="profileForm.password" type="password" placeholder="不修改请留空" show-password />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleUpdateProfile" :loading="saving">保存修改</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <el-card class="history-card">
      <template #header>
        <div class="card-header">
          <span>预测记录</span>
          <el-button type="primary" size="small" @click="fetchPredictions" :loading="loadingPreds">
            <el-icon><Refresh /></el-icon> 刷新
          </el-button>
        </div>
      </template>
      <el-table :data="predictions" stripe v-loading="loadingPreds" style="width: 100%">
        <el-table-column prop="region" label="地区" width="80" />
        <el-table-column prop="area" label="面积(㎡)" width="90" />
        <el-table-column prop="floor_count" label="楼层" width="70" />
        <el-table-column prop="room_num" label="户型" width="70" />
        <el-table-column prop="renovation" label="装修" width="80" />
        <el-table-column prop="predicted_price" label="预测价格(万元)" width="130">
          <template #default="{ row }">
            <span style="color: #F56C6C; font-weight: bold;">{{ row.predicted_price }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="预测时间" width="170" />
        <el-table-column label="操作" width="80">
          <template #default="{ row }">
            <el-button type="danger" size="small" link @click="handleDelete(row.id)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
      <div class="pagination-container">
        <el-pagination
          v-model:current-page="predPage"
          v-model:page-size="predPageSize"
          :total="predTotal"
          :page-sizes="[10, 20, 50]"
          layout="total, sizes, prev, pager, next"
          @size-change="fetchPredictions"
          @current-change="fetchPredictions"
        />
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { getUserInfo, updateProfile, getMyPredictions, deletePrediction } from '@/api'
import { userStore } from '@/stores/user'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Refresh } from '@element-plus/icons-vue'

const profileFormRef = ref(null)
const saving = ref(false)
const loadingPreds = ref(false)
const predictions = ref([])
const predPage = ref(1)
const predPageSize = ref(10)
const predTotal = ref(0)

const profileForm = reactive({
  username: userStore.user?.username || '',
  password: ''
})

const profileRules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { min: 3, max: 50, message: '用户名长度为3-50个字符', trigger: 'blur' }
  ]
}

const handleUpdateProfile = async () => {
  if (!profileFormRef.value) return
  try { await profileFormRef.value.validate() } catch { return }

  saving.value = true
  try {
    const data = { username: profileForm.username }
    if (profileForm.password) data.password = profileForm.password
    const res = await updateProfile(data)
    if (res.code === 200) {
      userStore.setUser(res.data)
      profileForm.password = ''
      ElMessage.success('信息已更新')
    }
  } catch (error) {
    ElMessage.error(error.response?.data?.detail || '更新失败')
  } finally {
    saving.value = false
  }
}

const fetchPredictions = async () => {
  loadingPreds.value = true
  try {
    const res = await getMyPredictions({ page: predPage.value, page_size: predPageSize.value })
    if (res.code === 200 && res.data) {
      predictions.value = res.data.data || []
      predTotal.value = res.data.total || 0
    }
  } catch (error) {
    console.error('获取预测记录失败:', error)
  } finally {
    loadingPreds.value = false
  }
}

const handleDelete = async (id) => {
  try {
    await ElMessageBox.confirm('确定删除该预测记录？', '提示', { type: 'warning' })
    await deletePrediction(id)
    ElMessage.success('已删除')
    fetchPredictions()
  } catch { /* cancelled */ }
}

onMounted(() => {
  fetchPredictions()
})
</script>

<style scoped>
.profile-page { width: 100%; max-width: 1000px; margin: 0 auto; }
.profile-card { margin-bottom: 20px; }
.history-card { margin-top: 20px; }
.card-header { display: flex; justify-content: space-between; align-items: center; font-weight: 600; font-size: 16px; }
.pagination-container { margin-top: 20px; display: flex; justify-content: flex-end; }
</style>
