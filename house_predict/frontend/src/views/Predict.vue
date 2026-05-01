<template>
  <div class="predict-page">
    <el-card class="form-card">
      <template #header>
        <div class="card-header">
          <span>房价预测</span>
        </div>
      </template>

      <el-form
        ref="formRef"
        :model="formData"
        :rules="rules"
        label-width="120px"
        class="predict-form"
      >
        <el-form-item label="地区" prop="region">
          <el-select
            v-model="formData.region"
            placeholder="请选择地区"
            filterable
            style="width: 100%"
          >
            <el-option
              v-for="item in options.regions"
              :key="item"
              :label="item"
              :value="item"
            />
          </el-select>
        </el-form-item>

        <el-form-item label="面积" prop="area">
          <el-input-number
            v-model="formData.area"
            :min="10"
            :max="1000"
            :step="10"
            :precision="1"
            placeholder="请输入面积"
            style="width: 100%"
          />
          <span class="unit">平方米</span>
        </el-form-item>

        <el-form-item label="楼层" prop="floor_count">
          <el-input-number
            v-model="formData.floor_count"
            :min="1"
            :max="100"
            placeholder="请输入总楼层"
            style="width: 100%"
          />
          <span class="unit">层</span>
        </el-form-item>

        <el-form-item label="户型" prop="room_num">
          <el-input-number
            v-model="formData.room_num"
            :min="1"
            :max="10"
            placeholder="请输入卧室数量"
            style="width: 100%"
          />
          <span class="unit">室</span>
        </el-form-item>

        <el-form-item label="装修情况" prop="renovation">
          <el-select
            v-model="formData.renovation"
            placeholder="请选择装修情况"
            style="width: 100%"
          >
            <el-option
              v-for="item in options.renovations"
              :key="item"
              :label="item"
              :value="item"
            />
          </el-select>
        </el-form-item>

        <el-form-item>
          <el-button
            type="primary"
            @click="handlePredict"
            :loading="loading"
            size="large"
            style="width: 100%"
          >
            开始预测
          </el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 预测结果 -->
    <el-card v-if="result" class="result-card">
      <template #header>
        <div class="card-header">
          <span>预测结果</span>
        </div>
      </template>
      <div class="result-content">
        <div class="result-icon">
          <el-icon :size="60" color="#409EFF"><TrendCharts /></el-icon>
        </div>
        <div class="result-info">
          <div class="result-label">预测房价</div>
          <div class="result-value">
            <span class="price-number">{{ result.predicted_price }}</span>
            <span class="price-unit">万元</span>
          </div>
        </div>
      </div>

      <el-divider />

      <div class="result-details">
        <el-descriptions :column="2" border>
          <el-descriptions-item label="地区">{{ result.input?.region }}</el-descriptions-item>
          <el-descriptions-item label="面积">{{ result.input?.area }} 平方米</el-descriptions-item>
          <el-descriptions-item label="楼层">{{ result.input?.floor_count }} 层</el-descriptions-item>
          <el-descriptions-item label="户型">{{ result.input?.room_num }} 室</el-descriptions-item>
          <el-descriptions-item label="装修">{{ result.input?.renovation }}</el-descriptions-item>
        </el-descriptions>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import api from '@/api'
import { ElMessage } from 'element-plus'
import { TrendCharts } from '@element-plus/icons-vue'

const formRef = ref(null)
const loading = ref(false)
const result = ref(null)

// 表单数据
const formData = reactive({
  region: '',
  area: 80,
  floor_count: 12,
  room_num: 2,
  renovation: '精装'
})

// 表单验证规则
const rules = {
  region: [{ required: true, message: '请选择地区', trigger: 'change' }],
  area: [{ required: true, message: '请输入面积', trigger: 'blur' }],
  floor_count: [{ required: true, message: '请输入楼层', trigger: 'blur' }],
  room_num: [{ required: true, message: '请输入户型', trigger: 'blur' }],
  renovation: [{ required: true, message: '请选择装修情况', trigger: 'change' }]
}

// 选项数据
const options = reactive({
  regions: [],
  renovations: ['精装', '简装', '毛坯', '其他']
})

// 获取预测选项
const fetchOptions = async () => {
  try {
    const res = await api.get('/predict/options')
    // 适配多种响应格式
    if (res.code === 200 && res.data) {
      options.regions = res.data.regions || []
      options.renovations = res.data.renovations || options.renovations
    } else if (res.regions) {
      options.regions = res.regions || []
      options.renovations = res.renovations || options.renovations
    }
  } catch (error) {
    console.error('获取选项失败:', error)
    ElMessage.warning('获取选项数据失败')
  }
}

// 预测
const handlePredict = async () => {
  if (!formRef.value) return

  try {
    await formRef.value.validate()
  } catch {
    return
  }

  loading.value = true
  try {
    const res = await api.post('/predict', {
      region: formData.region,
      area: formData.area,
      floor_count: formData.floor_count,
      room_num: formData.room_num,
      renovation: formData.renovation
    })

    // 适配多种响应格式
    if (res.code === 200 && res.data) {
      result.value = res.data
    } else if (res.predicted_price !== undefined) {
      result.value = {
        predicted_price: res.predicted_price,
        unit: res.unit,
        input: formData
      }
    }

    ElMessage.success('预测完成！')
  } catch (error) {
    console.error('预测失败:', error)
    ElMessage.error('预测失败，请稍后重试')
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  fetchOptions()
})
</script>

<style scoped>
.predict-page {
  width: 100%;
  max-width: 800px;
  margin: 0 auto;
}

.form-card {
  margin-bottom: 20px;
}

.card-header {
  font-weight: 600;
  font-size: 16px;
}

.predict-form {
  padding: 20px 40px 0 0;
}

.unit {
  margin-left: 10px;
  color: #909399;
  font-size: 14px;
}

.result-card {
  margin-top: 20px;
}

.result-content {
  display: flex;
  align-items: center;
  padding: 20px;
}

.result-icon {
  margin-right: 30px;
}

.result-info {
  flex: 1;
}

.result-label {
  font-size: 14px;
  color: #909399;
  margin-bottom: 10px;
}

.result-value {
  display: flex;
  align-items: baseline;
}

.price-number {
  font-size: 48px;
  font-weight: bold;
  color: #409EFF;
  line-height: 1;
}

.price-unit {
  font-size: 18px;
  color: #606266;
  margin-left: 10px;
}

.result-details {
  padding: 10px 0;
}

@media (max-width: 768px) {
  .predict-form {
    padding: 10px 20px 0 0;
  }

  .price-number {
    font-size: 36px;
  }
}
</style>
