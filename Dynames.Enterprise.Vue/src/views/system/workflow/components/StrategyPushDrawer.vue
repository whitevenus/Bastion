<template>
  <a-drawer
    :visible="visible"
    width="600px"
    destroyOnClose
    @close="handleCancel"
  >
    <template slot="title">
      <div >
        {{ title || $t("message.strategyStore.strategyInformation") }}
      </div>
    </template>

    <div>
      <a-form-model
        :model="strategyMain"
        ref="ruleForm"
        :rules="rules"
        :label-col="labelCol"
        :wrapper-col="wrapCol"
      >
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


      </a-form-model>
    </div>

    <div class="drawer-footer">
      <a-button
        :size="$globalSize"
        type="primary"
        @click="handleOk"
        v-if="!onlyView"
        :loading="loading"
        :disabled="disabledSubmitBtn"
      >
        {{ $t("message.commonUsage.save") }}
      </a-button>
      <a-button :size="$globalSize" @click="visible = false" v-if="!hiddenCancelButton">
        {{ $t("message.commonUsage.cancel") }}
      </a-button>
    </div>
  </a-drawer>
</template>

<script>
import moment from "moment";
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
  name: "StrategyPushDrawer",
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
      strategyMain: { ...strategyMainBackup },
      couponOpt: [],
      peoples: [],
      ReceiveModeOpt: [
        { value: 0, label: "mbid" },
        { value: 1, label: "unid" },
      ],
      people_number: 0,
      disabledSubmitBtn: false,
      labelCol: { span: 6 },
      wrapCol: { span: 18 },
    };
  },
  computed: {
    onlyView() {
      return this.curMode === "view";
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
      if (mode === "add") {
        this.strategyMain = { ...strategyMainBackup };
        this.people_number = 0;
      } else {
        this.strategyMain = { ...record };
        this.strategyMain.people = record.segment_id;
        this.peopleChgAdd(record.segment_id);
      }
      this.getCouponOptions();
      this.visible = true;
      this.disabledSubmitBtn = false;
    },
    resetState() {
      this.$refs.ruleForm && this.$refs.ruleForm.resetFields();
    },
    handleCancel() {
      this.visible = false;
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

.no-required-text {
  padding-left: 11px;
}

.need-required-text {
  display: inline-block;
  color: #f5222d;
  width: 12px;
}
</style>
