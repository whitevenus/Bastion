<template>
  <a-modal
    v-model="visible"
    width="770px"
    :maskClosable="false"
    destroyOnClose
    :closable="!hiddenCancelButton"
    @cancel="handleCancel"
  >
    <template slot="title">
      <div style="text-align: center">
        {{ title || $t("message.strategyStore.strategyInformation") }}
      </div>
    </template>
    <template slot="footer">
      <a-button :size="$globalSize" @click="toPrevious" v-if="currentStep != 0">
        {{ $t("message.commonUsage.previous") }}
      </a-button>
      <a-button :size="$globalSize" type="primary" @click="toNext" v-if="currentStep != 1">
        {{ $t("message.commonUsage.next") }}
      </a-button>
      <a-button
        :size="$globalSize"
        type="primary"
        @click="handleOk"
        v-if="!onlyView && currentStep == 1"
        :loading="loading"
        :disabled="disabledSubmitBtn"
      >
        {{ $t("message.commonUsage.save") }}
      </a-button>
      <a-button :size="$globalSize" @click="visible = false" v-if="!hiddenCancelButton">
        {{ $t("message.commonUsage.cancel") }}
      </a-button>
    </template>
    <a-form-model
      :model="strategyMain"
      ref="ruleForm"
      :rules="rules"
      :label-col="labelCol"
      :wrapper-col="wrapCol"
    >
      <div style="padding:16px 0">
        <a-steps :current="currentStep">
          <a-step v-for="item in steps" :key="item.title" :title="item.title" />
        </a-steps>
      </div>
      <template v-if="currentStep === 0">
        <a-form-model-item :label="$t('message.strategyManagement.strategyLabel2')" prop="strategy_name">
          <a-input
            :size="$globalSize"
            :disabled="onlyView"
            :placeholder="$t('message.strategyStore.pleaseEnterName')"
            type="text"
            v-model="strategyMain.strategy_name"
            style="width: 100%"
          />
        </a-form-model-item>
        <a-form-model-item :label="$t('message.strategyStore.periodicdelivery')" prop="strategy_type">
          <a-radio-group :size="$globalSize" :disabled="onlyView" v-model="strategyMain.strategy_type">
            <a-radio value="SingleTime">{{ $t("message.strategyStore.singleTime") }}</a-radio>
            <a-radio value="Cycle">{{ $t("message.strategyStore.cycle") }}</a-radio>
          </a-radio-group>
        </a-form-model-item>

        <!--<a-form-model-item :label="$t('message.strategyStore.timezone')" prop="time_zone">
          <a-select v-model="strategyMain.time_zone" :disabled="onlyView" :size="$globalSize">
            <a-select-option v-for="timezone in timezoneList" :key="timezone.tz" :value="timezone.tz">
              {{ `${timezone.city}(${timezone.offset})` }}
            </a-select-option>
          </a-select>
        </a-form-model-item>
        <a-form-model-item :label="$t('message.strategyManagement.startDate')" prop="expiry_start_date">
          <a-date-picker
            :size="$globalSize"
            v-model="strategyMain.expiry_start_date"
            format="YYYY-MM-DD"
            style="width: 100%"
            :disabled="onlyView"
          />
        </a-form-model-item>
        <a-row v-if="showTimeZoneWarning" style="margin-bottom: 16px">
          <a-col :span="labelCol.span"></a-col>
          <a-col :span="wrapCol.span">
            <a-tag color="red" style="height: 40px; width: 100%; line-height: 40px">
              {{ $t("message.strategyManagement.timeZoneWarning") }}
            </a-tag>
          </a-col>
        </a-row>-->
        <!--<template v-if="strategyMain.strategy_type === 'Cycle'">
          <a-form-model-item :label="$t('message.strategyStore.repeat')" prop="repeat">
            <a-select v-model="strategyMain.repeat" :disabled="onlyView" :options="repeatOpt" :size="$globalSize" />
          </a-form-model-item>
          <a-form-model-item :label="$t('message.strategyStore.on')" prop="schedule_value">
            <div :class="{ disabled: onlyView || strategyMain.repeat === 'daily' }">
              <a-checkable-tag
                v-for="tag in weekTagsOpt"
                v-model="tag.isChecked"
                :disabled="onlyView"
                :key="tag.value"
                :title="tag.title()"
              >
                {{ tag.label() }}
              </a-checkable-tag>
            </div>
          </a-form-model-item>-->

          <!--<a-form-model-item :label="$t('message.strategyManagement.endDate')" prop="expiry_end_date">
            <a-date-picker
              :size="$globalSize"
              v-model="strategyMain.expiry_end_date"
              format="YYYY-MM-DD"
              style="width: 100%"
              :disabled="onlyView"
              :disabledDate="disabledEndDate"
            />
          </a-form-model-item>-->
        <!--</template>-->
        <template v-if="!hiddenCancelButton">
          <a-form-model-item prop="">
            <span slot="label" class="no-required-text">
              {{ $t("message.strategyManagement.StartActivationStatus") }}
              <a-tooltip placement="topLeft" arrow-point-at-center>
                <template slot="title">
                  {{ $t("message.strategyPushMgt.EnableDisableStrategyExecution") }}
                </template>
                <a-icon type="question-circle" />
              </a-tooltip>
            </span>
            <a-radio-group
              :size="$globalSize"
              :disabled="onlyView"
              style="width: 100%"
              v-model="strategyMain.status"
              @change="forceUpdate"
            >
              <a-radio :value="1">{{ $t("message.commonUsage.yes") }}</a-radio>
              <a-radio :value="0">{{ $t("message.commonUsage.no") }}</a-radio>
            </a-radio-group>
          </a-form-model-item>
          <a-form-model-item :label="$t('message.strategyManagement.TargetAud')" prop="people">
            <a-select
              :size="$globalSize"
              :disabled="onlyView"
              v-model="strategyMain.people"
              show-search
              placeholder="Select a person"
              option-filter-prop="children"
              :filter-option="filterOption"
              @change="peopleChgAdd"
            >
              <a-select-option v-for="item in peoples" :key="item.value" :value="item.value" :title="item.value">
                {{ item.label }} ({{ item.value }})
              </a-select-option>
            </a-select>
          </a-form-model-item>
          <a-form-model-item>
            <span slot="label" class="no-required-text">{{ $t("message.userAnalysis.numberOfPeople") }}</span>
            <a-input :size="$globalSize" disabled v-model="people_number" :reverse="true" style="width: 80px" />
          </a-form-model-item>
        </template>

        <a-form-model-item>
          <span slot="label">
            <span class="need-required-text">*</span>{{ $t("message.strategyManagement.ReceiveMethod") }}
          </span>
          <a-select :size="$globalSize" :disabled="onlyView" v-model="strategyMain.ReceiveMode" show-search placeholder="">
            <a-select-option v-for="item in ReceiveModeOpt" :key="item.value" :value="item.value" :title="item.label">
              {{ item.label }}
            </a-select-option>
          </a-select>
        </a-form-model-item>
      </template>

      <template v-if="currentStep === 1">
        <a-form-model-item :label="$t('message.strategyPushMgt.priority')" prop="priority_rank">
          <a-input
            :size="$globalSize"
            v-model="strategyMain.priority_rank"
            :placeholder="$t('message.strategyPushMgt.priority')"
            :disabled="onlyView"
          />
        </a-form-model-item>

        <a-form-model-item :label="$t('message.strategyPushMgt.useCaseTrackingPeriod')" prop="strategy_tracking_period">
          <a-input
            :size="$globalSize"
            v-model="strategyMain.strategy_tracking_period"
            :placeholder="$t('message.strategyPushMgt.useCaseTrackingPeriod')"
            :disabled="onlyView"
          />
        </a-form-model-item>

        <a-form-model-item :label="$t('message.strategyPushMgt.controlRate')" prop="control_rate">
          <a-input
            :size="$globalSize"
            v-model="strategyMain.control_rate"
            :placeholder="$t('message.strategyPushMgt.controlRate')"
            :disabled="onlyView"
          />
        </a-form-model-item>

        <a-form-model-item :label="$t('message.strategyPushMgt.insertIntoAvoidTable')">
          <a-select :size="$globalSize" v-model="strategyMain.insert_into_avoid_table" :disabled="onlyView">
            <a-select-option :value="1">{{ $t('message.commonUsage.yes') }}</a-select-option>
            <a-select-option :value="0">{{ $t('message.commonUsage.no') }}</a-select-option>
          </a-select>
        </a-form-model-item>

        <a-form-model-item :label="$t('message.strategyPushMgt.excludeFromAvoidTable')">
          <a-select :size="$globalSize" v-model="strategyMain.exclude_from_avoid_table" :disabled="onlyView">
            <a-select-option :value="1">{{ $t('message.commonUsage.yes') }}</a-select-option>
            <a-select-option :value="0">{{ $t('message.commonUsage.no') }}</a-select-option>
          </a-select>
        </a-form-model-item>
        <a-form-model-item :label="$t('message.strategyPushMgt.eduplicateWithOtherUseCase')">
          <a-select :size="$globalSize" v-model="strategyMain.deduplicate_with_other_strategy" :disabled="onlyView">
            <a-select-option :value="1">{{ $t('message.commonUsage.yes') }}</a-select-option>
            <a-select-option :value="0">{{ $t('message.commonUsage.no') }}</a-select-option>
          </a-select>
        </a-form-model-item>
        <a-form-model-item :label="$t('message.strategyPushMgt.dailySmsLimit')">
          <a-select :size="$globalSize" v-model="strategyMain.daily_sms_limit" :disabled="onlyView">
            <a-select-option :value="1">{{ $t('message.commonUsage.yes') }}</a-select-option>
            <a-select-option :value="0">{{ $t('message.commonUsage.no') }}</a-select-option>
          </a-select>
        </a-form-model-item>
        <a-form-model-item :label="$t('message.strategyPushMgt.itemRecall')">
          <a-select :size="$globalSize" v-model="strategyMain.item_recall" :disabled="onlyView">
            <a-select-option :value="1">{{ $t('message.commonUsage.yes') }}</a-select-option>
            <a-select-option :value="0">{{ $t('message.commonUsage.no') }}</a-select-option>
          </a-select>
        </a-form-model-item>
      </template>

      <template v-if="currentStep === 2">
        <a-form-model-item label="优惠券设置" prop="test">
          <a-radio-group v-model="strategyMain.couponType" :disabled="onlyView">
            <a-radio value="1">人工选择</a-radio>
            <a-radio value="2">智能推荐</a-radio>
          </a-radio-group>
        </a-form-model-item>
        <a-form-model-item label="优惠券" prop="manually" v-if="strategyMain.couponType === '1'">
          <a-select :size="$globalSize" v-model="strategyMain.manually" :options="couponOpt" :loading="spinning" :disabled="onlyView" />
        </a-form-model-item>
        <div v-if="strategyMain.couponType === '2'">
          <a-form-model-item label="优惠券" props="couponList">
            <a-select :size="$globalSize" v-model="strategyMain.couponList" mode="multiple" :options="couponOpt" :loading="spinning" :disabled="onlyView" />
          </a-form-model-item>
          <a-form-model-item label="保底券" props="backupList">
            <a-select :size="$globalSize" v-model="strategyMain.backupList" mode="multiple" :options="couponOpt" :loading="spinning" :disabled="onlyView" />
          </a-form-model-item>
        </div>
      </template>
    </a-form-model>
  </a-modal>
</template>

<script>
import moment from "moment";
import { DateTime } from "luxon";
import { timeZoneConstant } from "@/utils/constant";
import userGroupListService from "@/interface/pages/UserGroup/userList";
import contentListService from "@/interface/pages/TxtManagement/contentListService";
import utils from "@/utils";

const strategyMainBackup = {
  people: undefined,
  ReceiveMode: 0,
  manually: '',
  coupons: '',
  backup: '',
  couponList: [],
  backupList: [],
  couponType: '1',
  repeat: "",
  schedule_value: "",
  schedule_value_arr: [],
  strategy_type: "SingleTime",
  strategy_name: "",
  expiry_start_date: moment(),
  expiry_end_date: moment(),
  strategy_level_one_id: 1,
  strategy_level_two_id: 1,
  strategy_level_three_id: 1,
  time_zone: localStorage.getItem("time_zone"),
  segment_id: null,
  user_total_count: 0,
  priority_rank: 1,
  if_control: 1,
  control_rate: 0,
  is_auto: 0,
  status: 1,
  item_recall: 0,
  daily_sms_limit: 0,
  deduplicate_with_other_strategy: 0,
  exclude_from_avoid_table: 0,
  insert_into_avoid_table: 0,
  strategy_tracking_period: '',
};

export default {
  name: "StrategyPushDialog",
  props: {
    title: {
      type: String,
      default: ''
    },
    hiddenCancelButton: {
      type: Boolean,
      default: false
    }
  },
  data() {
    return {
      visible: false,
      loading: false,
      spinning: false,
      curMode: "add",
      currentStep: 0,
      steps: [
        { title: '基本信息' },
        { title: '智能设置' }
      ],
      strategyMain: { ...strategyMainBackup },
      couponOpt: [],
      peoples: [],
      timezoneList: timeZoneConstant.getTimeZoneList(),
      ReceiveModeOpt: [
        { value: 0, label: "mbid" },
        { value: 1, label: "unid" },
      ],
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
      people_number: 0,
      isBefore: false,
      isChanged: false,
      disabledSubmitBtn: false,
      labelCol: { span: 8 },
      wrapCol: { span: 16 },
    };
  },
  computed: {
    onlyView() {
      return this.curMode === "view";
    },
    showTimeZoneWarning() {
      if (this.curMode === "view") return false;
      return this.isChanged && this.isBefore;
    },
    rules() {
      return {
        strategy_name: [{ required: true, message: () => this.$t("message.strategyStore.enterStrategyName"), trigger: "change" }],
        time_zone: [{ required: true, message: () => this.$t("message.strategyStore.selectedTimezone"), trigger: "change" }],
        expiry_start_date: [{ required: true, message: () => this.$t("message.strategyStore.selectStartDate"), trigger: "change" }],
        expiry_end_date: [
          { required: true, message: () => this.$t("message.strategyStore.selectEndDate"), trigger: "change" },
          {
            validator: (rule, value, callback) => {
              const startDate = this.strategyMain.expiry_start_date;
              if (startDate && value && moment(value).isBefore(moment(startDate))) {
                callback(new Error(this.$t("message.strategyStore.notBeEarlier")));
              } else {
                callback();
              }
            },
            trigger: "change"
          }
        ],
        repeat: [{ required: true, message: () => this.$t("message.strategyStore.selectRepeat"), trigger: "change" }],
        schedule_value: [{ required: true, message: () => this.$t("message.strategyStore.selectOne"), trigger: "change" }],
        strategy_type: [{ required: true, message: () => this.$t("message.strategyStore.periodicDeliverySelect"), trigger: "change" }],
        people: [{ required: true, message: () => this.$t("message.strategyManagement.SelectTargetAudience"), trigger: "change" }],
      };
    }
  },
  watch: {
    weekTagsOpt: {
      handler() {
        this.strategyMain.schedule_value_arr = this.weekTagsOpt.filter((item) => item.isChecked).map((item) => item.value);
        this.strategyMain.schedule_value = JSON.stringify(this.strategyMain.schedule_value_arr);
      },
      deep: true,
    },
    "strategyMain.repeat": {
      handler(v) {
        if (v === "daily") {
          this.selectAllWeekTags();
        } else {
          if (!this.strategyMain.id) {
            this.initWeekTagsOpt();
          }
        }
      },
    },
    "strategyMain.time_zone": "handleTimeZoneChange",
    "strategyMain.expiry_start_date": "handleTimeZoneChange",
    visible(v) {
      if (!v) {
        this.resetState();
      }
    }
  },
  mounted() {
    this.userGroupList();
    utils.languageChange(this, { labelCol: 8, wrapperCol: 14 }, { labelCol: 6, wrapperCol: 16 });
  },
  methods: {
    show(record, mode = "add") {
      this.curMode = mode;
      this.currentStep = 0;
      if (mode === "add") {
        this.strategyMain = { ...strategyMainBackup };
        this.initWeekTagsOpt();
        this.people_number = 0;
      } else {
        this.strategyMain = { ...record };
        const schedule_value = record.schedule_value ? JSON.parse(record.schedule_value) : [];
        this.weekTagsOpt = this.weekTagsOpt.map(item => ({
          ...item,
          isChecked: schedule_value.includes(item.value)
        }));
        this.strategyMain.people = record.segment_id;
        this.peopleChgAdd(record.segment_id);
      }
      this.getCouponOptions();
      this.visible = true;
      this.isChanged = false;
      this.isBefore = false;
      this.disabledSubmitBtn = false;
    },
    resetState() {
      this.currentStep = 0;
      this.$refs.ruleForm && this.$refs.ruleForm.resetFields();
    },
    handleCancel() {
      this.visible = false;
    },
    toPrevious() {
      if (this.currentStep > 0) this.currentStep -= 1;
    },
    toNext() {
      this.$refs.ruleForm.validate((valid) => {
        if (valid) {
          this.currentStep += 1;
        }
      });
    },
    handleOk() {
      this.$refs.ruleForm.validate((valid) => {
        if (valid) {
          const data = this.handleStrategyData();
          this.loading = true;
          this.$emit("confirm", data);
        }
      });
    },
    handleStrategyData() {
      const data = JSON.parse(JSON.stringify(this.strategyMain));
      data.strategy_level_id = this.strategyMain.strategy_level_three_id;
      if (data.control_rate !== "" && data.control_rate !== null && data.control_rate !== undefined) {
        let rate = String(data.control_rate).trim();
        data.control_rate = isNaN(rate) ? 0 : rate;
      } else {
        data.control_rate = "0";
      }
      if (!data.strategy_id) data.strategy_id = null;
      if (this.curMode === 'add') data.id = 0;
      return data;
    },
    async getCouponOptions() {
      this.spinning = true;
      try {
        const { data: res } = await contentListService.getCouponOptionTypes(this, { params: { tenantId: localStorage.getItem('tenantId') } });
        if (res.code === '200') {
          this.couponOpt = res.data.map(v => ({ label: v.coupon_name, value: v.coupon_id, ...v }));
        }
      } finally {
        this.spinning = false;
      }
    },
    async userGroupList() {
      try {
        const { data: res } = await userGroupListService.userGroupListOption(this, { params: {} });
        if (res.code == 200) {
          this.peoples = res.data;
        }
      } catch (error) {
        console.log("查询失败！" + error);
      }
    },
    peopleChgAdd(value) {
      const selected = this.peoples.find(item => item.value === value);
      if (selected) {
        this.people_number = selected.user_count;
        this.strategyMain.user_total_count = selected.user_count;
        this.strategyMain.segment_id = selected.value;
      }
    },
    handleTimeZoneChange() {
      this.isChanged = true;
      if (!this.strategyMain.time_zone || !this.strategyMain.expiry_start_date) return;
      try {
        const currentDate = DateTime.local({ zone: this.strategyMain.time_zone });
        let expiryStartISO = this.strategyMain.expiry_start_date instanceof moment ? this.strategyMain.expiry_start_date.toISOString() : this.strategyMain.expiry_start_date;
        if (!expiryStartISO.includes("T")) expiryStartISO = `${expiryStartISO}T00:00:00`;
        const selectedDate = DateTime.fromISO(expiryStartISO).startOf("day");
        const { year, month, day } = selectedDate;
        const selectedDay = DateTime.local(year, month, day, { zone: this.strategyMain.time_zone });
        const currentDay = currentDate.startOf("day");
        this.isBefore = selectedDay < currentDay;
        this.disabledSubmitBtn = selectedDay < currentDay;
      } catch (error) {
        console.error("处理时间时区时出错:", error);
      }
    },
    disabledEndDate(current) {
      const startDate = this.strategyMain.expiry_start_date;
      if (startDate) {
        const startMoment = moment(startDate, "YYYY-MM-DD");
        return current && current < startMoment.endOf("day");
      }
      return false;
    },
    initWeekTagsOpt() {
      this.weekTagsOpt = this.weekTagsOpt.map(item => ({ ...item, isChecked: false }));
    },
    selectAllWeekTags() {
      this.weekTagsOpt = this.weekTagsOpt.map(item => ({ ...item, isChecked: true }));
    },
    forceUpdate() {
      this.$forceUpdate();
    },
    filterOption(input, option) {
      const text = option.componentOptions.children[0].text.toLowerCase();
      return text.indexOf(input.toLowerCase()) >= 0;
    }
  }
};
</script>

<style scoped>
.no-required-text { padding-left: 11px; }
.need-required-text { display: inline-block; color: #f5222d; width: 12px; }
.disabled { pointer-events: none; }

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
::v-deep .ant-steps-item-active .ant-steps-item-icon { border-color: var(--main-color) !important; background-color: var(--main-color) !important; }
::v-deep .ant-steps-item-wait .ant-steps-item-icon { background-color: #fff !important; border-color: var(--main-color) !important; }
</style>
