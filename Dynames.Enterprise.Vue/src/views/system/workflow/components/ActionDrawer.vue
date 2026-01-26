
<template>
  <div class="container">
    <a-drawer
      :title="modalTitle"
      :visible="actionCreateVisible"
      width="600px"
      @close="actionCreateVisibleCancel"
      destroyOnClose
    >
      <div >
        <a-spin :spinning="formLoading">
          <a-form-model
            ref="actionTypeRef"
            :rules="actionTypeRules"
            :model="formData"
            :label-col="labelCol"
            :wrapper-col="wrapperCol"
          >
            <!-- Step 2a: choose message (non-coupon) -->
            <a-form-model-item v-if="!formData.isCoupon && formData.actionType !== '7'" :label="$t('message.pushStrategy.pushMessage')"
              prop="pushTextId"
              :rules="{
                required: true,
                message: $t('message.pushStrategy.pleaseSelect'),
                trigger: 'change'
              }">
              <a-select
                :size="$globalSize"
                v-model="formData.pushTextId"
                key="msg-select"
                show-search
                option-filter-prop="children"
                :filter-option="txtFilterOption"
                @change="handlePushTextChange"
                :placeholder="$t('message.pushStrategy.chooseText')"
              >
                <a-select-option
                  v-for="item in push_txts"
                  :key="item.id"
                  :value="item.id"
                  :label="item.content_name"
                  :title="item.content_detail"
                >
                  {{ item.content_name }} ({{ item.id }})
                </a-select-option>
              </a-select>
            </a-form-model-item>

            <!-- Step 2b: choose coupons (coupon mode) -->
            <template v-if="formData.isCoupon">
              <a-form-model-item :label="$t('message.pushStrategy.couponSetting')">
                <a-radio-group v-model="formData.couponMode" :size="$globalSize">
                  <a-radio value="manual">{{ $t('message.pushStrategy.manualSetting') || '人工设置' }}</a-radio>
                  <a-radio value="smart">{{ $t('message.pushStrategy.smartRecommend') || '智能推荐' }}</a-radio>
                </a-radio-group>
              </a-form-model-item>
              <a-form-model-item :label="$t('message.pushStrategy.chooseCoupon')">
                <a-select
                  mode="multiple"
                  :size="$globalSize"
                  :placeholder="$t('message.pushStrategy.chooseCouponPlaceholder')"
                  v-model="formData.selectedCoupon"
                  :options="couponOpt.map(item => ({
                    value: item.coupon_id,
                    label: `${item.coupon_name} (${item.coupon_id})`
                  }))"
                  :max-tag-count="3"
                  show-search
                  allow-clear
                />
              </a-form-model-item>
              <a-form-model-item :label="$t('message.pushStrategy.guaranteedcoupon')">
                <a-select
                  :size="$globalSize"
                  :placeholder="$t('message.pushStrategy.chooseCouponPlaceholder')"
                  v-model="formData.selectedGuaranteedCoupons"
                  :options="couponOpt.map(item => ({
                    value: item.coupon_id,
                    label: `${item.coupon_name} (${item.coupon_id})`
                  }))"
                  :max-tag-count="3"
                  show-search
                  allow-clear
                />
              </a-form-model-item>
            </template>

            <!-- 开始时间（始终显示，如果有开始节点策略类型） -->
            <template v-if="startNodeStrategyType">
              <a-form-model-item :label="$t('message.strategyManagement.startDate')" prop="expiry_start_date">
                <a-date-picker
                  :size="$globalSize"
                  v-model="formData.expiry_start_date"
                  format="YYYY-MM-DD"
                  style="width: 100%"
                />
              </a-form-model-item>
            </template>

            <!-- 重复、在、结束日期（仅在周期类型时显示） -->
            <template v-if="startNodeStrategyType === 'Cycle'">
              <a-form-model-item :label="$t('message.strategyStore.repeat')" prop="repeat">
                <a-select v-model="formData.repeat" :options="repeatOpt" :size="$globalSize" @change="handleRepeatChange" />
              </a-form-model-item>
              <a-form-model-item :label="$t('message.strategyStore.on')" prop="schedule_value">
                <div :class="{ disabled: formData.repeat === 'daily' }">
                  <a-checkable-tag
                    v-for="tag in weekTagsOpt"
                    v-model="tag.isChecked"
                    :key="tag.value"
                    :title="tag.title()"
                  >
                    {{ tag.label() }}
                  </a-checkable-tag>
                </div>
              </a-form-model-item>
              <a-form-model-item :label="$t('message.strategyManagement.endDate')" prop="expiry_end_date">
                <a-date-picker
                  :size="$globalSize"
                  v-model="formData.expiry_end_date"
                  format="YYYY-MM-DD"
                  style="width: 100%"
                  :disabledDate="disabledEndDate"
                />
              </a-form-model-item>
            </template>

            <!-- Step 3: schedule -->
            <a-form-model-item :label="$t('message.pushStrategy.reminderTime')">
              <div class="flex justify-space-between align-item-center grid-gap-16">
                <a-select
                  style="flex: 1"
                  :size="$globalSize"
                  v-model="formData.push_time"
                  :placeholder="$t('message.pushStrategy.pleaseSelectTime')"
                  @change="handleTimeZoneChange"
                  :options="reminderTimeOpt"
                />
                <div style="padding-right: 16px">
                  {{ formData.time_zone }}
                </div>
              </div>
              <a-row v-if="showTimeZoneWarning">
                <a-tag color="red" style="height: 40px; width: 100%; line-height: 40px">
                  {{ $t('message.strategyManagement.timeZoneWarning') }}
                </a-tag>
              </a-row>
            </a-form-model-item>
            <a-form-model-item :label="$t('message.strategyPushMgt.SendType')">
              <div class="flex justify-space-between align-item-center grid-gap-16">
                <a-select
                  style="flex: 1"
                  :size="$globalSize"
                  v-model="formData.send_type"
                  :options="sendTypeOpt"
                />
              </div>
            </a-form-model-item>
            <!-- now push channel action when wechat subscribe -->
            <template v-if="formData.actionType == 6">
              <a-form-model-item :label="$t('message.pushStrategy.reissueChannel')">
                <a-checkbox-group
                  v-model="formData.ReissueChannel"
                  @change="handleChannelChange"
                >
                  <a-checkbox value="5" name="type">
                    {{ $t("message.txtManagement.qwOne") }}
                  </a-checkbox>
                  <a-checkbox value="1" name="type">
                    {{ $t("message.commonUsage.sms") }}
                  </a-checkbox>
                </a-checkbox-group>
              </a-form-model-item>
              <a-form-model-item
                v-for="(item, index) in nowPushList"
                :key="item.key"
                :label="$t(`message.pushStrategy.${item.langKey}`)"
                :prop="item.propKey"
              >
                <div class="channel-line">
                  <a-select
                    :size="$globalSize"
                    v-model="formData[item.propKey]"
                    key="msg-select"
                    show-search
                    option-filter-prop="children"
                    :filter-option="txtFilterOption"
                    :placeholder="$t(`message.pushStrategy.${item.langKey}`)"
                  >
                    <a-select-option
                      v-for="item in handleGetChannelDownList(item.channel)"
                      :key="item.id"
                      :value="item.id"
                      :label="item.content_name"
                      :title="item.content_detail"
                    >
                      {{ item.content_name }} ({{ item.id }})
                    </a-select-option>
                  </a-select>
                  <div class="channel-line-num">{{ index + 1 }}</div>
                </div>
              </a-form-model-item>
            </template>
            <!-- 媒体投放 -->
            <template v-if="formData.actionType == 7">
              <a-form-model-item :label="$t('message.pushStrategy.acconut')">
                <a-input
                  :size="$globalSize"
                  v-model.trim="formData.accountId"
                ></a-input>
              </a-form-model-item>
            </template>
            <template v-if="formData.actionType == 9">
              <a-form-model-item
                :label="$t('message.strategyStore.strategyID')"
                prop="BindEnterpriseWeChatId"
                :rules="{
                  required: true,
                  type: 'array',
                  min: 1,
                  message: $t('message.pushStrategy.pleaseSelect'),
                  trigger: 'change'
                }"
              >
                <a-select
                  mode="multiple"
                  :size="$globalSize"
                  v-model="formData.BindEnterpriseWeChatId"
                  :placeholder="$t('message.pushStrategy.pleaseSelect')"
                  show-search
                  :filter-option="filterOption"
                  :loading="strategyListLoading"
                  style="width: 100%"
                >
                  <a-select-option
                    v-for="strategy in strategyOptionList"
                    :key="strategy.usecase_id"
                    :value="strategy.usecase_id"
                    :title="`${strategy.strategy_name} (${strategy.usecase_id})`"
                  >
                    {{ strategy.strategy_name }} ({{ strategy.usecase_id }})
                  </a-select-option>
                </a-select>
              </a-form-model-item>
            </template>
            <!-- 目标人群和人数已迁移到人群节点 Drawer，这里不再展示 -->
          </a-form-model>
        </a-spin>
      </div>

      <div class="drawer-footer">
        <a-button
          :size="$globalSize"
          type="primary"
          :disabled="disabledSubmitBtn || !formData.actionType"
          :loading="loading_sms"
          @click="saveActionHandle"
          v-if="formData.actionType"
          style="margin-left: 8px;"
        >
          保存
        </a-button>
      </div>
    </a-drawer>
  </div>
</template>

<script>
/* eslint-disable vue/no-mutating-props */
import utils from '@/utils';
import { DateTime } from 'luxon';
import moment from 'moment';
import SmartCoupon from '@/views/strategy/ai/components/SmartCoupon.vue';
import launchStrategyService from '@/interface/pages/Strategy/launchStrategyService';
import contentListService from '@/interface/pages/TxtManagement/contentListService';
import { contentChannel } from '../../../../utils/constant';
import couponService from '@/interface/pages/Coupon/Coupon';
import VirtualSelect from '@/components/VirtualSelect';
import userGroupListService from '@/interface/pages/UserGroup/userList';

const nowPushMap = {
  '1': { channel: '1', langKey: 'smsText', propKey: 'NoteCopywriting' },
  '5': { channel: '5', langKey: 'wecomText', propKey: 'WeChatCopywriting' }
}

export default {
  name: 'ActionDrawer',
  components: {
    SmartCoupon,
    VirtualSelect
  },
  props: {
    strategyAction: { type: Object, default: () => ({}) },
    mode: { type: String, default: 'create' }, // 'create' | 'edit'
    editData: { type: Object, default: () => ({}) },
    ifUsecaseSegment: { type: Number, default: 0 }, // 父级的人群类型：1-策略类型，0-行为类型
    startNodeStrategyType: { type: String, default: null } // 开始节点的投放周期类型
  },
  data() {
    return {
      formData: this.initialFormData(),
      couponOpt: [],
      reminderTimeOpt: [],
      sendTypeOpt: [
        { value: '1', label: this.$t('message.strategyPushMgt.PlatformSend') },
        { value: '2', label: this.$t('message.strategyPushMgt.IntelligentSend') }
      ],
      formLoading: false,
      actionCreateVisible: false,
      modalTitle: '',

      // lists & flags
      actionTypeList: contentChannel.getContentChannel().map(item => ({ ...item, title: item.label })),
      push_txts: [], // Push copy list
      loading_sms: false,
      disabledSubmitBtn: false,
      showTimeZoneWarning: false,
      actionTagList: [],
      copyReissueChannel: [],
      weComTextList: [], // WeCom copy list
      smsTextList: [], // SMS copy list
      nowPushList: [],
      strategyOptionList: [],
      strategyListLoading: false,
      people_number: 0,
      peoples: [],
      repeatOpt: [
        { value: "daily", label: "Daily" },
        { value: "weekly", label: "Weekly" },
      ],
      weekTagsOpt: [
        { value: 6, label: () => this.$t("message.commonUsage.sunday"), isChecked: false, title: () => this.$t("message.strategyStore.sunday") },
        { value: 0, label: () => this.$t("message.commonUsage.monday"), isChecked: false, title: () => this.$t("message.strategyStore.monday") },
        { value: 1, label: () => this.$t("message.commonUsage.tuesday"), isChecked: false, title: () => this.$t("message.strategyStore.tuesday") },
        { value: 2, label: () => this.$t("message.commonUsage.wednesday"), isChecked: false, title: () => this.$t("message.strategyStore.wednesday") },
        { value: 3, label: () => this.$t("message.commonUsage.thursday"), isChecked: false, title: () => this.$t("message.strategyStore.thursday") },
        { value: 4, label: () => this.$t("message.commonUsage.friday"), isChecked: false, title: () => this.$t("message.strategyStore.friday") },
        { value: 5, label: () => this.$t("message.commonUsage.saturday"), isChecked: false, title: () => this.$t("message.strategyStore.saturday") },
      ],
    };
  },
  computed: {
    isZh() {
      try {
        return (localStorage.getItem('i18n') || '').startsWith('zh');
      } catch (e) {
        return true;
      }
    },
    labelCol() {
      return { span: this.isZh ? 5 : 8 };
    },
    wrapperCol() {
      return { span: this.isZh ? 19 : 16 };
    },
    actionTypeRules() {
      return {
        actionType: [
          {
            required: true,
            message: () => this.$t('message.pushStrategy.pleaseSelectAction'),
            trigger: 'change'
          }
        ],
        WeChatCopywriting: [
          {
            required: true,
            message: () => this.handleSelectTip("wecomText"),
            trigger: 'change'
          }
        ],
        NoteCopywriting: [
          {
            required: true,
            message: () => this.handleSelectTip("smsText"),
            trigger: 'change'
          }
        ]
      };
    }
  },
  mounted() {
    utils.languageChange(this, { labelCol: 6, wrapperCol: 17 }, { labelCol: 4, wrapperCol: 19 });
    this.initReminderTimeOpt();
    this.getStrategyList();
    this.userGroupList();
  },
  watch: {
    strategyAction: {
      handler(v) {
        if (v && v.usecase_id && this.actionCreateVisible) {
          this.getStrategyAction();
        }
      },
      deep: true,
      immediate: true
    },
    weekTagsOpt: {
      handler() {
        this.formData.schedule_value_arr = this.weekTagsOpt.filter((item) => item.isChecked).map((item) => item.value);
        this.formData.schedule_value = JSON.stringify(this.formData.schedule_value_arr);
      },
      deep: true,
    },
    "formData.repeat": {
      handler(v) {
        if (v === "daily") {
          this.selectAllWeekTags();
        } else {
          if (!this.formData.id) {
            this.initWeekTagsOpt();
          }
        }
      },
    },
  },
  methods: {
    initialFormData() {
      return {
        actionType: null,
        is_auto: 1,
        supplier: '',
        email: '',
        pushTextId: '',
        pushTextName: '',
        selectedCoupon: [],
        selectedGuaranteedCoupons: [],
        BindEnterpriseWeChatId:[],
        couponMode: 'manual',
        push_time: '00:00',
        accountId: '',
        time_zone: '',
        send_type:'',
        isCoupon: false,
        expiry_start_date: undefined,
        expiry_end_date: undefined,
        strategy_type: undefined,
        repeat: '',
        schedule_value: '',
        schedule_value_arr: [],
        ReissueChannel: [],
        WeChatCopywriting: "",
        NoteCopywriting: "",
        people: undefined
      };
    },
    resetState() {
      this.formData = this.initialFormData();
      this.push_txts = [];
      this.weComTextList = [];
      this.smsTextList = [];
      this.loading_sms = false;
      this.disabledSubmitBtn = false;
      this.showTimeZoneWarning = false;
      this.copyReissueChannel = [];
      this.people_number = 0;
      this.initWeekTagsOpt();
    },

    async getCouponOpt() {
      try {
        const { data: res } = await couponService.getCouponOpt(this, {});
        if (res && (res.code === 200 || res.code === '200')) {
          this.couponOpt = res.data || [];
        } else {
          this.$message.error((res && res.message) || 'Failed to fetch coupons');
        }
      } catch (error) {
        console.error('getCouponOpt error:', error);
        this.$message.error(this.$t('message.common.networkError') || 'Network error');
      }
    },

    async queryAll(channel = null) {
      this.formLoading = true;
      try {
        const params = {
          channel: channel || (this.formData.actionType == '9' ? '1' : this.formData.actionType),
          is_auto: this.formData.is_auto
        };
        const { data: res } = await contentListService.getAllContentList(this, { params });
        if (res && (res.code === 200 || res.code === '200')) {
          const tempList = res.data || [];
          if (channel == '5') {
            this.weComTextList = tempList;
          } else if (channel == '1') {
            this.smsTextList = tempList;
          } else {
            this.push_txts = tempList;
          }
        } else {
          this.$message.error((res && res.message) || 'Failed to fetch content');
        }
      } catch (error) {
        console.error('queryAll error:', error);
        this.$message.error(this.$t('message.common.networkError') || 'Network error');
      } finally {
        this.formLoading = false;
      }
    },

    async getStrategyAction() {
      try {
        const params = { usecase_id: this.strategyAction.usecase_id };
        const response = await launchStrategyService.getStrategyAction(this, { params });
        const res = response && response.data;
        if (res && res.code === 200) {
          this.actionTagList = res.data || [];
        } else {
          this.$message.error((res && res.message) || 'Query failed');
        }
      } catch (error) {
        console.error('getStrategyAction error:', error);
        this.$message.error(this.$t('message.common.networkError') || 'Network error');
      }
    },

    showModal(mode = 'add', node = null) {
      this.$emit('update:mode', mode);
      this.resetState();
      if (mode === 'edit' && this.editData) {
        this.modalTitle = mode === 'edit' ? this.$t('message.strategyPushMgt.EditReminder') : this.$t('message.pushStrategy.createBehavior');
        const actionType = String(this.editData.action_type || '');
        const actionName = contentChannel.getLabelByValue(actionType);
        this.modalTitle = actionName == '提醒' ? '短信' : actionName;
        this.formData = {
          ...this.initialFormData(),
          ...this.formData,
          id:this.editData.id,
          actionType: actionType,
          isCoupon: Number(this.editData.action_type) === 4,
          is_auto: this.editData.is_auto != null ? this.editData.is_auto : 1,
          pushTextId: this.editData.detail_id || '',
          pushTextName: this.editData.detail_name || '',
          couponMode: this.editData.coupon_mode || 'manual',
          push_time: this.editData.push_time || '00:00',
          accountId: this.editData.accountId || '',
          time_zone: this.editData.time_zone || '',
          send_type: this.editData.send_type || '',
          selectedGuaranteedCoupons: this.editData.coupon_backup
            ? String(this.editData.coupon_backup).split(',').filter(Boolean)
            : [],
          ReissueChannel: this.editData.ReissueChannel || [],
          BindEnterpriseWeChatId: this.editData.BindEnterpriseWeChatId || [],
          WeChatCopywriting: this.editData.WeChatCopywriting,
          NoteCopywriting: this.editData.NoteCopywriting,
          people: this.ifUsecaseSegment === 0 ? (this.editData.segment_id || undefined) : undefined,
          expiry_start_date: this.editData.expiry_start_date ? moment(this.editData.expiry_start_date) : undefined,
          expiry_end_date: this.editData.expiry_end_date ? moment(this.editData.expiry_end_date) : undefined,
          repeat: this.editData.repeat || '',
          schedule_value: this.editData.schedule_value || '',
          schedule_value_arr: this.editData.schedule_value ? JSON.parse(this.editData.schedule_value) : [],
        };
        if (this.editData.schedule_value) {
          const schedule_value = JSON.parse(this.editData.schedule_value);
          this.weekTagsOpt = this.weekTagsOpt.map(item => ({
            ...item,
            isChecked: schedule_value.includes(item.value)
          }));
        }
        if (this.ifUsecaseSegment === 0) {
          this.peopleChgAdd(this.editData.segment_id);
        }
        this.copyReissueChannel = JSON.parse(JSON.stringify(this.formData.ReissueChannel));
        if(this.formData.ReissueChannel.length) {
          this.nowPushList = this.formData.ReissueChannel.map(el => nowPushMap[el]);
        }
        if(this.formData.WeChatCopywriting) {
          this.queryAll('5');
        }
        if(this.formData.NoteCopywriting) {
          this.queryAll('1');
        }
        if (this.formData.isCoupon) {
          this.getCouponOpt();
        }
        if (Array.isArray(this.editData.coupon_id)) {
          this.formData.selectedCoupon = [...this.editData.coupon_id];
        } else {
          this.formData.selectedCoupon = [];
        }
      }else{
        if (node && node.type) {
          const actionType = node.type;
          const actionName = contentChannel.getLabelByValue(node.type);
          this.modalTitle = actionName == '提醒' ? '短信' : actionName;
          if (actionType) {
            this.formData.actionType = actionType;
            this.changeActionType(actionType);
          }
        }
         if (this.formData.isCoupon) {
          this.getCouponOpt();
        }
        if (this.startNodeStrategyType) {
          this.formData.expiry_start_date = moment();
          this.formData.strategy_type = this.startNodeStrategyType;
          if (this.startNodeStrategyType === 'Cycle') {
            this.formData.expiry_end_date = moment();
          }
        }
      }

      this.queryAll();

      this.$nextTick(() => {
        this.actionCreateVisible = true;
      });
    },

   actionCreateVisibleCancel() {
      this.resetState();
      this.actionCreateVisible = false;
      this.$emit('update:visible', false);
    },

    changeActionType(val) {
      this.formData.isCoupon = Number(val) === 4;
      this.formData.selectedCoupon = [];
      this.formData.selectedGuaranteedCoupons = [];
      this.formData.pushTextId = '';
      this.formData.pushTextName = '';

      if (this.formData.isCoupon) {
        this.getCouponOpt();
      }
      this.queryAll();
    },

    txtFilterOption(input, option) {
      try {
        let child = '';
        try {
          if (option && option.componentOptions && option.componentOptions.children && option.componentOptions.children.length) {
            const first = option.componentOptions.children[0];
            if (first && typeof first.text === 'string') {
              child = first.text;
            } else if (first && first.elm && typeof first.elm.textContent === 'string') {
              child = first.elm.textContent;
            }
          } else if (option && option.data && option.data.attrs && typeof option.data.attrs.label === 'string') {
            child = option.data.attrs.label;
          }
        } catch (e) { /* noop */ }
        return child.toLowerCase().includes(String(input).toLowerCase());
      } catch (e) {
        return false;
      }
    },

    handlePushTextChange(val) {
      const curPushText = this.push_txts.find(el => el.id === val);
      if(curPushText) {
        this.formData.pushTextName = curPushText.content_name || '';
      }
    },

    handleselectedGuaranteedCouponsChange(value) {
      this.formData.selectedGuaranteedCoupons = value || [];
    },

    handleTimeZoneChange() {
      if (!this.formData.time_zone || !this.formData.push_time) return;
      if (this.formData.strategy_type === 'Cycle') return;

      try {
        const now = DateTime.local().setZone(this.formData.time_zone);
        let baseDateISO = this.formData.expiry_start_date;
        if (!baseDateISO) {
          baseDateISO = DateTime.local().toISODate();
        }
        if (!String(baseDateISO).includes('T')) {
          baseDateISO = `${baseDateISO}T${this.formData.push_time}:00`;
        }
        const selected = DateTime.fromISO(baseDateISO).setZone(this.formData.time_zone);
        const inPast = selected < now;

        this.showTimeZoneWarning = inPast;
        this.disabledSubmitBtn = inPast;
      } catch (error) {
        console.error('handleTimeZoneChange error:', error);
      }
    },

    handleChannelChange(val) {
      const newChannel = val.filter(el => !this.copyReissueChannel.includes(el));
      if(newChannel.includes("5")) {
        this.queryAll('5');
        this.formData.WeChatCopywriting = '';
      }
      if (newChannel.includes('1')) {
        this.queryAll('1');
        this.formData.NoteCopywriting = '';
      }
      this.nowPushList = val.map(el => nowPushMap[el]);
      this.copyReissueChannel = JSON.parse(JSON.stringify(val));
    },

    handleGetChannelDownList(channle) {
      return channle == '1' ? this.smsTextList : this.weComTextList;
    },

    async saveActionHandle() {
      this.$refs.actionTypeRef.validate(async (valid) => {
        if(valid) {
          if (!this.formData.push_time) {
            this.showTimeZoneWarning = true;
            return;
          }
          const channelLabel = contentChannel.getLabelByValue(this.formData.actionType);
          const target = this.push_txts.find(i => i.id === this.formData.pushTextId);
          const payload = {
            ...this.formData,
            usecase_id: this.strategyAction && this.strategyAction.usecase_id,
            coupon_backup: (this.formData.selectedGuaranteedCoupons || []).toString(),
            coupon_id: (this.formData.selectedCoupon || []).map(item => (item && (item.key || item.value)) || item),
            detail_id: this.formData.pushTextId || '',
            detail_name: this.formData.pushTextName || '',
            action_type: this.formData.actionType,
            action_name: channelLabel,
            content_type: (target && target.content_type) || '',
            BindEnterpriseWeChatId: this.formData.actionType == 9 ? this.formData.BindEnterpriseWeChatId : [],
            expiry_start_date: this.formData.expiry_start_date ? (this.formData.expiry_start_date instanceof moment ? this.formData.expiry_start_date.format('YYYY-MM-DD') : this.formData.expiry_start_date) : undefined,
            expiry_end_date: this.formData.expiry_end_date ? (this.formData.expiry_end_date instanceof moment ? this.formData.expiry_end_date.format('YYYY-MM-DD') : this.formData.expiry_end_date) : undefined,
            repeat: this.formData.repeat || '',
            schedule_value: this.formData.schedule_value || '',
          };
          if (this.ifUsecaseSegment === 1) {
            delete payload.people;
            delete payload.segment_id;
            delete payload.user_total_count;
          }
          this.$emit('confirm', payload);
          this.actionCreateVisible = false;
        }
      });
    },

    filterOption(input, option) {
      const text = option.componentOptions.children[0].text || "";
      return text.toLowerCase().indexOf(input.toLowerCase()) >= 0;
    },

    async getStrategyList() {
      this.strategyListLoading = true;
      try {
        const { data: res } = await launchStrategyService.getSmartSmsStrategyList(this, {});
        if (res.code == "200") {
          this.strategyOptionList = res.data || [];
        } else {
          this.$message.error(res.message || "获取策略列表失败");
        }
      } catch (error) {
        this.$message.error("获取策略列表失败");
      } finally {
        this.strategyListLoading = false;
      }
    },

    initReminderTimeOpt() {
      const options = [];
      for (let hour = 0; hour < 24; hour++) {
        for (let minute = 0; minute < 60; minute += 5) {
          const h = String(hour).padStart(2, '0');
          const m = String(minute).padStart(2, '0');
          const time = `${h}:${m}`;
          options.push({ label: time, value: time });
        }
      }
      this.reminderTimeOpt = options;
    },

    handleSelectTip(key) {
      return `${this.$t("message.pushStrategy.pleaseSelect")}${this.isZh ? "" : " "}${this.$t(`message.pushStrategy.${key}`)}`;
    },

    userGroupList() {
      let body = {};
      userGroupListService
        .userGroupListOption(this, { params: body })
        .then((response) => {
          let res = response.data;
          if (res.code == 200) {
            this.peoples = res.data;
          } else {
            if (res.code !== '400') {
              this.$message.error(res.message);
            }
          }
        })
        .catch((error) => {
          console.error('userGroupList error:', error);
        });
    },
    peopleChgAdd(value) {
      this.peoples.some((element) => {
        if (element.value == value) {
          this.people_number = element.user_count;
          this.formData.user_total_count = element.user_count;
          this.formData.segment_id = element.value;
        }
      });
    },

    handleRepeatChange(value) {
      if (value === "daily") {
        this.selectAllWeekTags();
      } else {
        if (!this.formData.id) {
          this.initWeekTagsOpt();
        }
      }
    },
    disabledEndDate(current) {
      const startDate = this.formData.expiry_start_date;
      if (startDate) {
        const startMoment = startDate instanceof moment ? startDate : moment(startDate, "YYYY-MM-DD");
        return current && current < startMoment.endOf("day");
      }
      return false;
    },
    initWeekTagsOpt() {
      this.weekTagsOpt = this.weekTagsOpt.map(item => ({ ...item, isChecked: false }));
    },
    selectAllWeekTags() {
      this.weekTagsOpt = this.weekTagsOpt.map(item => ({ ...item, isChecked: true }));
    }
  }
};
</script>

<style scoped>
.drawer-footer {
  position: absolute;
  right: 0;
  bottom: 0;
  width: 100%;
  border-top: 1px solid #e9e9e9;
  padding: 10px 16px;
  background: #fff;
  text-align: right;
}

.event-type-tab >>> .ant-radio-button-wrapper {
  border: 1px solid #d8d8d8;
}

.event-type-tab >>> .ant-radio-group-solid .ant-radio-button-wrapper-checked:not(.ant-radio-button-wrapper-disabled) {
  color: #000000;
  background: #e7e7e7;
  border: 1px solid #e7e7e7;
}

.event-type-tab >>> .ant-radio-button-wrapper-disabled {
  background: #fff;
}

.event-type-text {
  width: 204px;
  text-align: center;
}

.font-style {
  padding-right: 10px;
  color: #000000;
}

.tag-container {
  height: 130px;
  width: 100%;
}

.tag-item {
  display: inline-block;
  font-size: 16px;
  color: #000000;
  padding: 10px 20px;
  background: #f0f0f0;
  box-shadow: 0px 3px 6px 1px rgba(0, 0, 0, 0.16);
  border-radius: 4px;
  margin-right: 20px;
  margin-bottom: 30px;
}

.tag-item:hover {
  cursor: pointer;
  background-color: var(--main-color);
  color: var(--font-color);
  position: relative;
}

.tag-item[aria-label]:hover:after {
  content: attr(aria-label);
  position: absolute;
  left: 0;
  top: -40px;
  z-index: 20;
  white-space: nowrap;
  color: #000000;
  padding: 4px 8px;
  background-color: #f5f5f5;
  border-radius: 4px;
}

.tag-empty {
  width: 100%;
  height: 130px;
  display: flex;
  font-size: 16px;
  justify-content: center;
  align-items: center;
}

.action-container >>> .ant-modal-body {
  padding-left: 24px !important;
}

.channel-line {
  display: flex;
  align-items: center;
}

.channel-line-num {
  flex-shrink: 0;
  width: 24px;
  height: 24px;
  font-size: 14px;
  line-height: 24px;
  text-align: center;
  margin-left: 8px;
  border-radius: 50%;
  background-color: #f5f5f5;
}

.disabled {
  pointer-events: none;
}

.ant-checkbox-wrapper+.ant-checkbox-wrapper {
  margin-left: 0;
}

.ant-tag-checkable {
  background-color: #ccc;
  color: #fff;
  font-weight: bolder;
  width: 40px;
  height: 40px;
  cursor: pointer;
  line-height: 40px;
  font-size: 16px;
  text-align: center;
}

.ant-tag-checkable-checked {
  background-color: var(--main-color);
  font-weight: bolder;
  width: 40px;
  height: 40px;
  cursor: pointer;
  line-height: 40px;
  font-size: 16px;
  text-align: center;
}

.ant-tag-checkable:not(.ant-tag-checkable-checked):hover {
  color: #fff;
}

::v-deep .ant-steps-item-active .ant-steps-item-icon {
  border-color: var(--main-color) !important;
  background-color: var(--main-color) !important;
}

::v-deep .ant-steps-item-wait .ant-steps-item-icon {
  background-color: #fff !important;
  border-color: var(--main-color) !important;
}

.flex {
  display: flex;
}

.justify-space-between {
  justify-content: space-between;
}

.align-item-center {
  align-items: center;
}

.grid-gap-16 {
  gap: 16px;
}

.no-required-text {
  padding-left: 11px;
}
</style>
