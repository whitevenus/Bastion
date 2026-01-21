<template>
  <div class="node-palette">
    <div class="palette-header">
      <h3>节点面板</h3>
    </div>
    <div class="palette-content">
      <div
        v-for="node in nodeList"
        :key="node.id"
        class="node-item"
        :draggable="true"
        @dragstart="handleDragStart($event, node)"
      >
        <el-icon class="node-icon">
          <component :is="getIcon(node.icon)" />
        </el-icon>
        <span class="node-name">{{ node.name }}</span>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { fetchNodes } from '@/api/flow'
import * as ElementPlusIconsVue from '@element-plus/icons-vue'

const emit = defineEmits(['node-select'])

const nodeList = ref([])

// 获取图标组件
const getIcon = (iconName) => {
  return ElementPlusIconsVue[iconName] || ElementPlusIconsVue['QuestionFilled']
}

// 加载节点列表
const loadNodes = async () => {
  try {
    const response = await fetchNodes()
    nodeList.value = response.data || []
  } catch (error) {
    console.error('加载节点列表失败', error)
    // 使用默认 Mock 数据
    nodeList.value = [
      {
        id: 'trigger-schedule-once',
        type: 'trigger',
        name: '定时型-单次',
        icon: 'Clock',
        category: 'trigger'
      },
      {
        id: 'action-send-email',
        type: 'action',
        name: '发送邮件',
        icon: 'Message',
        category: 'action'
      }
    ]
  }
}

// 处理拖拽开始
const handleDragStart = (event, node) => {
  event.dataTransfer.setData('node', JSON.stringify(node))
  emit('node-select', node)
}

onMounted(() => {
  loadNodes()
})
</script>

<style scoped lang="scss">
.node-palette {
  height: 100%;
  display: flex;
  flex-direction: column;

  .palette-header {
    padding: 15px;
    border-bottom: 1px solid #e4e7ed;

    h3 {
      margin: 0;
      font-size: 16px;
      font-weight: 500;
      color: #303133;
    }
  }

  .palette-content {
    flex: 1;
    padding: 10px;
    overflow-y: auto;

    .node-item {
      display: flex;
      align-items: center;
      padding: 12px;
      margin-bottom: 8px;
      background: #f5f7fa;
      border: 1px solid #e4e7ed;
      border-radius: 4px;
      cursor: move;
      transition: all 0.3s;

      &:hover {
        background: #ecf5ff;
        border-color: var(--primary-color);
      }

      .node-icon {
        font-size: 18px;
        margin-right: 10px;
        color: var(--primary-color);
      }

      .node-name {
        font-size: 14px;
        color: #303133;
      }
    }
  }
}
</style>

