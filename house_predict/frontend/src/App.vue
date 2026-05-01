<template>
  <!-- 登录/注册页：全屏显示，不带侧边栏 -->
  <template v-if="isAuthPage">
    <router-view />
  </template>

  <!-- 已登录后的主界面 -->
  <el-container v-else class="app-container">
    <el-header class="app-header">
      <div class="header-content">
        <h1 class="title">北京链家房价分析系统</h1>
      </div>
      <div class="header-right">
        <el-dropdown @command="handleCommand">
          <span class="user-info">
            <el-icon><User /></el-icon>
            {{ userStore.user?.username }}
            <el-icon class="el-icon--right"><ArrowDown /></el-icon>
          </span>
          <template #dropdown>
            <el-dropdown-menu>
              <el-dropdown-item command="profile">个人中心</el-dropdown-item>
              <el-dropdown-item command="logout" divided>退出登录</el-dropdown-item>
            </el-dropdown-menu>
          </template>
        </el-dropdown>
      </div>
    </el-header>
    <el-container>
      <el-aside width="200px" class="app-aside">
        <el-menu :default-active="activeMenu" router class="side-menu">
          <el-menu-item index="/overview">
            <el-icon><DataAnalysis /></el-icon>
            <span>数据概览</span>
          </el-menu-item>
          <el-menu-item index="/charts">
            <el-icon><TrendCharts /></el-icon>
            <span>可视化图表</span>
          </el-menu-item>
          <el-menu-item index="/predict">
            <el-icon><MagicStick /></el-icon>
            <span>房价预测</span>
          </el-menu-item>
          <el-menu-item index="/stats">
            <el-icon><Histogram /></el-icon>
            <span>统计分析</span>
          </el-menu-item>
          <el-menu-item index="/valuation">
            <el-icon><Aim /></el-icon>
            <span>估值分析</span>
          </el-menu-item>
          <el-menu-item index="/profile">
            <el-icon><UserFilled /></el-icon>
            <span>个人中心</span>
          </el-menu-item>
          <el-menu-item index="/admin/users" v-if="userStore.isAdmin">
            <el-icon><Setting /></el-icon>
            <span>用户管理</span>
          </el-menu-item>
        </el-menu>
      </el-aside>
      <el-main class="app-main">
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup>
import { computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { userStore } from '@/stores/user'
import { getUserInfo } from '@/api'
import { ElMessage } from 'element-plus'

const route = useRoute()
const router = useRouter()

const activeMenu = computed(() => route.path)

// 登录/注册页不加顶栏和侧边栏，全屏显示
const isAuthPage = computed(() => ['/login', '/register'].includes(route.path))

const handleCommand = (command) => {
  if (command === 'profile') {
    router.push('/profile')
  } else if (command === 'logout') {
    userStore.logout()
    ElMessage.success('已退出登录')
    router.push('/login')
  }
}

onMounted(async () => {
  if (userStore.token && !userStore.user) {
    try {
      const res = await getUserInfo()
      if (res.code === 200 && res.data) {
        userStore.setUser(res.data)
      }
    } catch {
      userStore.logout()
    }
  }
})
</script>

<style>
* { margin: 0; padding: 0; box-sizing: border-box; }
html, body, #app { height: 100%; width: 100%; }

.app-container { height: 100%; width: 100%; }

.app-header {
  background: linear-gradient(135deg, #409eff 0%, #66b1ff 100%);
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 20px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.15);
}

.header-content { display: flex; align-items: center; }
.title { color: white; font-size: 20px; font-weight: 600; letter-spacing: 2px; }

.header-right { display: flex; align-items: center; }
.user-info {
  color: white;
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 14px;
}

.app-aside { background-color: #fff; box-shadow: 2px 0 8px rgba(0, 0, 0, 0.1); }
.side-menu { border-right: none; height: 100%; }
.side-menu .el-menu-item { height: 56px; line-height: 56px; }
.side-menu .el-menu-item.is-active { background-color: #ecf5ff; color: #409eff; }
.side-menu .el-menu-item:hover { background-color: #f5f7fa; }

.app-main { background-color: #f5f7fa; padding: 20px; min-height: calc(100vh - 60px); }
</style>
