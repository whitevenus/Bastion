<template>
  <div class="delay-settings-config">
    <!-- 节点标题 -->
    <div class="config-header">
      <div class="header-icon delay">
        <el-icon><Clock /></el-icon>
      </div>
      <span>{{ $t('delayConfig.title') }}</span>
    </div>

    <!-- 配置内容 -->
    <div class="config-content">
      <div class="config-section">
        <div class="section-label">{{ $t('delayConfig.triggerCondition') }}</div>
        <div class="trigger-row">
          <el-select v-model="formData.actionType" style="width: 100px">
            <el-option :label="$t('delayConfig.delay')" value="delay" />
            <el-option :label="$t('delayConfig.immediate')" value="immediate" />
            <el-option :label="$t('delayConfig.noSend')" value="no_send" />
          </el-select>
          
          <template v-if="formData.actionType === 'delay'">
            <el-input-number 
              v-model="formData.delayValue" 
              :min="1" 
              :max="9999"
              style="width: 100px" 
            />
            <el-select v-model="formData.delayUnit" style="width: 100px">
              <el-option :label="$t('delayConfig.minutes')" value="minute" />
              <el-option :label="$t('delayConfig.hours')" value="hour" />
              <el-option :label="$t('delayConfig.days')" value="day" />
            </el-select>
          </template>
          
          <el-select 
            v-if="formData.actionType !== 'no_send'"
            v-model="formData.sendAction" 
            style="width: 100px"
          >
            <el-option :label="$t('delayConfig.send')" value="send" />
            <el-option :label="$t('delayConfig.noAction')" value="no_action" />
          </el-select>
          <span v-else class="no-action-text">{{ $t('delayConfig.noAction') }}</span>
        </div>
      </div>

      <!-- 提示信息 -->
      <div class="hint-box">
        <el-icon><InfoFilled /></el-icon>
        <span>{{ currentHint }}</span>
      </div>
    </div>

    <!-- 底部按钮 -->
    <div class="footer-actions">
      <el-button @click="handleCancel">{{ $t('common.cancel') }}</el-button>
      <el-button type="primary" @click="handleSave">{{ $t('common.save') }}</el-button>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useI18n } from 'vue-i18n'
import { Clock, InfoFilled } from '@element-plus/icons-vue'

const { t } = useI18n()

const props = defineProps({
  initialData: {
    type: Object,
    default: () => ({})
  }
})

const emit = defineEmits(['save', 'cancel'])

const formData = ref({
  actionType: props.initialData.actionType || 'delay',
  delayValue: props.initialData.delayValue || 15,
  delayUnit: props.initialData.delayUnit || 'minute',
  sendAction: props.initialData.sendAction || 'send'
})

const currentHint = computed(() => {
  if (formData.value.actionType === 'immediate') {
    return t('delayConfig.immediateHint')
  } else if (formData.value.actionType === 'no_send') {
    return t('delayConfig.noSendHint')
  } else {
    const unit = formData.value.delayUnit === 'minute' 
      ? t('delayConfig.minutes') 
      : formData.value.delayUnit === 'hour' 
        ? t('delayConfig.hours') 
        : t('delayConfig.days')
    return t('delayConfig.delayHint', { value: formData.value.delayValue, unit })
  }
})

const handleCancel = () => {
  emit('cancel')
}

const handleSave = () => {
  emit('save', { ...formData.value, configured: true })
}
</script>

<style scoped lang="scss">
.delay-settings-config {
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

    &.delay {
      background: linear-gradient(135deg, #E6A23C 0%, #F5BA4F 100%);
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
}

.config-section {
  margin-bottom: 24px;

  .section-label {
    font-size: 14px;
    font-weight: 500;
    color: #303133;
    margin-bottom: 12px;
  }
}

.trigger-row {
  display: flex;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;

  .no-action-text {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    height: 32px;
    padding: 0 12px;
    background: #f5f7fa;
    border: 1px solid #dcdfe6;
    border-radius: 4px;
    font-size: 14px;
    color: #909399;
  }
}

.hint-box {
  display: flex;
  align-items: flex-start;
  gap: 8px;
  padding: 12px 16px;
  background: #fdf6ec;
  border-radius: 6px;
  margin-top: 16px;

  .el-icon {
    color: #E6A23C;
    font-size: 16px;
    flex-shrink: 0;
    margin-top: 2px;
  }

  span {
    font-size: 13px;
    color: #606266;
    line-height: 1.5;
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
</style>

