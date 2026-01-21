import { defineStore } from 'pinia'
import { ref } from 'vue'

export const useFlowStore = defineStore('flow', () => {
  // 当前工作流 ID
  const workflowId = ref(null)
  
  // 当前流程类型
  const flowType = ref('schedule_once')
  
  // 当前的 graphData
  const graphData = ref(null)
  
  // 当前正在编辑的节点配置
  const currentNodeSpec = ref(null)
  
  // 当前选中的节点 ID
  const selectedNodeId = ref(null)
  
  // 设置工作流 ID
  function setWorkflowId(id) {
    workflowId.value = id
  }
  
  // 设置流程类型
  function setFlowType(type) {
    flowType.value = type
  }
  
  // 设置 graphData
  function setGraphData(data) {
    graphData.value = data
  }
  
  // 设置当前节点配置
  function setCurrentNodeSpec(spec) {
    currentNodeSpec.value = spec
  }
  
  // 设置选中的节点 ID
  function setSelectedNodeId(nodeId) {
    selectedNodeId.value = nodeId
  }
  
  // 重置状态
  function reset() {
    workflowId.value = null
    flowType.value = 'schedule_once'
    graphData.value = null
    currentNodeSpec.value = null
    selectedNodeId.value = null
  }
  
  return {
    workflowId,
    flowType,
    graphData,
    currentNodeSpec,
    selectedNodeId,
    setWorkflowId,
    setFlowType,
    setGraphData,
    setCurrentNodeSpec,
    setSelectedNodeId,
    reset
  }
})

