<template>
  <div class="node-config-drawer">
    <el-form
      :model="formData"
      label-width="120px"
      label-position="left"
    >
      <el-form-item label="节点名称">
        <el-input v-model="formData.name" />
      </el-form-item>

      <!-- 根据节点类型动态渲染配置项 -->
      <template v-if="nodeType === 'schedule-once'">
        <el-form-item label="任务开始时间" required>
          <el-date-picker
            v-model="formData.startTime"
            type="datetime"
            placeholder="选择开始时间"
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="任务结束时间" required>
          <el-date-picker
            v-model="formData.endTime"
            type="datetime"
            placeholder="选择结束时间"
            style="width: 100%"
          />
        </el-form-item>
      </template>

      <!-- 其他节点类型的配置项可以在这里扩展 -->
    </el-form>

    <div class="drawer-footer">
      <el-button @click="handleCancel">{{ $t('common.cancel') }}</el-button>
      <el-button type="primary" @click="handleSave">{{ $t('common.save') }}</el-button>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useFlowStore } from '@/stores/flowStore'
import { ElMessage } from 'element-plus'

const props = defineProps({
  nodeId: {
    type: String,
    default: null
  }
})

const emit = defineEmits(['config-saved'])

const flowStore = useFlowStore()
const formData = ref({
  name: '',
  startTime: null,
  endTime: null
})

// 获取节点类型
const nodeType = computed(() => {
  if (!flowStore.graphData || !props.nodeId) return null
  const node = flowStore.graphData.nodes?.find(n => n.id === props.nodeId)
  return node?.properties?.triggerType || node?.type
})

// 加载节点配置
const loadNodeConfig = () => {
  if (!flowStore.graphData || !props.nodeId) return

  const node = flowStore.graphData.nodes?.find(n => n.id === props.nodeId)
  if (node) {
    formData.value.name = node.data?.metadata?.name || ''
    if (node.data?.spec?.form) {
      Object.assign(formData.value, node.data.spec.form)
    }
  }
}

// 处理保存
const handleSave = () => {
  // 验证必填项
  if (nodeType.value === 'schedule-once') {
    if (!formData.value.startTime || !formData.value.endTime) {
      ElMessage.warning('请填写完整的配置信息')
      return
    }
  }

  // 更新 graphData 中的节点配置
  if (flowStore.graphData && props.nodeId) {
    const node = flowStore.graphData.nodes?.find(n => n.id === props.nodeId)
    if (node) {
      if (!node.data) node.data = {}
      if (!node.data.spec) node.data.spec = {}
      if (!node.data.metadata) node.data.metadata = {}

      node.data.metadata.name = formData.value.name
      node.data.spec.form = {
        startTime: formData.value.startTime,
        endTime: formData.value.endTime
      }

      flowStore.setGraphData(flowStore.graphData)
      ElMessage.success('配置保存成功')
      emit('config-saved')
    }
  }
}

// 处理取消
const handleCancel = () => {
  emit('config-saved')
}

onMounted(() => {
  loadNodeConfig()
})
</script>

<style scoped lang="scss">
.node-config-drawer {
  padding: 20px;

  .drawer-footer {
    margin-top: 30px;
    display: flex;
    justify-content: flex-end;
    gap: 10px;
  }
}
</style>

