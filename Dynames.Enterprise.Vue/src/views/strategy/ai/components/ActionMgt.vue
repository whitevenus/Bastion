<!--
  ActionMgtRefactored.vue
  Refactor date: 2025-08-08
  Notes:
  - Cleaned state management & reset logic.
  - Removed redundant fields and noisy logs.
  - Fixed edit-mode initialization (coupons + message text).
  - Safer async/await service calls with error handling.
  - Timezone validation hardened (Luxon).
  - Avoids mutating props; keeps Options API (Vue 2 + Ant Design Vue).
-->

<template>
  <div class="container">
    <a-modal
      :title="mode === 'edit' ? $t('message.strategyPushMgt.EditReminder') : $t('message.pushStrategy.createBehavior')"
      :visible="actionCreateVisible"
      width="700px"
      :maskClosable="false"
      @ok="saveActionHandle"
      @cancel="actionCreateVisibleCancel"
      destroyOnClose
    >
      <template slot="footer">
        <a-button
          :size="$globalSize"
          type="primary"
          :disabled="disabledSubmitBtn || !formData.actionType"
          :loading="loading_sms"
          @click="saveActionHandle"
          v-if="formData.actionType"
        >
          {{ $t('message.pushStrategy.saveAndAddAction') }}
        </a-button>
      </template>

      <a-spin :spinning="formLoading">
        <a-form-model
          ref="actionTypeRef"
          :rules="actionTypeRules"
          :model="formData"
          :label-col="labelCol"
          :wrapper-col="wrapperCol"
        >
          <!-- Step 1: choose action type -->
          <a-form-model-item :label="$t('message.pushStrategy.behaviorSelection')" prop="actionType">
            <a-select
              :size="$globalSize"
              v-model="formData.actionType"
              :options="actionTypeList"
              @change="changeActionType"
            />
          </a-form-model-item>

          <!-- Step 2a: choose message (non-coupon) -->
          <a-form-model-item v-if="!formData.isCoupon && formData.actionType !== '7'" :label="$t('message.pushStrategy.pushMessage')"
            prop="pushTextId"
            :rules="{
              required: true,
              message: $t('message.pushStrategy.pleaseSelect'),
              trigger: 'change'
            }">
            <!-- label-in-value -->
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
                  :key="strategy.strategy_id"
                  :value="strategy.strategy_id"
                  :title="`${strategy.strategy_name} (${strategy.strategy_id})`"
                >
                  {{ strategy.strategy_name }} ({{ strategy.strategy_id }})
                </a-select-option>
              </a-select>
            </a-form-model-item>
          </template>
        </a-form-model>
      </a-spin>
    </a-modal>
  </div>
</template>

<script>
/* eslint-disable vue/no-mutating-props */
import utils from '@/utils';
import { DateTime } from 'luxon';
import SmartCoupon from './SmartCoupon.vue';
import launchStrategyService from '@/interface/pages/Strategy/launchStrategyService';
import contentListService from '@/interface/pages/TxtManagement/contentListService';
import { contentChannel } from '../../../../utils/constant';
import couponService from '@/interface/pages/Coupon/Coupon';
import VirtualSelect from '@/components/VirtualSelect';

const nowPushMap = {
  '1': { channel: '1', langKey: 'smsText', propKey: 'NoteCopywriting' },
  '5': { channel: '5', langKey: 'wecomText', propKey: 'WeChatCopywriting' }
}

export default {
  name: 'ActionMgtRefactored',
  components: {
    SmartCoupon,
    VirtualSelect
  },
  props: {
    strategyAction: { type: Object, default: () => ({}) },
    mode: { type: String, default: 'create' }, // 'create' | 'edit'
    editData: { type: Object, default: () => ({}) }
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
      // labelCol 和 wrapperCol 改为 data 属性，因为 utils.languageChange 需要修改它们
      labelCol: { span: 4 },
      wrapperCol: { span: 20 },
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
    // Maintain your language-size tweak to avoid surprises
    utils.languageChange(this, { labelCol: 6, wrapperCol: 17 }, { labelCol: 4, wrapperCol: 19 });
    this.initReminderTimeOpt();
    this.getStrategyList();
  },
  watch: {
    strategyAction: {
      handler(v) {
        // Auto-refresh list when dialog is open and strategy_id present
        if (v && v.strategy_id && this.actionCreateVisible) {
          this.getStrategyAction();
        }
      },
      deep: true,
      immediate: true
    }
  },
  methods: {
    // ---- helpers -----------------------------------------------------------
    initialFormData() {
      return {
        actionType: null,
        is_auto: 1,
        supplier: '',
        email: '',
        pushTextId: '', // { key, label } from label-in-value select
        pushTextName: '',
        selectedCoupon: [], // array of {key/value,label,...} or raw ids
        selectedGuaranteedCoupons: [], // array of ids or empty
        BindEnterpriseWeChatId:[],
        couponMode: 'manual',
        push_time: '00:00',
        accountId: '',
        time_zone: '',
        send_type:'',
        isCoupon: false,
        // extra fields used by timezone & save
        expiry_start_date: undefined,
        strategy_type: undefined,
        ReissueChannel: [],
        WeChatCopywriting: "",
        NoteCopywriting: ""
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
    },

    // ---- coupon options ----------------------------------------------------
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

    // ---- message options ---------------------------------------------------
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

    // ---- external actions list (for right panel in parent) -----------------
    async getStrategyAction() {
      try {
        const params = { strategy_id: this.strategyAction.strategy_id };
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

    // ---- modal show/hide ---------------------------------------------------
    showModal(mode = 'add') {
      this.$emit('update:mode', mode);
      this.resetState();

      if (mode === 'edit' && this.editData) {
        // Map existing editData to formData
        const actionTypeStr = String(this.editData.action_type || '');
        this.formData = {
          ...this.initialFormData(),
          ...this.formData, // base defaults
          // persist fields from editData
          id:this.editData.id,
          actionType: actionTypeStr,
          isCoupon: Number(this.editData.action_type) === 4,
          is_auto: this.editData.is_auto != null ? this.editData.is_auto : 1,
          pushTextId: this.editData.detail_id || '',
          pushTextName: this.editData.detail_name || '',
          couponMode: this.editData.coupon_mode || 'manual',
          push_time: this.editData.push_time || '00:00',
          accountId: this.editData.accountId || '',
          time_zone: this.editData.time_zone || '',
          send_type: this.editData.send_type || '',
          // guaranteed coupons: comma or array supported
          selectedGuaranteedCoupons: this.editData.coupon_backup
            ? String(this.editData.coupon_backup).split(',').filter(Boolean)
            : [],
          ReissueChannel: this.editData.ReissueChannel || [],
          BindEnterpriseWeChatId: this.editData.BindEnterpriseWeChatId || [],
          WeChatCopywriting: this.editData.WeChatCopywriting,
          NoteCopywriting: this.editData.NoteCopywriting
        };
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
        // 拉取券列表
        if (this.formData.isCoupon) {
          this.getCouponOpt();
        }
        if (Array.isArray(this.editData.coupon_id)) {
          this.formData.selectedCoupon = [...this.editData.coupon_id];
        } else {
          this.formData.selectedCoupon = [];
        }
      }else{
         if (this.formData.isCoupon) {
          this.getCouponOpt();
        }
      }

      // Fetch content for the currently selected actionType (if any)
      this.queryAll();

      this.$nextTick(() => {
        this.actionCreateVisible = true;
      });
    },

   actionCreateVisibleCancel() {
      this.resetState();
      this.actionCreateVisible = false;
      this.$emit('update:visible', false); // 新增，兼容父组件控制
      this.$emit('refreshStrategyTable');
    },

    // ---- events ------------------------------------------------------------
    changeActionType(val) {
      // When action type changes, reset related fields
      this.formData.isCoupon = Number(val) === 4;
      this.formData.selectedCoupon = [];
      this.formData.selectedGuaranteedCoupons = [];
      this.formData.pushTextId = '';
      this.formData.pushTextName = '';

      // Load message/coupon pool accordingly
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
            // fallback: try label attr if provided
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
      // a-select with label-in-value returns { key, label }
      // if (val && typeof val === 'object') {
      //   const { key, label } = val;
      //   this.formData.detail_id = key;
      //   this.formData.textValue = { key, label };

      //   if (label && label.includes('(')) {
      //     this.formData.detail_name = label.slice(0, label.indexOf('('));
      //   } else {
      //     this.formData.detail_name = label;
      //   }
      // }
    },

    // handleChooseCouponChange(val) {
    //   console.log("🚀 ~ handleChooseCouponChange ~ val:", val)
    // },

    handleselectedGuaranteedCouponsChange(value) {
      this.formData.selectedGuaranteedCoupons = value || [];
    },

    handleTimeZoneChange() {
      // Only validate if we have timezone + start date
      if (!this.formData.time_zone || !this.formData.push_time) return;
      if (this.formData.strategy_type === 'Cycle') return;

      try {
        const now = DateTime.local().setZone(this.formData.time_zone);
        // If no explicit expiry_start_date provided, assume today
        let baseDateISO = this.formData.expiry_start_date;
        if (!baseDateISO) {
          baseDateISO = DateTime.local().toISODate(); // YYYY-MM-DD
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

    // ---- save --------------------------------------------------------------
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
            strategy_id: this.strategyAction && this.strategyAction.strategy_id,
            coupon_backup: (this.formData.selectedGuaranteedCoupons || []).toString(),
            coupon_id: (this.formData.selectedCoupon || []).map(item => (item && (item.key || item.value)) || item),
            detail_id: this.formData.pushTextId || '',
            detail_name: this.formData.pushTextName || '',
            action_type: this.formData.actionType,
            action_name: channelLabel,
            content_type: (target && target.content_type) || '',
            BindEnterpriseWeChatId: this.formData.actionType == 9 ? this.formData.BindEnterpriseWeChatId : [],
          };
          await this.saveStrategyAction(payload);
        }
      });
    },

    async saveStrategyAction(data) {
      this.loading_sms = true;
      try {
        const response = await launchStrategyService.saveStrategyAction(this, { data });
        const res = response && response.data;
        if (res && (res.code === 200 || res.code === '200')) {
          this.$message.success(res.message || this.$t('message.common.success'));
          this.actionCreateVisibleCancel();
          await this.getStrategyAction();
        } else {
          this.$message.error((res && res.message) || this.$t('message.common.failed'));
        }
      } catch (error) {
        console.error('saveStrategyAction error:', error);
        this.$message.error(this.$t('message.common.networkError') || 'Network error');
      } finally {
        this.loading_sms = false;
      }
    },
    filterOption(input, option) {
      const text = option.componentOptions.children[0].text || "";
      return text.toLowerCase().indexOf(input.toLowerCase()) >= 0;
    },
    // 获取策略列表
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

    // ---- time options ------------------------------------------------------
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

    // ---- Selection Prompt ------------------------------------------------------
    handleSelectTip(key) {
      return `${this.$t("message.pushStrategy.pleaseSelect")}${this.isZh ? "" : " "}${this.$t(`message.pushStrategy.${key}`)}`;
    }
  }
};
</script>

<style scoped>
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
</style>
