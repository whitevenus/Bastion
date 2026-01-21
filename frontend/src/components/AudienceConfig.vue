<template>
  <div class="audience-config">
    <!-- 步骤指示器 -->
    <div class="steps-header">
      <div class="step completed clickable" @click="handleBack">
        <span class="step-number">1</span>
        <div class="step-content">
          <div class="step-title">{{ $t('canvas.entryCondition') }}</div>
          <div class="step-desc">{{ $t('canvas.entryConditionDesc') }}</div>
        </div>
      </div>
      <div class="step-divider"></div>
      <div class="step active">
        <span class="step-number">2</span>
        <div class="step-content">
          <div class="step-title">{{ $t('canvas.audience') }}</div>
          <div class="step-desc">{{ $t('canvas.audienceDesc') }}</div>
        </div>
      </div>
    </div>

    <!-- 受众条件 -->
    <div class="audience-section">
      <div class="section-header">
        <span>{{ $t('audienceConfig.conditionTitle') }}</span>
        <el-tooltip :content="$t('audienceConfig.conditionTip')" placement="top">
          <el-icon class="info-icon"><InfoFilled /></el-icon>
        </el-tooltip>
      </div>

      <!-- 用户属性满足 -->
      <div class="condition-card">
        <div class="condition-header">
          <el-checkbox v-model="formData.propertyEnabled" />
          <span class="condition-label">{{ $t('audienceConfig.userProperty') }}</span>
        </div>
        <div class="condition-action">
          <el-button 
            text 
            type="primary" 
            :disabled="!formData.propertyEnabled"
            @click="handleAddProperty"
          >
            <el-icon><Plus /></el-icon>
            {{ $t('audienceConfig.add') }}
          </el-button>
        </div>
        <div v-if="formData.propertyConditions.length > 0" class="condition-items">
          <div v-for="(item, index) in formData.propertyConditions" :key="index" class="condition-item">
            <span class="item-tag">{{ item.label }}</span>
            <el-icon class="remove-btn" @click="removePropertyCondition(index)"><Close /></el-icon>
          </div>
        </div>
      </div>

      <!-- 用户行为满足 -->
      <div class="condition-card">
        <div class="condition-header">
          <el-checkbox v-model="formData.behaviorEnabled" />
          <span class="condition-label">{{ $t('audienceConfig.userBehavior') }}</span>
        </div>
        <div class="condition-action">
          <el-button 
            text 
            type="primary" 
            :disabled="!formData.behaviorEnabled"
            @click="handleAddBehavior"
          >
            <el-icon><Plus /></el-icon>
            {{ $t('audienceConfig.add') }}
          </el-button>
        </div>
        <div v-if="formData.behaviorConditions.length > 0" class="condition-items">
          <div v-for="(item, index) in formData.behaviorConditions" :key="index" class="condition-item behavior-item">
            <span class="item-index">{{ String.fromCharCode(65 + index) }}</span>
            <div class="item-content">
              <el-select v-model="item.timeRange" size="small" style="width: 140px">
                <el-option :label="$t('audienceConfig.last7Days')" value="7d" />
                <el-option :label="$t('audienceConfig.last30Days')" value="30d" />
                <el-option :label="$t('audienceConfig.custom')" value="custom" />
              </el-select>
              <span class="date-range" v-if="item.timeRange === 'custom'">
                <el-date-picker
                  v-model="item.dateRange"
                  type="daterange"
                  size="small"
                  style="width: 220px"
                />
              </span>
              <el-select v-model="item.action" size="small" style="width: 100px">
                <el-option :label="$t('audienceConfig.didNot')" value="not_done" />
                <el-option :label="$t('audienceConfig.did')" value="done" />
              </el-select>
              <el-select v-model="item.event" size="small" style="width: 120px">
                <el-option :label="$t('audienceConfig.payOrder')" value="pay_order" />
                <el-option :label="$t('audienceConfig.viewProduct')" value="view_product" />
                <el-option :label="$t('audienceConfig.addCart')" value="add_cart" />
              </el-select>
              <el-button text type="primary" size="small">+ {{ $t('audienceConfig.addFilter') }}</el-button>
            </div>
            <div class="item-actions">
              <el-button text size="small" @click="addBehaviorCondition">
                <el-icon><Plus /></el-icon>
                {{ $t('audienceConfig.addNew') }}
              </el-button>
              <el-icon class="remove-btn" @click="removeBehaviorCondition(index)"><Close /></el-icon>
            </div>
          </div>
        </div>
      </div>

      <!-- 行为序列满足 -->
      <div class="condition-card">
        <div class="condition-header">
          <el-checkbox v-model="formData.sequenceEnabled" />
          <span class="condition-label">{{ $t('audienceConfig.behaviorSequence') }}</span>
        </div>
        <div class="condition-action">
          <el-button 
            text 
            type="primary" 
            :disabled="!formData.sequenceEnabled"
            @click="handleAddSequence"
          >
            <el-icon><Plus /></el-icon>
            {{ $t('audienceConfig.add') }}
          </el-button>
        </div>
      </div>
    </div>

    <!-- 底部操作区 -->
    <div class="footer-section">
      <div class="estimate-row">
        <span class="estimate-label">{{ $t('audienceConfig.totalEstimate') }}</span>
        <div class="estimate-bar">
          <div class="bar-fill" :style="{ width: estimatePercent + '%' }"></div>
          <div class="bar-handle"></div>
        </div>
        <el-button type="primary" plain size="small" @click="handleEstimate">
          {{ $t('audienceConfig.audienceEstimate') }}
        </el-button>
      </div>
      <div class="action-buttons">
        <el-button @click="handleBack">{{ $t('common.previous') }}</el-button>
        <el-button type="primary" @click="handleSave">{{ $t('common.save') }}</el-button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useI18n } from 'vue-i18n'
import { Plus, Close, InfoFilled } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'

const { t } = useI18n()

const props = defineProps({
  initialData: {
    type: Object,
    default: () => ({})
  }
})

const emit = defineEmits(['save', 'back'])

const formData = ref({
  propertyEnabled: props.initialData.propertyEnabled || false,
  propertyConditions: props.initialData.propertyConditions || [],
  behaviorEnabled: props.initialData.behaviorEnabled || true,
  behaviorConditions: props.initialData.behaviorConditions || [],
  sequenceEnabled: props.initialData.sequenceEnabled || false,
  sequenceConditions: props.initialData.sequenceConditions || []
})

const estimatePercent = ref(0)

const handleAddProperty = () => {
  ElMessage.info('用户属性配置功能开发中')
}

const handleAddBehavior = () => {
  addBehaviorCondition()
}

const addBehaviorCondition = () => {
  formData.value.behaviorConditions.push({
    timeRange: '7d',
    dateRange: null,
    action: 'not_done',
    event: 'pay_order'
  })
}

const removeBehaviorCondition = (index) => {
  formData.value.behaviorConditions.splice(index, 1)
}

const removePropertyCondition = (index) => {
  formData.value.propertyConditions.splice(index, 1)
}

const handleAddSequence = () => {
  ElMessage.info('行为序列配置功能开发中')
}

const handleEstimate = () => {
  estimatePercent.value = Math.random() * 100
  ElMessage.success('受众预估完成')
}

// 返回上一步
const handleBack = () => {
  emit('back')
}

const handleSave = () => {
  // 计算条件数量
  let conditionCount = 0
  if (formData.value.propertyEnabled && formData.value.propertyConditions.length > 0) {
    conditionCount += formData.value.propertyConditions.length
  }
  if (formData.value.behaviorEnabled && formData.value.behaviorConditions.length > 0) {
    conditionCount += formData.value.behaviorConditions.length
  }
  if (formData.value.sequenceEnabled && formData.value.sequenceConditions.length > 0) {
    conditionCount += formData.value.sequenceConditions.length
  }

  emit('save', {
    ...formData.value,
    conditionCount
  })
}
</script>

<style scoped lang="scss">
.audience-config {
  padding: 24px;
  height: 100%;
  display: flex;
  flex-direction: column;
}

.steps-header {
  display: flex;
  align-items: flex-start;
  margin-bottom: 32px;
  padding-bottom: 24px;
  border-bottom: 1px solid #f0f0f0;

  .step {
    display: flex;
    align-items: flex-start;
    gap: 12px;
    flex: 1;

    .step-number {
      width: 24px;
      height: 24px;
      border-radius: 50%;
      background: #e8e8e8;
      color: #999;
      font-size: 13px;
      font-weight: 600;
      display: flex;
      align-items: center;
      justify-content: center;
      flex-shrink: 0;
    }

    &.active .step-number {
      background: #67C23A;
      color: #fff;
    }

    &.completed .step-number {
      background: #67C23A;
      color: #fff;
    }

    &.clickable {
      cursor: pointer;
      
      &:hover {
        opacity: 0.8;
      }
    }

    .step-content {
      .step-title {
        font-size: 15px;
        font-weight: 500;
        color: #303133;
        margin-bottom: 4px;
      }

      .step-desc {
        font-size: 12px;
        color: #909399;
      }
    }
  }

  .step-divider {
    width: 60px;
    height: 1px;
    background: #e8e8e8;
    margin: 12px 16px 0;
    flex-shrink: 0;
  }
}

.audience-section {
  flex: 1;
  overflow-y: auto;

  .section-header {
    display: flex;
    align-items: center;
    gap: 8px;
    margin-bottom: 20px;

    span {
      font-size: 14px;
      font-weight: 500;
      color: #303133;
    }

    .info-icon {
      color: #909399;
      cursor: help;
    }
  }
}

.condition-card {
  border: 1px solid #e8e8e8;
  border-radius: 8px;
  margin-bottom: 16px;
  overflow: hidden;

  .condition-header {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 14px 16px;
    background: #fafafa;
    border-bottom: 1px solid #e8e8e8;

    .condition-label {
      font-size: 14px;
      font-weight: 500;
      color: #303133;
    }
  }

  .condition-action {
    display: flex;
    justify-content: flex-end;
    padding: 8px 16px;
  }

  .condition-items {
    padding: 0 16px 16px;
  }

  .condition-item {
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 8px 12px;
    background: #f5f7fa;
    border-radius: 6px;
    margin-bottom: 8px;

    &:last-child {
      margin-bottom: 0;
    }

    .item-tag {
      font-size: 13px;
      color: #606266;
    }

    .remove-btn {
      color: #909399;
      cursor: pointer;
      margin-left: auto;

      &:hover {
        color: #F56C6C;
      }
    }

    &.behavior-item {
      flex-wrap: wrap;
      gap: 12px;
      background: #fff;
      border: 1px solid #e8e8e8;
      padding: 12px;

      .item-index {
        width: 24px;
        height: 24px;
        background: #67C23A;
        color: #fff;
        font-size: 12px;
        font-weight: 600;
        border-radius: 4px;
        display: flex;
        align-items: center;
        justify-content: center;
        flex-shrink: 0;
      }

      .item-content {
        display: flex;
        align-items: center;
        gap: 8px;
        flex: 1;
        flex-wrap: wrap;
      }

      .item-actions {
        display: flex;
        align-items: center;
        gap: 8px;
        margin-left: auto;
      }
    }
  }
}

.footer-section {
  margin-top: auto;
  padding-top: 24px;
  border-top: 1px solid #f0f0f0;

  .estimate-row {
    display: flex;
    align-items: center;
    gap: 16px;
    margin-bottom: 20px;

    .estimate-label {
      font-size: 14px;
      color: #606266;
      flex-shrink: 0;
    }

    .estimate-bar {
      flex: 1;
      height: 8px;
      background: #e8e8e8;
      border-radius: 4px;
      position: relative;
      overflow: visible;

      .bar-fill {
        height: 100%;
        background: linear-gradient(90deg, #67C23A, #85ce61);
        border-radius: 4px;
        transition: width 0.3s ease;
      }

      .bar-handle {
        position: absolute;
        right: 0;
        top: 50%;
        transform: translate(50%, -50%);
        width: 16px;
        height: 16px;
        background: #fff;
        border: 2px solid #67C23A;
        border-radius: 50%;
      }
    }
  }

  .action-buttons {
    display: flex;
    justify-content: flex-end;
  }
}
</style>

