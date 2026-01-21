<template>
  <el-container class="main-layout">
    <!-- 侧边栏 -->
    <el-aside :width="isCollapse ? '64px' : '220px'" class="sidebar">
      <div class="logo-container">
        <div class="logo">
          <el-icon :size="28"><Connection /></el-icon>
          <span v-show="!isCollapse" class="logo-text">Bastion</span>
        </div>
      </div>
      
      <el-menu
        :default-active="activeMenu"
        :collapse="isCollapse"
        :collapse-transition="false"
        background-color="#1a1f2c"
        text-color="#a3aed0"
        active-text-color="#fff"
        class="sidebar-menu"
        router
      >
        <el-menu-item index="/home">
          <el-icon><HomeFilled /></el-icon>
          <template #title>{{ $t('menu.home') }}</template>
        </el-menu-item>
        <el-menu-item index="/flows">
          <el-icon><Operation /></el-icon>
          <template #title>{{ $t('menu.flowCanvas') }}</template>
        </el-menu-item>
      </el-menu>
      
      <!-- 折叠按钮 -->
      <div class="collapse-btn" @click="toggleCollapse">
        <el-icon :size="18">
          <DArrowLeft v-if="!isCollapse" />
          <DArrowRight v-else />
        </el-icon>
      </div>
    </el-aside>
    
    <!-- 主内容区 -->
    <el-container class="main-container">
      <el-main class="main-content">
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useRoute } from 'vue-router'
import { 
  HomeFilled, 
  Operation, 
  Connection,
  DArrowLeft,
  DArrowRight
} from '@element-plus/icons-vue'

const route = useRoute()
const isCollapse = ref(false)

// 计算当前激活菜单
const activeMenu = computed(() => {
  const path = route.path
  if (path.startsWith('/designer')) {
    return '/flows'
  }
  return path
})

const toggleCollapse = () => {
  isCollapse.value = !isCollapse.value
}
</script>

<style scoped lang="scss">
.main-layout {
  height: 100vh;
  width: 100%;
}

.sidebar {
  background: linear-gradient(180deg, #1a1f2c 0%, #141824 100%);
  display: flex;
  flex-direction: column;
  transition: width 0.3s ease;
  overflow: hidden;
  position: relative;
  
  .logo-container {
    height: 64px;
    display: flex;
    align-items: center;
    justify-content: center;
    border-bottom: 1px solid rgba(255, 255, 255, 0.08);
    
    .logo {
      display: flex;
      align-items: center;
      gap: 10px;
      color: #67C23A;
      
      .logo-text {
        font-size: 20px;
        font-weight: 700;
        letter-spacing: 1px;
        background: linear-gradient(90deg, #67C23A, #85ce61);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
      }
    }
  }
  
  .sidebar-menu {
    flex: 1;
    border-right: none;
    padding-top: 12px;
    
    :deep(.el-menu-item) {
      height: 50px;
      line-height: 50px;
      margin: 4px 8px;
      border-radius: 8px;
      transition: all 0.3s ease;
      
      &:hover {
        background-color: rgba(103, 194, 58, 0.15) !important;
      }
      
      &.is-active {
        background: linear-gradient(90deg, rgba(103, 194, 58, 0.25), rgba(103, 194, 58, 0.1)) !important;
        color: #67C23A !important;
        
        &::before {
          content: '';
          position: absolute;
          left: 0;
          top: 50%;
          transform: translateY(-50%);
          width: 3px;
          height: 24px;
          background: #67C23A;
          border-radius: 0 3px 3px 0;
        }
      }
      
      .el-icon {
        font-size: 18px;
      }
    }
  }
  
  .collapse-btn {
    position: absolute;
    bottom: 20px;
    left: 50%;
    transform: translateX(-50%);
    width: 36px;
    height: 36px;
    display: flex;
    align-items: center;
    justify-content: center;
    background: rgba(255, 255, 255, 0.06);
    border-radius: 8px;
    color: #a3aed0;
    cursor: pointer;
    transition: all 0.3s ease;
    
    &:hover {
      background: rgba(103, 194, 58, 0.2);
      color: #67C23A;
    }
  }
}

.main-container {
  background: #f5f7fa;
  flex: 1;
  overflow: hidden;
  
  .main-content {
    padding: 0;
    height: 100%;
    overflow: hidden;
  }
}
</style>

