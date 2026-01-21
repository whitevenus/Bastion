<template>
  <div class="flow-designer">
    <!-- 顶部导航栏 -->
    <header class="designer-header">
      <div class="header-left">
        <el-button 
          class="back-btn" 
          :icon="ArrowLeft" 
          text 
          @click="handleBack"
        />
        <div class="name-wrapper">
          <el-input
            v-if="isEditingName"
            ref="nameInputRef"
            v-model="canvasName"
            class="name-input"
            :placeholder="$t('canvas.defaultName')"
            @blur="finishEditName"
            @keyup.enter="finishEditName"
          />
          <div v-else class="name-display" @click="startEditName">
            <span class="canvas-name">{{ canvasName || $t('canvas.defaultName') }}</span>
            <el-icon class="edit-icon"><Edit /></el-icon>
          </div>
        </div>
      </div>
      <div class="header-right">
        <el-button @click="handleSaveDraft">{{ $t('flow.saveDraft') }}</el-button>
        <el-button type="primary" @click="handlePublish">{{ $t('flow.publish') }}</el-button>
      </div>
    </header>

    <!-- 主内容区 -->
    <div class="designer-body">
      <!-- 左侧节点面板 -->
      <aside class="node-panel">
        <div class="panel-header">
          <span>{{ $t('nodePanel.title') }}</span>
        </div>
        <div class="panel-content">
          <div
            v-for="node in nodeList"
            :key="node.type"
            class="node-item"
            @mousedown="handleNodeMouseDown($event, node)"
          >
            <div class="node-icon" :style="{ background: node.color }">
              <el-icon><component :is="node.icon" /></el-icon>
            </div>
            <span class="node-name">{{ node.name }}</span>
          </div>
        </div>
        <div class="panel-footer">
          <el-icon><InfoFilled /></el-icon>
          <span>{{ $t('nodePanel.dragTip') }}</span>
        </div>
      </aside>

      <!-- 中央画布区 -->
      <main 
        class="canvas-area"
        @drop="handleDrop"
        @dragover="handleDragOver"
      >
        <div ref="canvasRef" class="canvas-container"></div>
        <!-- 画布为空时的提示 -->
        <div v-if="!hasNodes" class="empty-canvas">
          <el-icon class="empty-icon"><Promotion /></el-icon>
          <p>{{ $t('canvas.emptyTip') }}</p>
          <span>{{ $t('canvas.dragNodeTip') }}</span>
        </div>
        <!-- 删除提示 -->
        <div v-if="selectedNodeId" class="delete-hint">
          <el-icon><Delete /></el-icon>
          <span>{{ $t('canvas.deleteHint') }}</span>
        </div>
      </main>
    </div>

    <!-- 右侧配置抽屉 -->
    <el-drawer
      v-model="drawerVisible"
      :title="currentNodeConfig?.title || $t('node.config')"
      :size="560"
      direction="rtl"
      :show-close="true"
      @close="handleDrawerClose"
    >
      <!-- 进入设置配置 - 步骤1 -->
      <EntryConditionConfig
        v-if="drawerVisible && currentNodeConfig?.type === 'entry-settings' && currentNodeConfig?.step === 1"
        :initial-data="entryConditionConfig"
        @save="handleEntryConditionSave"
        @cancel="handleDrawerClose"
      />
      <!-- 进入设置配置 - 步骤2 -->
      <AudienceConfig
        v-if="drawerVisible && currentNodeConfig?.type === 'entry-settings' && currentNodeConfig?.step === 2"
        :initial-data="audienceConfig"
        @save="handleAudienceSave"
        @back="handleBackToStep1"
      />
      <!-- 延时设置配置 -->
      <DelaySettingsConfig
        v-if="drawerVisible && currentNodeConfig?.type === 'delay-settings'"
        :initial-data="delayConfigs[currentNodeConfig?.nodeId] || {}"
        @save="handleDelaySave"
        @cancel="handleDrawerClose"
      />
      <!-- 短信通知配置 -->
      <SmsNotificationConfig
        v-if="drawerVisible && currentNodeConfig?.type === 'sms-notification'"
        :initial-data="smsConfigs[currentNodeConfig?.nodeId] || {}"
        @save="handleSmsSave"
        @cancel="handleDrawerClose"
      />
    </el-drawer>

    <!-- 右键菜单 -->
    <div 
      v-if="contextMenuVisible" 
      class="context-menu"
      :style="{ left: contextMenuPos.x + 'px', top: contextMenuPos.y + 'px' }"
    >
      <div class="menu-item" @click="handleEditNode">
        <el-icon><Edit /></el-icon>
        <span>{{ $t('contextMenu.edit') }}</span>
      </div>
      <div class="menu-item danger" @click="handleDeleteNode">
        <el-icon><Delete /></el-icon>
        <span>{{ $t('contextMenu.delete') }}</span>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onBeforeUnmount, nextTick } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { ElMessage, ElMessageBox } from 'element-plus'
import LogicFlow from '@logicflow/core'
import '@logicflow/core/dist/style/index.css'
import { ArrowLeft, Edit, Promotion, User, Setting, Plus, Delete, InfoFilled, Clock, Message } from '@element-plus/icons-vue'
import { useFlowStore } from '@/stores/flowStore'
import { getFlowDetail, saveFlow, publishFlow } from '@/api/flow'
import EntryConditionConfig from '@/components/EntryConditionConfig.vue'
import AudienceConfig from '@/components/AudienceConfig.vue'
import DelaySettingsConfig from '@/components/DelaySettingsConfig.vue'
import SmsNotificationConfig from '@/components/SmsNotificationConfig.vue'
import { registerAllNodes } from '@/utils/logicflow-nodes'

const { t } = useI18n()
const route = useRoute()
const router = useRouter()
const flowStore = useFlowStore()

// 画布相关
const canvasRef = ref(null)
let lf = null

// 基础状态
const canvasName = ref('')
const isEditingName = ref(false)
const nameInputRef = ref(null)
const drawerVisible = ref(false)
const currentNodeConfig = ref(null)
const hasNodes = ref(false)

// 右键菜单
const contextMenuVisible = ref(false)
const contextMenuPos = ref({ x: 0, y: 0 })
const contextMenuNodeId = ref(null)

// 进入条件配置
const entryConditionConfig = ref({
  configured: false,
  flowType: 'schedule_once',
  entryDate: '',
  entryTime: '09:00'
})

// 受众用户配置
const audienceConfig = ref({
  configured: false,
  propertyEnabled: false,
  propertyConditions: [],
  behaviorEnabled: true,
  behaviorConditions: [],
  sequenceEnabled: false,
  sequenceConditions: [],
  conditionCount: 0
})

// 延时设置配置 (按节点ID存储)
const delayConfigs = ref({})

// 短信通知配置 (按节点ID存储)
const smsConfigs = ref({})

// 当前选中的节点ID
const selectedNodeId = ref(null)

// 当前拖拽的节点
const draggingNode = ref(null)

// 节点列表
const nodeList = computed(() => [
  {
    type: 'entry-settings',
    name: t('nodePanel.entrySettings'),
    icon: 'Promotion',
    color: 'linear-gradient(135deg, #67C23A 0%, #85ce61 100%)',
    category: 'entry'
  },
  {
    type: 'delay-settings',
    name: t('nodePanel.delaySettings'),
    icon: 'Clock',
    color: 'linear-gradient(135deg, #E6A23C 0%, #F5BA4F 100%)',
    category: 'action'
  },
  {
    type: 'sms-notification',
    name: t('nodePanel.smsNotification'),
    icon: 'Message',
    color: 'linear-gradient(135deg, #409EFF 0%, #66b1ff 100%)',
    category: 'notification'
  }
])

// 获取流程类型标签
const getFlowTypeLabel = (type) => {
  const labels = {
    schedule_once: t('entryConfig.scheduleOnce'),
    schedule_repeat: t('entryConfig.scheduleRepeat'),
    trigger_complete_a: t('entryConfig.triggerCompleteA'),
    trigger_complete_a_not_b: t('entryConfig.triggerCompleteANotB')
  }
  return labels[type] || type
}

// 初始化 LogicFlow
const initLogicFlow = () => {
  if (!canvasRef.value) return Promise.resolve()

  return new Promise((resolve) => {
    lf = new LogicFlow({
      container: canvasRef.value,
      grid: {
        size: 20,
        visible: true,
        type: 'dot',
        config: {
          color: '#e8e8e8'
        }
      },
      background: {
        backgroundColor: '#f8f9fa'
      },
      keyboard: {
        enabled: true
      },
      edgeType: 'polyline',
      style: {
        rect: {
          radius: 8
        },
        polyline: {
          stroke: '#67C23A',
          strokeWidth: 2
        }
      }
    })

    // 注册所有自定义节点
    registerAllNodes(lf)

    // 监听节点点击
    lf.on('node:click', ({ data }) => {
      selectedNodeId.value = data.id
      hideContextMenu()
    })

    // 监听节点双击 - 打开配置
    lf.on('node:dbclick', ({ data }) => {
      selectedNodeId.value = data.id
      openNodeConfig(data)
    })

    // 监听节点右键
    lf.on('node:contextmenu', ({ data, e }) => {
      e.preventDefault()
      selectedNodeId.value = data.id
      contextMenuNodeId.value = data.id
      showContextMenu(e.clientX, e.clientY)
    })

    // 监听画布点击 - 取消选中
    lf.on('blank:click', () => {
      selectedNodeId.value = null
      hideContextMenu()
    })

    // 监听节点通过 dnd 添加
    lf.on('node:dnd-add', ({ data }) => {
      hasNodes.value = true
      selectedNodeId.value = data.id
      // 打开配置
      openNodeConfig(data)
    })

    // 监听节点添加
    lf.on('node:add', () => {
      updateHasNodes()
    })

    // 监听节点删除
    lf.on('node:delete', () => {
      updateHasNodes()
    })

    // 监听画布变化
    lf.on('graph:rendered', () => {
      updateHasNodes()
    })

    lf.render({})

    // 添加键盘监听
    document.addEventListener('keydown', handleKeyDown)
    document.addEventListener('click', handleGlobalClick)
    
    // 等待下一帧确保渲染完成
    nextTick(() => {
      resolve()
    })
  })
}

// 更新是否有节点
const updateHasNodes = () => {
  const graphData = lf?.getGraphData()
  hasNodes.value = graphData?.nodes && graphData.nodes.length > 0
}

// 显示右键菜单
const showContextMenu = (x, y) => {
  contextMenuPos.value = { x, y }
  contextMenuVisible.value = true
}

// 隐藏右键菜单
const hideContextMenu = () => {
  contextMenuVisible.value = false
  contextMenuNodeId.value = null
}

// 全局点击隐藏右键菜单
const handleGlobalClick = (e) => {
  if (!e.target.closest('.context-menu')) {
    hideContextMenu()
  }
}

// 键盘事件处理
const handleKeyDown = (e) => {
  // Delete 或 Backspace 删除选中节点
  if ((e.key === 'Delete' || e.key === 'Backspace') && selectedNodeId.value) {
    // 避免在输入框中触发
    if (e.target.tagName === 'INPUT' || e.target.tagName === 'TEXTAREA') {
      return
    }
    e.preventDefault()
    confirmDeleteNode(selectedNodeId.value)
  }
}

// 节点鼠标按下 - 开始拖拽
const handleNodeMouseDown = (event, node) => {
  // 检查是否已存在进入设置节点（进入设置节点只能有一个）
  if (node.type === 'entry-settings') {
    const graphData = lf?.getGraphData()
    const existingEntry = graphData?.nodes?.find(n => n.type === 'entry-settings')
    if (existingEntry) {
      ElMessage.warning(t('canvas.entrySettingsExists'))
      return
    }
  }

  draggingNode.value = node
  
  // 使用 LogicFlow 的 dnd 功能
  lf?.dnd.startDrag({
    type: node.type,
    properties: {
      nodeType: node.type,
      name: node.name,
      configured: false
    }
  })
}

// 允许拖拽放置
const handleDragOver = (event) => {
  event.preventDefault()
}

// 处理拖拽放置
const handleDrop = (event) => {
  event.preventDefault()
  
  if (!draggingNode.value || !lf) return
  
  const node = draggingNode.value
  
  // 获取画布容器的位置
  const canvasRect = canvasRef.value.getBoundingClientRect()
  
  // 计算相对于画布的位置
  const x = event.clientX - canvasRect.left
  const y = event.clientY - canvasRect.top
  
  // 转换为画布坐标
  const canvasPos = lf.getPointByClient(event.clientX, event.clientY)
  
  // 添加节点
  const newNode = lf.addNode({
    type: node.type,
    x: canvasPos.x,
    y: canvasPos.y,
    properties: {
      nodeType: node.type,
      name: node.name,
      configured: false
    }
  })
  
  // 更新状态
  hasNodes.value = true
  selectedNodeId.value = newNode.id
  draggingNode.value = null
  
  // 打开配置
  openNodeConfig(newNode)
}

// 打开节点配置
const openNodeConfig = (nodeData) => {
  if (nodeData.type === 'entry-settings') {
    currentNodeConfig.value = {
      nodeId: nodeData.id,
      type: 'entry-settings',
      title: t('canvas.entrySettings'),
      step: entryConditionConfig.value.configured ? 2 : 1
    }
    drawerVisible.value = true
  } else if (nodeData.type === 'delay-settings') {
    currentNodeConfig.value = {
      nodeId: nodeData.id,
      type: 'delay-settings',
      title: t('delayConfig.title')
    }
    drawerVisible.value = true
  } else if (nodeData.type === 'sms-notification') {
    currentNodeConfig.value = {
      nodeId: nodeData.id,
      type: 'sms-notification',
      title: t('smsConfig.title')
    }
    drawerVisible.value = true
  }
}

// 右键菜单 - 编辑节点
const handleEditNode = () => {
  if (!contextMenuNodeId.value) return
  const nodeData = lf?.getNodeDataById(contextMenuNodeId.value)
  if (nodeData) {
    openNodeConfig(nodeData)
  }
  hideContextMenu()
}

// 右键菜单 - 删除节点
const handleDeleteNode = () => {
  if (!contextMenuNodeId.value) return
  confirmDeleteNode(contextMenuNodeId.value)
  hideContextMenu()
}

// 确认删除节点
const confirmDeleteNode = async (nodeId) => {
  try {
    await ElMessageBox.confirm(
      t('message.confirmDeleteNode'),
      t('message.deleteTitle'),
      {
        confirmButtonText: t('common.confirm'),
        cancelButtonText: t('common.cancel'),
        type: 'warning'
      }
    )
    
    // 删除节点
    lf?.deleteNode(nodeId)
    
    // 如果是进入设置节点，清空配置
    const nodeData = lf?.getNodeDataById(nodeId)
    if (nodeData?.type === 'entry-settings') {
      entryConditionConfig.value = {
        configured: false,
        flowType: 'schedule_once',
        entryDate: '',
        entryTime: '09:00'
      }
      audienceConfig.value = {
        configured: false,
        propertyEnabled: false,
        propertyConditions: [],
        behaviorEnabled: true,
        behaviorConditions: [],
        sequenceEnabled: false,
        sequenceConditions: [],
        conditionCount: 0
      }
    }
    
    // 更新状态
    selectedNodeId.value = null
    updateHasNodes()
    ElMessage.success(t('message.deleteSuccess'))
  } catch {
    // 用户取消
  }
}

// 进入条件保存
const handleEntryConditionSave = (data) => {
  entryConditionConfig.value = {
    ...data,
    configured: true
  }
  ElMessage.success(t('message.entryConditionSaved'))
  currentNodeConfig.value.step = 2
  
  // 更新节点显示
  updateNodeDisplay()
}

// 返回步骤1
const handleBackToStep1 = () => {
  currentNodeConfig.value.step = 1
}

// 受众用户保存
const handleAudienceSave = (data) => {
  audienceConfig.value = {
    ...data,
    configured: true
  }
  drawerVisible.value = false
  ElMessage.success(t('message.audienceSaved'))
  
  // 更新节点显示
  updateNodeDisplay()
}

// 延时设置保存
const handleDelaySave = (data) => {
  const nodeId = currentNodeConfig.value?.nodeId
  if (!nodeId) return
  
  delayConfigs.value[nodeId] = {
    ...data,
    configured: true
  }
  
  // 更新节点属性
  lf?.setProperties(nodeId, {
    configured: true,
    actionType: data.actionType,
    delayValue: data.delayValue,
    delayUnit: data.delayUnit,
    sendAction: data.sendAction
  })
  
  drawerVisible.value = false
  ElMessage.success(t('message.delaySaved'))
}

// 短信通知保存
const handleSmsSave = (data) => {
  const nodeId = currentNodeConfig.value?.nodeId
  if (!nodeId) return
  
  smsConfigs.value[nodeId] = {
    ...data,
    configured: true
  }
  
  // 更新节点属性
  lf?.setProperties(nodeId, {
    configured: true,
    channel: data.channel,
    configType: data.configType,
    content: data.content,
    templateId: data.templateId
  })
  
  drawerVisible.value = false
  ElMessage.success(t('message.smsSaved'))
}

// 更新节点显示状态
const updateNodeDisplay = () => {
  if (!selectedNodeId.value || !lf) return
  
  const isConfigured = entryConditionConfig.value.configured && audienceConfig.value.configured
  
  lf.setProperties(selectedNodeId.value, {
    configured: isConfigured,
    flowType: entryConditionConfig.value.flowType,
    flowTypeLabel: getFlowTypeLabel(entryConditionConfig.value.flowType),
    entryCondition: entryConditionConfig.value,
    audience: audienceConfig.value
  })
}

// 关闭抽屉
const handleDrawerClose = () => {
  drawerVisible.value = false
  currentNodeConfig.value = null
}

// 开始编辑名称
const startEditName = () => {
  isEditingName.value = true
  nextTick(() => {
    nameInputRef.value?.focus()
  })
}

// 完成编辑名称
const finishEditName = () => {
  isEditingName.value = false
  if (!canvasName.value.trim()) {
    canvasName.value = ''
  }
}

// 返回
const handleBack = () => {
  router.push('/flows').catch(err => {
    console.error('Router push error:', err)
  })
}

// 保存草稿
const handleSaveDraft = async () => {
  try {
    const graphData = lf?.getGraphData()
    
    // 从画布数据中提取开始节点类型
    let flowType = null
    if (graphData?.nodes && graphData.nodes.length > 0) {
      // 查找开始节点（entry-settings类型）
      const entryNode = graphData.nodes.find(n => n.type === 'entry-settings')
      if (entryNode?.properties?.flowType) {
        flowType = entryNode.properties.flowType
      }
    }
    
    // 构建完整的画布数据
    const draft = {
      name: canvasName.value,
      graphData
    }
    
    // 如果有类型，添加到draft中
    if (flowType) {
      draft.type = flowType
    }
    
    // 获取当前画布ID（必须传id，让后端识别画布）
    const flowId = route.params.id
    
    // 构建保存数据，总是传id（即使是临时ID也要传，让后端识别）
    const saveData = {
      id: flowId, // 总是传id，让后端识别画布
      name: canvasName.value,
      description: '',
      type: flowType, // 类型由开始节点决定，如果为空则不传
      tags: ['General'],
      draft: {
        ...draft,
        id: flowId // draft中也包含id
      }
    }
    
    const result = await saveFlow(saveData)
    
    // 如果后端返回了新的ID（说明是临时ID被替换为真实UUID），更新路由
    if (result?.id && result.id !== flowId) {
      router.replace(`/designer/${result.id}`)
    }
    
    ElMessage.success(t('message.saveDraftSuccess'))
  } catch (error) {
    // 错误已在 request 拦截器中处理
  }
}

// 发布
const handlePublish = async () => {
  if (!canvasName.value.trim()) {
    ElMessage.warning(t('message.pleaseEnterName'))
    startEditName()
    return
  }
  
  const isConfigured = entryConditionConfig.value.configured && audienceConfig.value.configured
  if (!isConfigured) {
    ElMessage.warning(t('message.pleaseConfigureEntry'))
    return
  }
  
  try {
    // 先保存草稿
    const graphData = lf?.getGraphData()
    
    // 从画布数据中提取开始节点类型
    let flowType = null
    if (graphData?.nodes && graphData.nodes.length > 0) {
      // 查找开始节点（entry-settings类型）
      const entryNode = graphData.nodes.find(n => n.type === 'entry-settings')
      if (entryNode?.properties?.flowType) {
        flowType = entryNode.properties.flowType
      }
    }
    
    const draft = {
      name: canvasName.value,
      graphData
    }
    
    // 如果有类型，添加到draft中
    if (flowType) {
      draft.type = flowType
    }
    
    // 获取当前画布ID（必须传id，让后端识别画布）
    const flowId = route.params.id
    
    // 构建保存数据，总是传id（即使是临时ID也要传，让后端识别）
    const saveData = {
      id: flowId, // 总是传id，让后端识别画布
      name: canvasName.value,
      description: '',
      type: flowType, // 类型由开始节点决定，如果为空则不传
      tags: ['General'],
      draft: {
        ...draft,
        id: flowId // draft中也包含id
      }
    }
    
    // 保存画布
    const result = await saveFlow(saveData)
    
    // 如果后端返回了新的ID（说明是临时ID被替换为真实UUID），更新路由
    let finalFlowId = flowId
    if (result?.id && result.id !== flowId) {
      finalFlowId = result.id
      router.replace(`/designer/${finalFlowId}`)
    } else if (result?.id) {
      finalFlowId = result.id
    }
    
    // 再发布
    await publishFlow(finalFlowId)
    ElMessage.success(t('message.publishSuccess'))
  } catch (error) {
    // 错误已在 request 拦截器中处理
  }
}

// 加载画布详情
const loadCanvasDetail = async () => {
  const flowId = route.params.id
  
  // 判断是否是临时ID（以flow_开头的时间戳格式）
  const isTempId = flowId && flowId.startsWith('flow_') && /^flow_\d+$/.test(flowId)
  
  // 如果是临时ID，不调用后端接口，直接初始化空画布
  if (isTempId) {
    // 从路由参数中获取画布名称（创建时传递的）
    const nameFromQuery = route.query.name
    canvasName.value = nameFromQuery || '新画布'
    flowStore.setFlowType('schedule_once')
    flowStore.setWorkflowId(flowId)
    // 如果是新创建的画布，自动进入编辑名称状态
    if (nameFromQuery) {
      isEditingName.value = true
      nextTick(() => {
        nameInputRef.value?.focus()
      })
    }
    return
  }
  
  try {
    const data = await getFlowDetail(flowId)
    canvasName.value = data?.name || ''
    flowStore.setFlowType(data?.type || 'schedule_once')
    
    // 从 draft 中加载画布数据
    const draft = data?.draft || {}
    if (draft.graphData && lf) {
      // 渲染画布数据
      lf.render(draft.graphData)
      updateHasNodes()
      
      // 从节点属性中恢复配置数据
      const nodes = draft.graphData.nodes || []
      
      // 恢复进入设置节点的配置
      const entryNode = nodes.find(n => n.type === 'entry-settings')
      if (entryNode?.properties) {
        if (entryNode.properties.entryCondition) {
          entryConditionConfig.value = {
            ...entryConditionConfig.value,
            ...entryNode.properties.entryCondition
          }
        }
        if (entryNode.properties.audience) {
          audienceConfig.value = {
            ...audienceConfig.value,
            ...entryNode.properties.audience
          }
        }
      }
      
      // 恢复延时设置节点的配置
      nodes.filter(n => n.type === 'delay-settings').forEach(node => {
        if (node.properties && node.id) {
          delayConfigs.value[node.id] = {
            configured: node.properties.configured || false,
            actionType: node.properties.actionType,
            delayValue: node.properties.delayValue,
            delayUnit: node.properties.delayUnit,
            sendAction: node.properties.sendAction
          }
        }
      })
      
      // 恢复短信通知节点的配置
      nodes.filter(n => n.type === 'sms-notification').forEach(node => {
        if (node.properties && node.id) {
          smsConfigs.value[node.id] = {
            configured: node.properties.configured || false,
            channel: node.properties.channel,
            configType: node.properties.configType,
            content: node.properties.content,
            templateId: node.properties.templateId
          }
        }
      })
    } else if (!draft.graphData) {
      // 如果没有画布数据，说明是新创建的画布
      canvasName.value = canvasName.value || ''
      isEditingName.value = true
      nextTick(() => {
        nameInputRef.value?.focus()
      })
    }
    
    flowStore.setWorkflowId(flowId)
  } catch (error) {
    // 如果获取失败，可能是新创建的画布
    console.error('Failed to load flow detail:', error)
    canvasName.value = ''
    flowStore.setWorkflowId(flowId)
    isEditingName.value = true
    nextTick(() => {
      nameInputRef.value?.focus()
    })
  }
}

onMounted(async () => {
  await nextTick()
  // 先初始化 LogicFlow，等待完成后再加载数据
  await initLogicFlow()
  await loadCanvasDetail()
})

onBeforeUnmount(() => {
  document.removeEventListener('keydown', handleKeyDown)
  document.removeEventListener('click', handleGlobalClick)
  // LogicFlow 清理
  if (lf) {
    // 清除所有事件监听
    lf.off('node:click')
    lf.off('node:dbclick')
    lf.off('node:contextmenu')
    lf.off('blank:click')
    lf.off('node:dnd-add')
    lf.off('node:add')
    lf.off('node:delete')
    lf.off('graph:rendered')
    lf = null
  }
})
</script>

<style scoped lang="scss">
.flow-designer {
  width: 100%;
  height: 100%;
  min-height: 100%;
  display: flex;
  flex-direction: column;
  background: #f0f2f5;
}

.designer-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 20px;
  height: 56px;
  background: #fff;
  border-bottom: 1px solid #e8e8e8;
  flex-shrink: 0;
  z-index: 10;

  .header-left {
    display: flex;
    align-items: center;
    gap: 8px;

    .back-btn {
      padding: 8px;
      color: #606266;
      
      &:hover {
        color: #67C23A;
        background: rgba(103, 194, 58, 0.1);
      }
    }

    .name-wrapper {
      .name-input {
        width: 240px;
        
        :deep(.el-input__wrapper) {
          border: 2px solid #67C23A;
          border-radius: 4px;
          box-shadow: none;
        }
        
        :deep(.el-input__inner) {
          font-size: 15px;
          font-weight: 500;
          color: #303133;
        }
      }

      .name-display {
        display: flex;
        align-items: center;
        gap: 8px;
        padding: 8px 12px;
        border-radius: 4px;
        cursor: pointer;
        transition: all 0.2s ease;

        &:hover {
          background: #f5f7fa;
          
          .edit-icon {
            color: #67C23A;
          }
        }

        .canvas-name {
          font-size: 15px;
          font-weight: 500;
          color: #303133;
          max-width: 200px;
          overflow: hidden;
          text-overflow: ellipsis;
          white-space: nowrap;
        }

        .edit-icon {
          font-size: 14px;
          color: #c0c4cc;
        }
      }
    }
  }

  .header-right {
    display: flex;
    align-items: center;
    gap: 12px;

    .el-button {
      padding: 8px 20px;
      
      &:not(.el-button--primary) {
        border-color: #dcdfe6;
        
        &:hover {
          color: #67C23A;
          border-color: #67C23A;
          background: rgba(103, 194, 58, 0.05);
        }
      }
    }
  }
}

.designer-body {
  flex: 1;
  display: flex;
  overflow: hidden;
}

// 左侧节点面板
.node-panel {
  width: 240px;
  background: #fff;
  border-right: 1px solid #e8e8e8;
  display: flex;
  flex-direction: column;
  flex-shrink: 0;

  .panel-header {
    padding: 16px 20px;
    border-bottom: 1px solid #f0f0f0;

    span {
      font-size: 15px;
      font-weight: 600;
      color: #303133;
    }
  }

  .panel-content {
    flex: 1;
    padding: 16px;
    overflow-y: auto;
  }

  .panel-footer {
    padding: 12px 16px;
    background: #f5f7fa;
    border-top: 1px solid #f0f0f0;
    display: flex;
    align-items: center;
    gap: 8px;

    .el-icon {
      color: #909399;
      font-size: 14px;
    }

    span {
      font-size: 12px;
      color: #909399;
    }
  }

  .node-item {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 14px 16px;
    margin-bottom: 12px;
    background: #fafafa;
    border: 1px solid #e8e8e8;
    border-radius: 8px;
    cursor: grab;
    user-select: none;
    transition: all 0.2s ease;

    &:hover {
      background: #f0fff4;
      border-color: #67C23A;
      transform: translateX(4px);
      box-shadow: 0 2px 8px rgba(103, 194, 58, 0.15);
    }

    &:active {
      cursor: grabbing;
      transform: scale(0.98);
    }

    .node-icon {
      width: 36px;
      height: 36px;
      border-radius: 8px;
      display: flex;
      align-items: center;
      justify-content: center;
      flex-shrink: 0;

      .el-icon {
        font-size: 18px;
        color: #fff;
      }
    }

    .node-name {
      font-size: 14px;
      font-weight: 500;
      color: #303133;
    }
  }
}

// 中央画布区
.canvas-area {
  flex: 1;
  position: relative;
  overflow: hidden;

  .canvas-container {
    width: 100%;
    height: 100%;
  }

  .empty-canvas {
    position: absolute;
    top: 50%;
    left: 50%;
    transform: translate(-50%, -50%);
    text-align: center;
    pointer-events: none;

    .empty-icon {
      font-size: 64px;
      color: #dcdfe6;
      margin-bottom: 16px;
    }

    p {
      font-size: 16px;
      color: #606266;
      margin: 0 0 8px;
    }

    span {
      font-size: 14px;
      color: #909399;
    }
  }

  .delete-hint {
    position: absolute;
    bottom: 20px;
    left: 50%;
    transform: translateX(-50%);
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 8px 16px;
    background: rgba(0, 0, 0, 0.6);
    border-radius: 20px;
    color: #fff;
    font-size: 12px;

    .el-icon {
      font-size: 14px;
    }
  }
}

// 右键菜单
.context-menu {
  position: fixed;
  z-index: 1000;
  min-width: 120px;
  background: #fff;
  border-radius: 8px;
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.12);
  padding: 6px 0;
  overflow: hidden;

  .menu-item {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 10px 16px;
    cursor: pointer;
    transition: background 0.2s;

    .el-icon {
      font-size: 16px;
      color: #606266;
    }

    span {
      font-size: 14px;
      color: #303133;
    }

    &:hover {
      background: #f5f7fa;
    }

    &.danger {
      .el-icon, span {
        color: #F56C6C;
      }

      &:hover {
        background: #fff1f0;
      }
    }
  }
}

// 抽屉样式覆盖
:deep(.el-drawer__header) {
  margin-bottom: 0;
  padding: 16px 20px;
  border-bottom: 1px solid #f0f0f0;
}

:deep(.el-drawer__body) {
  padding: 0;
}
</style>
