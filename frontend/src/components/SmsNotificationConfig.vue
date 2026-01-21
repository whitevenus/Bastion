<template>
  <div class="sms-notification-config">
    <!-- 节点标题 -->
    <div class="config-header">
      <div class="header-icon sms">
        <el-icon><Message /></el-icon>
      </div>
      <span>{{ $t('smsConfig.title') }}</span>
    </div>

    <!-- 配置内容 -->
    <div class="config-content">
      <!-- 触达通道 -->
      <div class="config-section">
        <div class="section-label">{{ $t('smsConfig.channel') }}</div>
        <div class="channel-row">
          <el-select v-model="formData.channel" style="width: 220px" :placeholder="$t('smsConfig.selectChannel')">
            <el-option label="阿里云短信" value="aliyun" />
            <el-option label="腾讯云短信" value="tencent" />
            <el-option label="梦网云短信" value="mengwang" />
            <el-option label="小米推送" value="xiaomi" />
          </el-select>
          <span class="reach-estimate">
            <el-icon><Refresh /></el-icon>
            {{ $t('smsConfig.estimateReach') }} {{ formData.estimateCount }} {{ $t('smsConfig.people') }}
          </span>
        </div>
      </div>

      <!-- 配置方式切换 -->
      <div class="config-section">
        <el-radio-group v-model="formData.configType" class="config-type-switch">
          <el-radio-button value="content">{{ $t('smsConfig.directContent') }}</el-radio-button>
          <el-radio-button value="template">{{ $t('smsConfig.templateConfig') }}</el-radio-button>
        </el-radio-group>
      </div>

      <!-- 直接配置内容 -->
      <template v-if="formData.configType === 'content'">
        <div class="config-section">
          <div class="section-label">{{ $t('smsConfig.content') }}</div>
          <div class="content-editor">
            <div class="editor-toolbar">
              <el-button text type="primary" @click="showPropertyPicker = true">
                <el-icon><Plus /></el-icon>
                {{ $t('smsConfig.insertProperty') }}
              </el-button>
              <el-button text type="primary" @click="insertLink">
                <el-icon><Link /></el-icon>
                {{ $t('smsConfig.insertLink') }}
              </el-button>
            </div>
            <div class="editor-content">
              <div 
                ref="contentEditorRef"
                class="editable-content"
                contenteditable="true"
                @input="handleContentInput"
                @blur="handleContentBlur"
              >
                <template v-for="(part, index) in contentParts" :key="index">
                  <span v-if="part.type === 'text'">{{ part.value }}</span>
                  <span 
                    v-else-if="part.type === 'property'" 
                    class="property-tag"
                    contenteditable="false"
                  >
                    <el-icon><Search /></el-icon>
                    {{ part.label }}
                    <el-icon class="tag-setting" @click.stop="editProperty(index)"><Setting /></el-icon>
                  </span>
                </template>
              </div>
            </div>
            <div class="editor-footer">
              <span class="char-count">{{ $t('smsConfig.charCount', { count: charCount, max: 350 }) }}</span>
            </div>
          </div>
        </div>
      </template>

      <!-- 模板配置 -->
      <template v-else>
        <div class="config-section">
          <div class="section-label">{{ $t('smsConfig.templateId') }}</div>
          <el-input v-model="formData.templateId" :placeholder="$t('smsConfig.enterTemplateId')" />
        </div>

        <div class="config-section">
          <div class="section-header">
            <span class="section-label">{{ $t('smsConfig.contentVariables') }}</span>
            <el-button text type="primary" @click="addVariable">
              <el-icon><Plus /></el-icon>
              {{ $t('smsConfig.addVariable') }}
            </el-button>
          </div>
          <div class="variables-list">
            <div v-for="(variable, index) in formData.variables" :key="index" class="variable-item">
              <el-input 
                v-model="variable.name" 
                :placeholder="$t('smsConfig.variableName')"
                style="width: 120px"
              />
              <span class="equal-sign">=</span>
              <el-select v-model="variable.type" style="width: 120px" :placeholder="$t('smsConfig.variableType')">
                <el-option :label="$t('smsConfig.userProperty')" value="user_property" />
                <el-option :label="$t('smsConfig.userTag')" value="user_tag" />
                <el-option :label="$t('smsConfig.eventProperty')" value="event_property" />
              </el-select>
              <el-select v-model="variable.value" style="width: 140px" :placeholder="$t('smsConfig.selectProperty')">
                <el-option label="用户名" value="username" />
                <el-option label="手机号" value="phone" />
                <el-option label="订单号" value="order_id" />
              </el-select>
              <el-input 
                v-model="variable.defaultValue" 
                :placeholder="$t('smsConfig.defaultValue')"
                style="width: 100px"
              />
              <el-icon class="delete-btn" @click="removeVariable(index)"><Delete /></el-icon>
            </div>
          </div>
        </div>
      </template>

      <!-- 测试发送 -->
      <div class="config-section test-send-section">
        <el-button text type="primary" @click="showTestSendDialog = true">
          <el-icon><Promotion /></el-icon>
          {{ $t('smsConfig.testSend') }}
        </el-button>
      </div>

      <!-- 打标签 -->
      <div class="config-section">
        <div class="section-header">
          <el-checkbox v-model="formData.enableTag">
            <span class="section-label">{{ $t('smsConfig.addTag') }}</span>
          </el-checkbox>
          <el-tooltip :content="$t('smsConfig.tagTip')" placement="top">
            <el-icon class="help-icon"><QuestionFilled /></el-icon>
          </el-tooltip>
        </div>
        <template v-if="formData.enableTag">
          <el-radio-group v-model="formData.tagType" class="tag-type-group">
            <el-radio value="new">{{ $t('smsConfig.newTag') }}</el-radio>
            <el-radio value="existing">{{ $t('smsConfig.existingTag') }}</el-radio>
          </el-radio-group>
          <div v-if="formData.tagType === 'new'" class="new-tag-form">
            <el-input 
              v-model="formData.newTagName" 
              :placeholder="$t('smsConfig.enterTagName')"
              style="width: 200px"
            />
            <el-select v-model="formData.tagCategory" style="width: 160px" :placeholder="$t('smsConfig.selectCategory')">
              <el-option label="营销活动" value="marketing" />
              <el-option label="用户行为" value="behavior" />
              <el-option label="其他" value="other" />
            </el-select>
          </div>
          <div v-else class="existing-tag-form">
            <el-select v-model="formData.existingTag" style="width: 100%" :placeholder="$t('smsConfig.selectExistingTag')">
              <el-option label="活跃用户" value="active_user" />
              <el-option label="高价值用户" value="high_value" />
              <el-option label="流失预警" value="churn_warning" />
            </el-select>
          </div>
          <div class="tag-hint">
            <el-icon><InfoFilled /></el-icon>
            <span>{{ $t('smsConfig.tagEffectHint') }}</span>
          </div>
        </template>
      </div>
    </div>

    <!-- 底部按钮 -->
    <div class="footer-actions">
      <el-button @click="handleCancel">{{ $t('common.cancel') }}</el-button>
      <el-button type="primary" @click="handleSave">{{ $t('common.save') }}</el-button>
    </div>

    <!-- 插入属性弹窗 -->
    <el-dialog 
      v-model="showPropertyPicker" 
      :title="$t('smsConfig.selectProperty')"
      width="400px"
    >
      <div class="property-picker">
        <el-select v-model="selectedProperty" style="width: 100%" :placeholder="$t('smsConfig.selectProperty')">
          <el-option-group :label="$t('smsConfig.userProperty')">
            <el-option label="用户名" value="username" />
            <el-option label="手机号 (AES加密)" value="phone_aes" />
            <el-option label="客户号" value="customer_id" />
          </el-option-group>
          <el-option-group :label="$t('smsConfig.eventProperty')">
            <el-option label="订单金额" value="order_amount" />
            <el-option label="商品名称" value="product_name" />
          </el-option-group>
        </el-select>
        <div class="default-value-section">
          <div class="section-label">{{ $t('smsConfig.setDefaultValue') }}</div>
          <el-input v-model="propertyDefaultValue" :placeholder="$t('smsConfig.defaultValuePlaceholder')" />
          <div class="hint-text">{{ $t('smsConfig.defaultValueHint') }}</div>
        </div>
      </div>
      <template #footer>
        <el-checkbox v-model="noShowAgain">{{ $t('smsConfig.noShowAgain') }}</el-checkbox>
        <div class="dialog-buttons">
          <el-button @click="showPropertyPicker = false">{{ $t('common.cancel') }}</el-button>
          <el-button type="primary" @click="confirmInsertProperty">{{ $t('common.confirm') }}</el-button>
        </div>
      </template>
    </el-dialog>

    <!-- 测试发送弹窗 -->
    <el-dialog 
      v-model="showTestSendDialog" 
      :title="$t('smsConfig.testSend')"
      width="400px"
    >
      <div class="test-send-dialog">
        <div class="form-item">
          <div class="form-label">{{ $t('smsConfig.phoneNumber') }}</div>
          <el-input 
            v-model="testPhone" 
            :placeholder="$t('smsConfig.enterTestPhone')"
          />
        </div>
        <div class="preview-section">
          <div class="form-label">{{ $t('smsConfig.previewContent') }}</div>
          <div class="preview-content">
            <template v-for="(part, index) in contentParts" :key="index">
              <span v-if="part.type === 'text'">{{ part.value }}</span>
              <span v-else class="preview-property">@{{ part.defaultValue || part.label }}</span>
            </template>
          </div>
        </div>
      </div>
      <template #footer>
        <el-button @click="showTestSendDialog = false">{{ $t('common.cancel') }}</el-button>
        <el-button type="primary" @click="handleTestSend">{{ $t('smsConfig.send') }}</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useI18n } from 'vue-i18n'
import { ElMessage } from 'element-plus'
import { 
  Message, Plus, Link, Search, Setting, Delete, 
  Promotion, QuestionFilled, InfoFilled, Refresh 
} from '@element-plus/icons-vue'

const { t } = useI18n()

const props = defineProps({
  initialData: {
    type: Object,
    default: () => ({})
  }
})

const emit = defineEmits(['save', 'cancel'])

const formData = ref({
  channel: props.initialData.channel || 'aliyun',
  configType: props.initialData.configType || 'content',
  content: props.initialData.content || '',
  templateId: props.initialData.templateId || '',
  variables: props.initialData.variables || [],
  enableTag: props.initialData.enableTag || false,
  tagType: props.initialData.tagType || 'new',
  newTagName: props.initialData.newTagName || '',
  tagCategory: props.initialData.tagCategory || '',
  existingTag: props.initialData.existingTag || '',
  estimateCount: props.initialData.estimateCount || 0
})

const contentEditorRef = ref(null)
const testPhone = ref('')
const showPropertyPicker = ref(false)
const showTestSendDialog = ref(false)
const selectedProperty = ref('')
const propertyDefaultValue = ref('用户')
const noShowAgain = ref(false)

// 内容部分（文本和属性标签）
const contentParts = ref([
  { type: 'text', value: '亲爱的' },
  { type: 'property', value: 'username', label: '用户名', defaultValue: '用户' },
  { type: 'text', value: '，您浏览过的商品降价了，快来抢购' }
])

const charCount = computed(() => {
  let count = 0
  contentParts.value.forEach(part => {
    if (part.type === 'text') {
      count += part.value.length
    } else {
      count += 5 // 属性占位符计算为5个字符
    }
  })
  return count
})

const handleContentInput = (e) => {
  // 处理内容输入
}

const handleContentBlur = () => {
  // 处理失焦
}

const editProperty = (index) => {
  // 编辑属性
  ElMessage.info(t('smsConfig.editPropertyFeature'))
}

const insertLink = () => {
  ElMessage.info(t('smsConfig.insertLinkFeature'))
}

const addVariable = () => {
  formData.value.variables.push({
    name: '',
    type: 'user_property',
    value: '',
    defaultValue: ''
  })
}

const removeVariable = (index) => {
  formData.value.variables.splice(index, 1)
}

const confirmInsertProperty = () => {
  if (!selectedProperty.value) {
    ElMessage.warning(t('smsConfig.pleaseSelectProperty'))
    return
  }
  
  // 插入属性到内容
  const propertyLabels = {
    username: '用户名',
    phone_aes: 'AES加密客户号',
    customer_id: '客户号',
    order_amount: '订单金额',
    product_name: '商品名称'
  }
  
  contentParts.value.push({
    type: 'property',
    value: selectedProperty.value,
    label: propertyLabels[selectedProperty.value] || selectedProperty.value,
    defaultValue: propertyDefaultValue.value
  })
  
  showPropertyPicker.value = false
  selectedProperty.value = ''
  propertyDefaultValue.value = '用户'
}

const handleTestSend = () => {
  if (!testPhone.value) {
    ElMessage.warning(t('smsConfig.pleaseEnterPhone'))
    return
  }
  ElMessage.success(t('smsConfig.testSendSuccess'))
  showTestSendDialog.value = false
  testPhone.value = ''
}

const handleCancel = () => {
  emit('cancel')
}

const handleSave = () => {
  // 构建保存数据
  const saveData = {
    ...formData.value,
    contentParts: contentParts.value,
    configured: true
  }
  emit('save', saveData)
}
</script>

<style scoped lang="scss">
.sms-notification-config {
  padding: 24px;
  height: 100%;
  display: flex;
  flex-direction: column;
}

.config-header {
  display: flex;
  align-items: center;
  gap: 12px;
  padding-bottom: 20px;
  border-bottom: 1px solid #f0f0f0;
  margin-bottom: 24px;

  .header-icon {
    width: 40px;
    height: 40px;
    border-radius: 8px;
    display: flex;
    align-items: center;
    justify-content: center;

    &.sms {
      background: linear-gradient(135deg, #409EFF 0%, #66b1ff 100%);
    }

    .el-icon {
      font-size: 20px;
      color: #fff;
    }
  }

  span {
    font-size: 16px;
    font-weight: 600;
    color: #303133;
  }
}

.config-content {
  flex: 1;
  overflow-y: auto;
  padding-right: 8px;

  &::-webkit-scrollbar {
    width: 6px;
  }

  &::-webkit-scrollbar-thumb {
    background: #dcdfe6;
    border-radius: 3px;
  }
}

.config-section {
  margin-bottom: 24px;

  .section-label {
    font-size: 14px;
    font-weight: 500;
    color: #303133;
    margin-bottom: 12px;
  }

  .section-header {
    display: flex;
    align-items: center;
    gap: 8px;
    margin-bottom: 12px;

    .section-icon {
      color: #409EFF;
    }

    .help-icon {
      color: #909399;
      cursor: help;
    }
  }
}

.channel-row {
  display: flex;
  align-items: center;
  gap: 16px;

  .reach-estimate {
    display: flex;
    align-items: center;
    gap: 6px;
    font-size: 13px;
    color: #909399;

    .el-icon {
      cursor: pointer;
      
      &:hover {
        color: #409EFF;
      }
    }
  }
}

.config-type-switch {
  :deep(.el-radio-button__inner) {
    padding: 8px 20px;
  }
}

.content-editor {
  border: 1px solid #dcdfe6;
  border-radius: 8px;
  overflow: hidden;

  .editor-toolbar {
    display: flex;
    gap: 8px;
    padding: 8px 12px;
    background: #f5f7fa;
    border-bottom: 1px solid #e8e8e8;
  }

  .editor-content {
    min-height: 120px;
    padding: 12px;

    .editable-content {
      min-height: 100px;
      outline: none;
      line-height: 1.8;
      font-size: 14px;
      color: #303133;
    }

    .property-tag {
      display: inline-flex;
      align-items: center;
      gap: 4px;
      padding: 2px 8px;
      background: #ecf5ff;
      border: 1px solid #d9ecff;
      border-radius: 4px;
      color: #409EFF;
      font-size: 13px;
      margin: 0 2px;

      .tag-setting {
        cursor: pointer;
        opacity: 0.7;

        &:hover {
          opacity: 1;
        }
      }
    }
  }

  .editor-footer {
    display: flex;
    justify-content: flex-end;
    padding: 8px 12px;
    border-top: 1px solid #e8e8e8;

    .char-count {
      font-size: 12px;
      color: #909399;
    }
  }
}

.variables-list {
  .variable-item {
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 12px;
    background: #fafafa;
    border-radius: 6px;
    margin-bottom: 8px;

    .equal-sign {
      color: #909399;
      font-weight: 500;
    }

    .delete-btn {
      color: #909399;
      cursor: pointer;

      &:hover {
        color: #F56C6C;
      }
    }
  }
}

.test-send-section {
  border-top: 1px solid #f0f0f0;
  padding-top: 16px;
  
  .el-button {
    padding: 0;
    font-size: 14px;
  }
}

.tag-type-group {
  margin-bottom: 12px;
}

.new-tag-form,
.existing-tag-form {
  display: flex;
  gap: 12px;
  margin-bottom: 12px;
}

.tag-hint {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 12px;
  color: #909399;

  .el-icon {
    color: #909399;
  }
}

.footer-actions {
  margin-top: auto;
  padding-top: 24px;
  border-top: 1px solid #f0f0f0;
  display: flex;
  justify-content: flex-end;
  gap: 12px;
}

// 弹窗样式
.test-send-dialog {
  .form-item {
    margin-bottom: 20px;
  }

  .form-label {
    font-size: 14px;
    font-weight: 500;
    color: #303133;
    margin-bottom: 8px;
  }

  .preview-section {
    .preview-content {
      padding: 12px;
      background: #f5f7fa;
      border-radius: 6px;
      font-size: 14px;
      color: #606266;
      line-height: 1.6;

      .preview-property {
        color: #409EFF;
        font-weight: 500;
      }
    }
  }
}

.property-picker {
  .default-value-section {
    margin-top: 20px;

    .section-label {
      font-size: 14px;
      font-weight: 500;
      color: #303133;
      margin-bottom: 8px;
      display: flex;
      align-items: center;
      gap: 4px;
    }

    .hint-text {
      margin-top: 8px;
      font-size: 12px;
      color: #909399;
    }
  }
}

:deep(.el-dialog__footer) {
  display: flex;
  justify-content: space-between;
  align-items: center;

  .dialog-buttons {
    display: flex;
    gap: 12px;
  }
}
</style>

