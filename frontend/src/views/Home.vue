<template>
  <div class="home-container">
    <!-- 欢迎区域 -->
    <div class="welcome-section">
      <div class="welcome-content">
        <h1 class="welcome-title">{{ $t('home.welcome') }}</h1>
        <p class="welcome-desc">{{ $t('home.description') }}</p>
      </div>
      <div class="welcome-illustration">
        <div class="circle circle-1"></div>
        <div class="circle circle-2"></div>
        <div class="circle circle-3"></div>
        <el-icon class="main-icon"><Connection /></el-icon>
      </div>
    </div>

    <!-- 统计卡片 -->
    <div class="stats-section">
      <div class="stat-card">
        <div class="stat-icon flow-icon">
          <el-icon><Operation /></el-icon>
        </div>
        <div class="stat-info">
          <span class="stat-value">{{ stats.totalFlows }}</span>
          <span class="stat-label">{{ $t('home.totalFlows') }}</span>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon active-icon">
          <el-icon><CircleCheck /></el-icon>
        </div>
        <div class="stat-info">
          <span class="stat-value">{{ stats.activeFlows }}</span>
          <span class="stat-label">{{ $t('home.activeFlows') }}</span>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon run-icon">
          <el-icon><Timer /></el-icon>
        </div>
        <div class="stat-info">
          <span class="stat-value">{{ stats.todayRuns }}</span>
          <span class="stat-label">{{ $t('home.todayRuns') }}</span>
        </div>
      </div>
    </div>

    <!-- 快捷操作 -->
    <div class="quick-actions">
      <h2 class="section-title">{{ $t('home.quickActions') }}</h2>
      <div class="action-cards">
        <div class="action-card" @click="goToCreateFlow">
          <div class="action-icon create-icon">
            <el-icon><Plus /></el-icon>
          </div>
          <div class="action-content">
            <h3>{{ $t('home.createFlow') }}</h3>
            <p>{{ $t('home.createFlowDesc') }}</p>
          </div>
          <el-icon class="arrow-icon"><ArrowRight /></el-icon>
        </div>
        <div class="action-card" @click="goToFlowList">
          <div class="action-icon list-icon">
            <el-icon><List /></el-icon>
          </div>
          <div class="action-content">
            <h3>{{ $t('home.manageFlows') }}</h3>
            <p>{{ $t('home.manageFlowsDesc') }}</p>
          </div>
          <el-icon class="arrow-icon"><ArrowRight /></el-icon>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { 
  Connection, 
  Operation, 
  CircleCheck, 
  Timer, 
  Plus, 
  List,
  ArrowRight 
} from '@element-plus/icons-vue'
import { getFlowList } from '@/api/flow'

const router = useRouter()

const stats = ref({
  totalFlows: 0,
  activeFlows: 0,
  todayRuns: 0
})

// 获取统计数据
const fetchStats = async () => {
  try {
    const data = await getFlowList()
    const flows = data || []
    stats.value.totalFlows = flows.length
    stats.value.activeFlows = flows.filter(f => f.status === 'active').length
    // todayRuns 暂时模拟数据
    stats.value.todayRuns = Math.floor(Math.random() * 50)
  } catch {
    // 静默处理
  }
}

const goToCreateFlow = () => {
  const tempId = `flow_${Date.now()}`
  router.push(`/designer/${tempId}`)
}

const goToFlowList = () => {
  router.push('/flows')
}

onMounted(() => {
  fetchStats()
})
</script>

<style scoped lang="scss">
.home-container {
  padding: 32px;
  min-height: 100%;
  background: linear-gradient(135deg, #f8faf5 0%, #f0f5eb 100%);
}

.welcome-section {
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: linear-gradient(135deg, #1a1f2c 0%, #2d3548 100%);
  border-radius: 20px;
  padding: 40px 48px;
  margin-bottom: 32px;
  position: relative;
  overflow: hidden;
  
  .welcome-content {
    z-index: 1;
    
    .welcome-title {
      font-size: 32px;
      font-weight: 700;
      color: #fff;
      margin: 0 0 12px 0;
      letter-spacing: 0.5px;
    }
    
    .welcome-desc {
      font-size: 16px;
      color: rgba(255, 255, 255, 0.7);
      margin: 0;
      max-width: 400px;
      line-height: 1.6;
    }
  }
  
  .welcome-illustration {
    position: relative;
    width: 180px;
    height: 180px;
    display: flex;
    align-items: center;
    justify-content: center;
    
    .circle {
      position: absolute;
      border-radius: 50%;
      animation: pulse 3s ease-in-out infinite;
    }
    
    .circle-1 {
      width: 180px;
      height: 180px;
      background: rgba(103, 194, 58, 0.1);
      animation-delay: 0s;
    }
    
    .circle-2 {
      width: 130px;
      height: 130px;
      background: rgba(103, 194, 58, 0.15);
      animation-delay: 0.3s;
    }
    
    .circle-3 {
      width: 80px;
      height: 80px;
      background: rgba(103, 194, 58, 0.25);
      animation-delay: 0.6s;
    }
    
    .main-icon {
      font-size: 48px;
      color: #67C23A;
      z-index: 1;
    }
  }
}

@keyframes pulse {
  0%, 100% {
    transform: scale(1);
    opacity: 1;
  }
  50% {
    transform: scale(1.08);
    opacity: 0.8;
  }
}

.stats-section {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 24px;
  margin-bottom: 40px;
  
  .stat-card {
    background: #fff;
    border-radius: 16px;
    padding: 28px;
    display: flex;
    align-items: center;
    gap: 20px;
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.04);
    transition: all 0.3s ease;
    
    &:hover {
      transform: translateY(-4px);
      box-shadow: 0 8px 30px rgba(0, 0, 0, 0.08);
    }
    
    .stat-icon {
      width: 56px;
      height: 56px;
      border-radius: 14px;
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 24px;
      
      &.flow-icon {
        background: linear-gradient(135deg, rgba(103, 194, 58, 0.15), rgba(103, 194, 58, 0.05));
        color: #67C23A;
      }
      
      &.active-icon {
        background: linear-gradient(135deg, rgba(64, 158, 255, 0.15), rgba(64, 158, 255, 0.05));
        color: #409EFF;
      }
      
      &.run-icon {
        background: linear-gradient(135deg, rgba(230, 162, 60, 0.15), rgba(230, 162, 60, 0.05));
        color: #E6A23C;
      }
    }
    
    .stat-info {
      display: flex;
      flex-direction: column;
      
      .stat-value {
        font-size: 32px;
        font-weight: 700;
        color: #1a1f2c;
        line-height: 1.2;
      }
      
      .stat-label {
        font-size: 14px;
        color: #909399;
        margin-top: 4px;
      }
    }
  }
}

.quick-actions {
  .section-title {
    font-size: 20px;
    font-weight: 600;
    color: #1a1f2c;
    margin: 0 0 20px 0;
  }
  
  .action-cards {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 20px;
    
    .action-card {
      background: #fff;
      border-radius: 16px;
      padding: 28px;
      display: flex;
      align-items: center;
      gap: 20px;
      cursor: pointer;
      box-shadow: 0 4px 20px rgba(0, 0, 0, 0.04);
      transition: all 0.3s ease;
      border: 2px solid transparent;
      
      &:hover {
        border-color: #67C23A;
        transform: translateY(-2px);
        box-shadow: 0 8px 30px rgba(103, 194, 58, 0.12);
        
        .arrow-icon {
          transform: translateX(4px);
          color: #67C23A;
        }
      }
      
      .action-icon {
        width: 52px;
        height: 52px;
        border-radius: 12px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 22px;
        flex-shrink: 0;
        
        &.create-icon {
          background: linear-gradient(135deg, #67C23A, #85ce61);
          color: #fff;
        }
        
        &.list-icon {
          background: linear-gradient(135deg, #1a1f2c, #2d3548);
          color: #fff;
        }
      }
      
      .action-content {
        flex: 1;
        
        h3 {
          font-size: 16px;
          font-weight: 600;
          color: #1a1f2c;
          margin: 0 0 6px 0;
        }
        
        p {
          font-size: 13px;
          color: #909399;
          margin: 0;
        }
      }
      
      .arrow-icon {
        font-size: 20px;
        color: #c0c4cc;
        transition: all 0.3s ease;
      }
    }
  }
}

// 响应式适配
@media (max-width: 1200px) {
  .stats-section {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 768px) {
  .home-container {
    padding: 20px;
  }
  
  .welcome-section {
    flex-direction: column;
    text-align: center;
    padding: 32px 24px;
    
    .welcome-illustration {
      margin-top: 24px;
    }
  }
  
  .stats-section {
    grid-template-columns: 1fr;
  }
  
  .quick-actions .action-cards {
    grid-template-columns: 1fr;
  }
}
</style>

