<template>
  <div class="flow-list-container">
    <el-container>
      <el-header class="header">
        <h2>{{ $t('flow.list') }}</h2>
        <el-button type="primary" @click="handleCreate">
          <el-icon><Plus /></el-icon>
          {{ $t('flow.create') }}
        </el-button>
      </el-header>
      <el-main>
        <el-table
          v-loading="loading"
          :data="flowList"
          style="width: 100%"
          :empty-text="$t('flow.noData')"
        >
          <el-table-column prop="name" :label="$t('flow.name')" min-width="150" />
          <el-table-column prop="description" label="描述" min-width="200" show-overflow-tooltip>
            <template #default="{ row }">
              <span>{{ row.description || '-' }}</span>
            </template>
          </el-table-column>
          <el-table-column prop="created_at" label="创建时间" width="180">
            <template #default="{ row }">
              <span>{{ formatDateTime(row.created_at) }}</span>
            </template>
          </el-table-column>
          <el-table-column prop="updated_at" label="更新时间" width="180">
            <template #default="{ row }">
              <span>{{ formatDateTime(row.updated_at) }}</span>
            </template>
          </el-table-column>
          <el-table-column label="操作" width="200" fixed="right">
            <template #default="{ row }">
              <el-button
                type="primary"
                link
                @click="handleEdit(row.id)"
              >
                {{ $t('common.edit') }}
              </el-button>
              <el-button
                type="danger"
                link
                @click="handleDelete(row.id)"
              >
                {{ $t('common.delete') }}
              </el-button>
            </template>
          </el-table-column>
        </el-table>
      </el-main>
    </el-container>

    <!-- 创建/编辑画布抽屉 -->
    <el-drawer
      v-model="drawerVisible"
      :title="drawerTitle"
      :size="560"
      direction="rtl"
      :show-close="true"
      @close="handleDrawerClose"
    >
      <el-form
        ref="formRef"
        :model="form"
        :rules="formRules"
        label-width="100px"
        label-position="left"
      >
        <el-form-item label="画布名称" prop="name">
          <el-input
            v-model="form.name"
            placeholder="请输入画布名称"
            maxlength="64"
            show-word-limit
          />
        </el-form-item>

        <el-form-item label="描述" prop="description">
          <el-input
            v-model="form.description"
            type="textarea"
            :rows="4"
            placeholder="请输入画布描述（可选）"
            maxlength="255"
            show-word-limit
          />
        </el-form-item>

        <el-form-item label="标签" prop="tags">
          <el-select
            v-model="form.tags"
            multiple
            filterable
            allow-create
            default-first-option
            placeholder="请选择或输入标签"
            style="width: 100%"
          >
            <el-option label="General" value="General" />
            <el-option label="Marketing" value="Marketing" />
            <el-option label="Sales" value="Sales" />
            <el-option label="Support" value="Support" />
          </el-select>
        </el-form-item>
      </el-form>

      <template #footer>
        <div style="display: flex; justify-content: flex-end; gap: 12px">
          <el-button @click="handleDrawerClose">取消</el-button>
          <el-button 
            v-if="!isEditMode" 
            type="primary" 
            @click="handleCreateAndEdit" 
            :loading="saving"
          >
            编辑画布
          </el-button>
          <template v-else>
            <el-button 
              type="primary" 
              @click="handleEditFlow"
              :loading="saving"
            >
              编辑画布
            </el-button>
            <el-button 
              type="primary" 
              @click="handleUpdateMetadata" 
              :loading="saving"
            >
              保存
            </el-button>
          </template>
        </div>
      </template>
    </el-drawer>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import { getFlowList, saveFlow, getFlowDetail, deleteFlow } from '@/api/flow'
const router = useRouter()
const loading = ref(false)
const flowList = ref([])

// 创建/编辑画布抽屉
const drawerVisible = ref(false)
const drawerTitle = ref('创建画布')
const isEditMode = ref(false)
const editingFlowId = ref(null)
const formRef = ref(null)
const saving = ref(false)
const form = ref({
  name: '',
  description: '',
  tags: ['General']
})

const formRules = {
  name: [
    { required: true, message: '请输入画布名称', trigger: 'blur' },
    { min: 1, max: 64, message: '画布名称长度在 1 到 64 个字符', trigger: 'blur' }
  ]
}

// 获取工作流列表
const fetchFlowList = async () => {
  loading.value = true
  try {
    const data = await getFlowList()
    // 后端返回格式: { total: X, grouped: {Workflows: [...]} 或 null }
    // 也可能直接返回数组
    if (Array.isArray(data)) {
      flowList.value = data
    } else if (data?.grouped) {
      // grouped 可能是对象 {Workflows: [...]} 或直接是数组
      if (Array.isArray(data.grouped)) {
        flowList.value = data.grouped
      } else if (data.grouped.Workflows && Array.isArray(data.grouped.Workflows)) {
        // 从 grouped.Workflows 中提取数组
        flowList.value = data.grouped.Workflows
      } else {
        flowList.value = []
      }
    } else {
      flowList.value = []
    }
  } catch (error) {
    // 错误已在 request 拦截器中处理
    flowList.value = []
  } finally {
    loading.value = false
  }
}

// 打开创建画布抽屉
const handleCreate = () => {
  isEditMode.value = false
  drawerTitle.value = '创建画布'
  editingFlowId.value = null
  // 重置表单
  form.value = {
    name: '',
    description: '',
    tags: ['General']
  }
  drawerVisible.value = true
}

// 打开编辑画布抽屉
const handleEdit = async (id) => {
  isEditMode.value = true
  drawerTitle.value = '编辑画布'
  editingFlowId.value = id
  
  try {
    // 加载画布详情
    const data = await getFlowDetail(id)
    form.value = {
      name: data?.name || '',
      description: data?.description || '',
      tags: data?.tags || ['General']
    }
    drawerVisible.value = true
  } catch (error) {
    console.error('加载画布详情失败:', error)
  }
}

// 关闭抽屉
const handleDrawerClose = () => {
  drawerVisible.value = false
  formRef.value?.resetFields()
  isEditMode.value = false
  editingFlowId.value = null
}

// 创建画布并跳转到编辑页面（不调用后端接口，直接跳转）
const handleCreateAndEdit = () => {
  if (!formRef.value) return

  // 验证表单
  formRef.value.validate((valid) => {
    if (!valid) {
      return false
    }

    // 生成临时ID
    const tempId = `flow_${Date.now()}`
    
    // 关闭抽屉
    drawerVisible.value = false

    // 直接跳转到画布编辑页面，不调用后端接口
    // 画布数据会在画布页面保存时创建
    // 通过路由参数传递画布名称，让画布页面初始化时使用
    router.push({
      path: `/designer/${tempId}`,
      query: {
        name: form.value.name,
        description: form.value.description || '',
        tags: form.value.tags?.join(',') || 'General'
      }
    })
  })
}

// 编辑画布（跳转到画布编辑页面）
const handleEditFlow = () => {
  if (editingFlowId.value) {
    drawerVisible.value = false
    router.push(`/designer/${editingFlowId.value}`)
  }
}

// 更新画布元数据
const handleUpdateMetadata = async () => {
  if (!formRef.value || !editingFlowId.value) return

  try {
    await formRef.value.validate()
    saving.value = true

    // 更新画布元数据（不传id，不更新draft，只更新元数据）
    await saveFlow({
      id: editingFlowId.value,
      name: form.value.name,
      description: form.value.description || '',
      tags: form.value.tags || ['General']
    })

    ElMessage.success('画布信息更新成功')
    drawerVisible.value = false

    // 刷新列表
    fetchFlowList()
  } catch (error) {
    if (error !== false) {
      // 验证失败时不显示错误，其他错误已在 request 拦截器中处理
      console.error('更新画布信息失败:', error)
    }
  } finally {
    saving.value = false
  }
}

// 删除工作流
const handleDelete = async (id) => {
  try {
    await ElMessageBox.confirm('确定要删除这个工作流吗？删除后无法恢复。', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    
    // 调用删除接口
    await deleteFlow(id)
    ElMessage.success('删除成功')
    fetchFlowList()
  } catch (error) {
    if (error !== false) {
      // 用户取消时不显示错误，其他错误已在 request 拦截器中处理
      console.error('删除工作流失败:', error)
    }
  }
}

// 格式化日期时间
const formatDateTime = (dateTimeStr) => {
  if (!dateTimeStr) return '-'
  try {
    const date = new Date(dateTimeStr)
    const year = date.getFullYear()
    const month = String(date.getMonth() + 1).padStart(2, '0')
    const day = String(date.getDate()).padStart(2, '0')
    const hours = String(date.getHours()).padStart(2, '0')
    const minutes = String(date.getMinutes()).padStart(2, '0')
    return `${year}-${month}-${day} ${hours}:${minutes}`
  } catch {
    return dateTimeStr
  }
}

onMounted(() => {
  fetchFlowList()
})
</script>

<style scoped lang="scss">
.flow-list-container {
  width: 100%;
  height: 100vh;
  overflow: hidden;

  .header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    border-bottom: 1px solid #e4e7ed;
    padding: 0 20px;

    h2 {
      margin: 0;
      font-size: 20px;
      font-weight: 500;
    }
  }

  .el-main {
    padding: 20px;
    overflow-y: auto;
  }
}
</style>

