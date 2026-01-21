<template>
  <div class="entry-condition-config">
    <!-- 步骤指示器 -->
    <div class="steps-header">
      <div class="step active">
        <span class="step-number">1</span>
        <div class="step-content">
          <div class="step-title">{{ $t('canvas.entryCondition') }}</div>
          <div class="step-desc">{{ $t('canvas.entryConditionDesc') }}</div>
        </div>
      </div>
      <div class="step-divider"></div>
      <div class="step">
        <span class="step-number">2</span>
        <div class="step-content">
          <div class="step-title">{{ $t('canvas.audience') }}</div>
          <div class="step-desc">{{ $t('canvas.audienceDesc') }}</div>
        </div>
      </div>
    </div>

    <!-- 配置内容区 -->
    <div class="config-content">
      <!-- 流程类型选择 -->
      <div class="section">
        <div class="section-title">{{ $t('entryConfig.flowType') }}</div>
        <div class="flow-type-grid">
          <div 
            v-for="type in flowTypes" 
            :key="type.value"
            :class="['flow-type-item', { active: formData.flowType === type.value }]"
            @click="handleFlowTypeChange(type.value)"
          >
            <el-icon class="type-icon"><component :is="type.icon" /></el-icon>
            <span>{{ type.label }}</span>
            <el-icon v-if="formData.flowType === type.value" class="check-icon"><Check /></el-icon>
          </div>
        </div>
        <div class="type-hint">
          <el-icon><InfoFilled /></el-icon>
          <span>{{ currentTypeHint }}</span>
        </div>
      </div>

      <!-- 进入时间 - 定时型单次 -->
      <div v-if="formData.flowType === 'schedule_once'" class="section">
        <div class="section-title">{{ $t('entryConfig.entryTime') }}</div>
        <div class="entry-time-row">
          <span class="time-label">{{ $t('entryConfig.userEnterAt') }}</span>
          <el-date-picker
            v-model="formData.entryDate"
            type="date"
            :placeholder="$t('entryConfig.selectDate')"
            format="YYYY-MM-DD"
            value-format="YYYY-MM-DD"
            style="width: 160px"
          />
          <el-time-picker
            v-model="formData.entryTime"
            :placeholder="$t('entryConfig.selectTime')"
            format="HH:mm"
            value-format="HH:mm"
            style="width: 120px"
          />
          <span class="time-label">{{ $t('entryConfig.enterFlow') }}</span>
        </div>
      </div>

      <!-- 进入时间 - 定时型重复 -->
      <div v-if="formData.flowType === 'schedule_repeat'" class="section">
        <div class="section-title">{{ $t('entryConfig.entryTime') }}</div>
        <!-- 日期范围 -->
        <div class="entry-time-row">
          <span class="time-label">{{ $t('entryConfig.at') }}</span>
          <el-date-picker
            v-model="formData.startDate"
            type="date"
            :placeholder="$t('entryConfig.selectDate')"
            format="YYYY-MM-DD"
            value-format="YYYY-MM-DD"
            style="width: 140px"
          />
          <span class="time-label">{{ $t('entryConfig.to') }}</span>
          <el-date-picker
            v-model="formData.endDate"
            type="date"
            :placeholder="$t('entryConfig.selectDate')"
            format="YYYY-MM-DD"
            value-format="YYYY-MM-DD"
            style="width: 140px"
          />
          <span class="time-label">{{ $t('entryConfig.periodInUser') }}</span>
          <el-select v-model="formData.repeatType" style="width: 100px">
            <el-option :label="$t('entryConfig.everyDay')" value="daily" />
            <el-option :label="$t('entryConfig.everyWeek')" value="weekly" />
            <el-option :label="$t('entryConfig.everyMonth')" value="monthly" />
          </el-select>
          <el-time-picker
            v-model="formData.entryTime"
            :placeholder="$t('entryConfig.selectTime')"
            format="HH:mm"
            value-format="HH:mm"
            style="width: 100px"
          />
          <span class="time-label">{{ $t('entryConfig.enterFlow') }}</span>
        </div>
        <!-- 每周选择 -->
        <div v-if="formData.repeatType === 'weekly'" class="week-selector">
          <el-checkbox-group v-model="formData.weekDays">
            <el-checkbox v-for="day in weekDayOptions" :key="day.value" :label="day.value">
              {{ day.label }}
            </el-checkbox>
          </el-checkbox-group>
        </div>
        <!-- 每月选择 -->
        <div v-if="formData.repeatType === 'monthly'" class="month-selector">
          <el-select v-model="formData.monthDays" multiple :placeholder="$t('entryConfig.selectDays')" style="width: 100%">
            <el-option v-for="day in 31" :key="day" :label="`${day}${$t('entryConfig.dayUnit')}`" :value="day" />
          </el-select>
        </div>
      </div>

      <!-- 进入时间 - 触发型完成A -->
      <div v-if="formData.flowType === 'trigger_complete_a'" class="section">
        <div class="section-title">{{ $t('entryConfig.entryTime') }}</div>
        <!-- 日期时间范围 -->
        <div class="entry-time-row">
          <span class="time-label">{{ $t('entryConfig.at') }}</span>
          <el-date-picker
            v-model="formData.startDate"
            type="date"
            :placeholder="$t('entryConfig.selectDate')"
            format="YYYY-MM-DD"
            value-format="YYYY-MM-DD"
            style="width: 140px"
          />
          <el-time-picker
            v-model="formData.startTime"
            :placeholder="$t('entryConfig.selectTime')"
            format="HH:mm"
            value-format="HH:mm"
            style="width: 100px"
          />
          <span class="time-label">{{ $t('entryConfig.to') }}</span>
          <el-date-picker
            v-model="formData.endDate"
            type="date"
            :placeholder="$t('entryConfig.selectDate')"
            format="YYYY-MM-DD"
            value-format="YYYY-MM-DD"
            style="width: 140px"
          />
          <el-time-picker
            v-model="formData.endTime"
            :placeholder="$t('entryConfig.selectTime')"
            format="HH:mm"
            value-format="HH:mm"
            style="width: 100px"
          />
          <span class="time-label">{{ $t('entryConfig.periodInUser') }}</span>
        </div>
        <!-- 触发事件配置 -->
        <div class="trigger-events-card">
          <div class="card-header">
            <el-icon><Promotion /></el-icon>
            <span>{{ $t('entryConfig.afterCompleteEvents') }}</span>
            <el-button text type="primary" class="add-event-btn" @click="addTriggerEvent">
              <el-icon><Plus /></el-icon>
              {{ $t('entryConfig.addEvent') }}
            </el-button>
          </div>
          <div class="card-body">
            <div v-for="(event, index) in formData.triggerEvents" :key="index" class="event-row">
              <el-select v-model="event.eventType" style="width: 140px" :placeholder="$t('entryConfig.selectEvent')">
                <el-option v-for="opt in eventOptions" :key="opt.value" :label="opt.label" :value="opt.value" />
              </el-select>
              <el-select v-model="event.countType" style="width: 100px">
                <el-option :label="$t('entryConfig.totalCount')" value="total" />
                <el-option :label="$t('entryConfig.uniqueCount')" value="unique" />
              </el-select>
              <span class="time-label">{{ $t('entryConfig.greaterOrEqual') }}</span>
              <el-input-number v-model="event.count" :min="1" style="width: 80px" />
              <span class="time-label">{{ $t('entryConfig.times') }}</span>
              <el-button text type="primary" @click="addEventFilter(index)">+ {{ $t('entryConfig.addFilter') }}</el-button>
              <el-icon v-if="formData.triggerEvents.length > 1" class="remove-btn" @click="removeTriggerEvent(index)"><Close /></el-icon>
            </div>
          </div>
        </div>
        <div class="immediate-text">{{ $t('entryConfig.immediateEnter') }}</div>
      </div>

      <!-- 进入时间 - 触发型完成A未完成B -->
      <div v-if="formData.flowType === 'trigger_complete_a_not_b'" class="section">
        <div class="section-title">{{ $t('entryConfig.entryTime') }}</div>
        <!-- 日期时间范围 -->
        <div class="entry-time-row">
          <span class="time-label">{{ $t('entryConfig.at') }}</span>
          <el-date-picker
            v-model="formData.startDate"
            type="date"
            :placeholder="$t('entryConfig.selectDate')"
            format="YYYY-MM-DD"
            value-format="YYYY-MM-DD"
            style="width: 140px"
          />
          <el-time-picker
            v-model="formData.startTime"
            :placeholder="$t('entryConfig.selectTime')"
            format="HH:mm"
            value-format="HH:mm"
            style="width: 100px"
          />
          <span class="time-label">{{ $t('entryConfig.to') }}</span>
          <el-date-picker
            v-model="formData.endDate"
            type="date"
            :placeholder="$t('entryConfig.selectDate')"
            format="YYYY-MM-DD"
            value-format="YYYY-MM-DD"
            style="width: 140px"
          />
          <el-time-picker
            v-model="formData.endTime"
            :placeholder="$t('entryConfig.selectTime')"
            format="HH:mm"
            value-format="HH:mm"
            style="width: 100px"
          />
          <span class="time-label">{{ $t('entryConfig.periodInUser') }}</span>
        </div>
        <!-- 完成事件A -->
        <div class="trigger-events-card">
          <div class="card-header">
            <el-icon><Promotion /></el-icon>
            <span>{{ $t('entryConfig.afterCompleteEvents') }}</span>
            <el-button text type="primary" class="add-event-btn" @click="addTriggerEvent">
              <el-icon><Plus /></el-icon>
              {{ $t('entryConfig.addEvent') }}
            </el-button>
          </div>
          <div class="card-body">
            <div v-for="(event, index) in formData.triggerEvents" :key="index" class="event-row">
              <el-select v-model="event.eventType" style="width: 140px" :placeholder="$t('entryConfig.selectEvent')">
                <el-option v-for="opt in eventOptions" :key="opt.value" :label="opt.label" :value="opt.value" />
              </el-select>
              <el-select v-model="event.countType" style="width: 100px">
                <el-option :label="$t('entryConfig.totalCount')" value="total" />
                <el-option :label="$t('entryConfig.uniqueCount')" value="unique" />
              </el-select>
              <span class="time-label">{{ $t('entryConfig.greaterOrEqual') }}</span>
              <el-input-number v-model="event.count" :min="1" style="width: 80px" />
              <span class="time-label">{{ $t('entryConfig.times') }}</span>
              <el-button text type="primary" @click="addEventFilter(index)">+ {{ $t('entryConfig.addFilter') }}</el-button>
              <el-icon v-if="formData.triggerEvents.length > 1" class="remove-btn" @click="removeTriggerEvent(index)"><Close /></el-icon>
            </div>
          </div>
        </div>
        <!-- 等待时间 -->
        <div class="wait-time-row">
          <span class="time-label">{{ $t('entryConfig.andWithin') }}</span>
          <el-input-number v-model="formData.waitTime" :min="1" style="width: 80px" />
          <el-select v-model="formData.waitTimeUnit" style="width: 100px">
            <el-option :label="$t('entryConfig.minutes')" value="minute" />
            <el-option :label="$t('entryConfig.hours')" value="hour" />
            <el-option :label="$t('entryConfig.days')" value="day" />
          </el-select>
          <span class="time-label">{{ $t('entryConfig.within') }}</span>
        </div>
        <!-- 未完成事件B -->
        <div class="trigger-events-card not-complete">
          <div class="card-header">
            <el-icon><Promotion /></el-icon>
            <span>{{ $t('entryConfig.notCompleteEventB') }}</span>
            <el-button text type="primary" class="add-event-btn" @click="addNotCompleteEvent">
              <el-icon><Plus /></el-icon>
              {{ $t('entryConfig.addEvent') }}
            </el-button>
          </div>
          <div class="card-body">
            <div v-for="(event, index) in formData.notCompleteEvents" :key="index" class="event-row">
              <el-select v-model="event.eventType" style="width: 140px" :placeholder="$t('entryConfig.selectEvent')">
                <el-option v-for="opt in eventOptions" :key="opt.value" :label="opt.label" :value="opt.value" />
              </el-select>
              <el-button text type="primary" @click="addNotCompleteEventFilter(index)">+ {{ $t('entryConfig.addFilter') }}</el-button>
              <el-icon v-if="formData.notCompleteEvents.length > 1" class="remove-btn" @click="removeNotCompleteEvent(index)"><Close /></el-icon>
            </div>
          </div>
        </div>
        <div class="immediate-text">{{ $t('entryConfig.immediateEnter') }}</div>
      </div>

      <!-- 参与限制（定时型单次不显示，因为只参与一次） -->
      <div v-if="formData.flowType !== 'schedule_once'" class="section">
        <div class="section-title">{{ $t('entryConfig.participateLimit') }}</div>
        <div class="participate-limit">
          <el-radio-group v-model="formData.participateType">
            <el-radio value="once">{{ $t('entryConfig.participateOnce') }}</el-radio>
            <el-radio value="multiple">{{ $t('entryConfig.participateMultiple') }}</el-radio>
          </el-radio-group>
          <div v-if="formData.participateType === 'multiple'" class="multiple-config">
            <span class="time-label">{{ $t('entryConfig.sameUserMax') }}</span>
            <el-input-number v-model="formData.maxParticipateCount" :min="1" style="width: 80px" />
            <span class="time-label">{{ $t('entryConfig.timesIn') }}</span>
            <el-input-number v-model="formData.participatePeriod" :min="1" style="width: 80px" />
            <el-select v-model="formData.participatePeriodUnit" style="width: 100px">
              <el-option :label="$t('entryConfig.days')" value="day" />
              <el-option :label="$t('entryConfig.weeks')" value="week" />
              <el-option :label="$t('entryConfig.months')" value="month" />
            </el-select>
          </div>
          <div class="limit-hint">
            {{ formData.participateType === 'once' 
              ? $t('entryConfig.participateOnceHint') 
              : $t('entryConfig.participateMultipleHint', { count: formData.maxParticipateCount, period: formData.participatePeriod, unit: getUnitLabel(formData.participatePeriodUnit) }) 
            }}
          </div>
        </div>
      </div>
    </div>

    <!-- 底部按钮 -->
    <div class="footer-actions">
      <el-button @click="handleCancel">{{ $t('common.cancel') }}</el-button>
      <el-button type="primary" @click="handleSave">{{ $t('common.next') }}</el-button>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useI18n } from 'vue-i18n'
import { Clock, Refresh, Lightning, Check, InfoFilled, Promotion, Plus, Close } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'

const { t } = useI18n()

const props = defineProps({
  initialData: {
    type: Object,
    default: () => ({})
  }
})

const emit = defineEmits(['save', 'cancel'])

const getDefaultFormData = () => ({
  flowType: 'schedule_once',
  // 定时型单次
  entryDate: '',
  entryTime: '09:00',
  // 定时型重复
  startDate: '',
  endDate: '',
  repeatType: 'daily',
  weekDays: [],
  monthDays: [],
  // 触发型
  startTime: '00:00',
  endTime: '00:00',
  triggerEvents: [{ eventType: 'app_click', countType: 'total', count: 1, filters: [] }],
  // 触发型完成A未完成B
  waitTime: 15,
  waitTimeUnit: 'minute',
  notCompleteEvents: [{ eventType: 'app_click', filters: [] }],
  // 参与限制
  participateType: 'once',
  maxParticipateCount: 1,
  participatePeriod: 7,
  participatePeriodUnit: 'day'
})

const formData = ref({
  ...getDefaultFormData(),
  ...props.initialData
})

// 确保数组字段存在
if (!formData.value.triggerEvents?.length) {
  formData.value.triggerEvents = [{ eventType: 'app_click', countType: 'total', count: 1, filters: [] }]
}
if (!formData.value.notCompleteEvents?.length) {
  formData.value.notCompleteEvents = [{ eventType: 'app_click', filters: [] }]
}

const flowTypes = computed(() => [
  { value: 'schedule_once', label: t('entryConfig.scheduleOnce'), icon: 'Clock' },
  { value: 'schedule_repeat', label: t('entryConfig.scheduleRepeat'), icon: 'Refresh' },
  { value: 'trigger_complete_a', label: t('entryConfig.triggerCompleteA'), icon: 'Lightning' },
  { value: 'trigger_complete_a_not_b', label: t('entryConfig.triggerCompleteANotB'), icon: 'Lightning' }
])

const currentTypeHint = computed(() => {
  const hints = {
    schedule_once: t('entryConfig.scheduleOnceHint'),
    schedule_repeat: t('entryConfig.scheduleRepeatHint'),
    trigger_complete_a: t('entryConfig.triggerCompleteAHint'),
    trigger_complete_a_not_b: t('entryConfig.triggerCompleteANotBHint')
  }
  return hints[formData.value.flowType] || ''
})

const weekDayOptions = computed(() => [
  { value: 1, label: t('entryConfig.monday') },
  { value: 2, label: t('entryConfig.tuesday') },
  { value: 3, label: t('entryConfig.wednesday') },
  { value: 4, label: t('entryConfig.thursday') },
  { value: 5, label: t('entryConfig.friday') },
  { value: 6, label: t('entryConfig.saturday') },
  { value: 0, label: t('entryConfig.sunday') }
])

const eventOptions = computed(() => [
  { value: 'app_click', label: '$App ' + t('entryConfig.elementClick') },
  { value: 'page_view', label: t('entryConfig.pageView') },
  { value: 'pay_order', label: t('entryConfig.payOrder') },
  { value: 'add_cart', label: t('entryConfig.addCart') },
  { value: 'view_product', label: t('entryConfig.viewProduct') }
])

const handleFlowTypeChange = (type) => {
  formData.value.flowType = type
}

const addTriggerEvent = () => {
  formData.value.triggerEvents.push({ eventType: 'app_click', countType: 'total', count: 1, filters: [] })
}

const removeTriggerEvent = (index) => {
  formData.value.triggerEvents.splice(index, 1)
}

const addEventFilter = (index) => {
  ElMessage.info(t('entryConfig.filterFeatureDev'))
}

const addNotCompleteEvent = () => {
  formData.value.notCompleteEvents.push({ eventType: 'app_click', filters: [] })
}

const removeNotCompleteEvent = (index) => {
  formData.value.notCompleteEvents.splice(index, 1)
}

const addNotCompleteEventFilter = (index) => {
  ElMessage.info(t('entryConfig.filterFeatureDev'))
}

const getUnitLabel = (unit) => {
  const units = {
    day: t('entryConfig.days'),
    week: t('entryConfig.weeks'),
    month: t('entryConfig.months')
  }
  return units[unit] || unit
}

const handleCancel = () => {
  emit('cancel')
}

const handleSave = () => {
  emit('save', { ...formData.value })
}
</script>

<style scoped lang="scss">
.entry-condition-config {
  padding: 24px;
  height: 100%;
  display: flex;
  flex-direction: column;
}

.steps-header {
  display: flex;
  align-items: flex-start;
  margin-bottom: 24px;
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

.section {
  margin-bottom: 24px;

  .section-title {
    font-size: 14px;
    font-weight: 500;
    color: #303133;
    margin-bottom: 16px;
  }
}

.flow-type-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 12px;

  .flow-type-item {
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 14px 16px;
    border: 1px solid #dcdfe6;
    border-radius: 8px;
    cursor: pointer;
    transition: all 0.2s ease;
    position: relative;

    .type-icon {
      font-size: 16px;
      color: #606266;
    }

    span {
      font-size: 14px;
      color: #303133;
    }

    .check-icon {
      position: absolute;
      top: -1px;
      right: -1px;
      width: 20px;
      height: 20px;
      background: #67C23A;
      color: #fff;
      border-radius: 0 8px 0 8px;
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 12px;
    }

    &:hover {
      border-color: #67C23A;
    }

    &.active {
      border-color: #67C23A;
      background: rgba(103, 194, 58, 0.04);
    }
  }
}

.type-hint {
  display: flex;
  align-items: flex-start;
  gap: 8px;
  margin-top: 16px;
  padding: 12px 16px;
  background: #f5f7fa;
  border-radius: 6px;

  .el-icon {
    color: #909399;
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

.entry-time-row {
  display: flex;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;
  margin-bottom: 16px;

  .time-label {
    font-size: 14px;
    color: #606266;
  }
}

.week-selector {
  margin-top: 16px;
  padding: 16px;
  background: #fafafa;
  border-radius: 8px;

  :deep(.el-checkbox-group) {
    display: flex;
    flex-wrap: wrap;
    gap: 16px;
  }
}

.month-selector {
  margin-top: 16px;
}

.trigger-events-card {
  border: 1px solid #e8e8e8;
  border-radius: 8px;
  margin-bottom: 16px;
  overflow: hidden;

  &.not-complete {
    border-color: #e8e8e8;
  }

  .card-header {
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 12px 16px;
    background: #fafafa;
    border-bottom: 1px solid #e8e8e8;

    .el-icon {
      color: #67C23A;
    }

    span {
      font-size: 14px;
      font-weight: 500;
      color: #303133;
    }

    .add-event-btn {
      margin-left: auto;
    }
  }

  .card-body {
    padding: 16px;
  }

  .event-row {
    display: flex;
    align-items: center;
    gap: 8px;
    flex-wrap: wrap;
    padding: 12px;
    background: #fff;
    border: 1px solid #e8e8e8;
    border-radius: 6px;
    margin-bottom: 12px;

    &:last-child {
      margin-bottom: 0;
    }

    .remove-btn {
      color: #909399;
      cursor: pointer;
      margin-left: auto;

      &:hover {
        color: #F56C6C;
      }
    }
  }
}

.wait-time-row {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 16px;
  padding-left: 8px;

  .time-label {
    font-size: 14px;
    color: #606266;
  }
}

.immediate-text {
  font-size: 14px;
  color: #303133;
  margin-top: 8px;
}

.participate-limit {
  .multiple-config {
    display: flex;
    align-items: center;
    gap: 8px;
    flex-wrap: wrap;
    margin-top: 16px;
    padding: 16px;
    background: #fafafa;
    border-radius: 8px;

    .time-label {
      font-size: 14px;
      color: #606266;
    }
  }

  .limit-hint {
    margin-top: 12px;
    font-size: 13px;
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
</style>
