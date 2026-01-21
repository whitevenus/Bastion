<template>
  <div class="trigger-selector-overlay">
    <div class="trigger-selector">
      <h2 class="selector-title">{{ $t('trigger.title') }}</h2>
      <div class="trigger-options">
        <div
          v-for="trigger in triggerOptions"
          :key="trigger.id"
          class="trigger-card"
          @click="handleSelect(trigger)"
        >
          <el-icon class="trigger-icon">
            <component :is="getIcon(trigger.icon)" />
          </el-icon>
          <div class="trigger-name">{{ trigger.name }}</div>
          <div class="trigger-desc">{{ trigger.description }}</div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import * as ElementPlusIconsVue from '@element-plus/icons-vue'

const emit = defineEmits(['trigger-selected'])

const triggerOptions = ref([
  {
    id: 'schedule-once',
    name: '定时型-单次',
    icon: 'Clock',
    description: '在指定时间执行一次'
  },
  {
    id: 'schedule-recurring',
    name: '定时型-循环',
    icon: 'Refresh',
    description: '按周期重复执行'
  },
  {
    id: 'event',
    name: '事件型',
    icon: 'Bell',
    description: '基于事件触发'
  },
  {
    id: 'manual',
    name: '手动触发',
    icon: 'Pointer',
    description: '手动启动流程'
  }
])

// 获取图标组件
const getIcon = (iconName) => {
  return ElementPlusIconsVue[iconName] || ElementPlusIconsVue['QuestionFilled']
}

// 处理选择
const handleSelect = (trigger) => {
  emit('trigger-selected', trigger.id)
}
</script>

<style scoped lang="scss">
.trigger-selector-overlay {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 1000;

  .trigger-selector {
    background: #fff;
    border-radius: 8px;
    padding: 40px;
    min-width: 600px;
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.15);

    .selector-title {
      text-align: center;
      margin-bottom: 30px;
      font-size: 24px;
      font-weight: 500;
      color: #303133;
    }

    .trigger-options {
      display: grid;
      grid-template-columns: repeat(2, 1fr);
      gap: 20px;

      .trigger-card {
        padding: 30px;
        border: 2px solid #e4e7ed;
        border-radius: 8px;
        text-align: center;
        cursor: pointer;
        transition: all 0.3s;

        &:hover {
          border-color: var(--primary-color);
          background: #f0f9ff;
          transform: translateY(-2px);
          box-shadow: 0 4px 12px rgba(103, 194, 58, 0.2);
        }

        .trigger-icon {
          font-size: 48px;
          color: var(--primary-color);
          margin-bottom: 15px;
        }

        .trigger-name {
          font-size: 18px;
          font-weight: 500;
          color: #303133;
          margin-bottom: 8px;
        }

        .trigger-desc {
          font-size: 14px;
          color: #909399;
        }
      }
    }
  }
}
</style>

