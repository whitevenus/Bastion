<template>
  <a-modal
    :width="800"
    :visible="visible"
    :title="$t('message.strategyPushMgt.smartSmsStrategy')"
    :confirm-loading="confirmLoading"
    @ok="handleSubmit"
    @cancel="visible = false"
    :afterClose="afterClose"
    destroyOnClose
  >
    <a-form-model ref="ruleForm" layout="vertical" :model="form" :rules="rules">
      <div class="form-content-box">
        <a-row :gutter="16">
          <a-col :span="5">
            <a-form-model-item
              :label="$t('message.strategyPushMgt.enableSms')"
            >
             <a-switch v-model="form.enable_sms" @change="onSwitchChange" />
            </a-form-model-item>
          </a-col>
          <a-col :span="5">
            <a-form-model-item
              :label="$t('message.strategyPushMgt.enableWecom1v1')"
            >
             <a-switch v-model="form.enable_wecom" @change="onSwitchChange" />
            </a-form-model-item>
          </a-col>
        </a-row>
        <div
          v-for="(item, index) in form.strategyList"
          :key="index"
          class="strategy-group"
        >
          <div class="strategy-row" style="margin-top: 12px;">
            <div class="strategy-item">
              <a-form-model-item
                :prop="`strategyList.${index}.strategy_name`"
                :rules="{
                  required: true,
                  message: $t('message.commonUsage.pleaseEnter'),
                  trigger: 'blur'
                }"
                :label="$t('message.strategyStore.strategyName')"
              >
                <a-input
                  :size="$globalSize"
                  v-model="item.strategy_name"
                  :placeholder="$t('message.commonUsage.pleaseEnter')"
                />
              </a-form-model-item>
            </div>
            <div class="strategy-item">
              <a-form-model-item
                :prop="`strategyList.${index}.coupon_id`"
                :rules="{
                  required: true,
                  message: $t('message.pushStrategy.pleaseSelect'),
                  trigger: 'change'
                }"
                :label="$t('message.strategyPushMgt.CouponID')"
              >
                <a-select
                  :size="$globalSize"
                  v-model="item.coupon_id"
                  :placeholder="$t('message.pushStrategy.pleaseSelect')"
                  show-search
                  :filter-option="filterOption"
                  :loading="couponLoading"
                >
                  <a-select-option
                    v-for="coupon in couponList"
                    :key="coupon.value"
                    :value="coupon.value"
                    :title="coupon.label"
                  >
                    {{ coupon.label }}
                  </a-select-option>
                </a-select>
              </a-form-model-item>
            </div>
            <div v-if="form.enable_sms" class="strategy-item">
              <a-form-model-item
                :prop="`strategyList.${index}.content_id`"
                :rules="{
                  required: form.enable_sms,
                  message: $t('message.pushStrategy.pleaseSelect'),
                  trigger: 'change'
                }"
                :label="$t('message.txtManagement.tableTitle1') + ' (SMS)'"
              >
                <a-select
                  :size="$globalSize"
                  v-model="item.content_id"
                  :placeholder="$t('message.pushStrategy.pleaseSelect')"
                  show-search
                  :filter-option="filterOption"
                  :loading="contentLoading"
                >
                  <a-select-option
                    v-for="content in contentList"
                    :key="content.id"
                    :value="content.id"
                    :title="`${content.content_name} (${content.id})`"
                  >
                    {{ content.content_name }} ({{ content.id }})
                  </a-select-option>
                </a-select>
              </a-form-model-item>
            </div>
            <div v-if="form.enable_wecom" class="strategy-item">
              <a-form-model-item
                :prop="`strategyList.${index}.wecom_content_id`"
                :rules="{
                  required: form.enable_wecom,
                  message: $t('message.pushStrategy.pleaseSelect'),
                  trigger: 'change'
                }"
                :label="$t('message.txtManagement.tableTitle1') + ' (WeCom)'"
              >
                <a-select
                  :size="$globalSize"
                  v-model="item.wecom_content_id"
                  :placeholder="$t('message.pushStrategy.pleaseSelect')"
                  show-search
                  :filter-option="filterOption"
                  :loading="contentLoading"
                >
                  <a-select-option
                    v-for="content in weComContentList"
                    :key="content.id"
                    :value="content.id"
                    :title="`${content.content_name} (${content.id})`"
                  >
                    {{ content.content_name }} ({{ content.id }})
                  </a-select-option>
                </a-select>
              </a-form-model-item>
            </div>
            <div class="strategy-delete">
              <a-button
                shape="circle"
                icon="delete"
                :size="$globalSize"
                v-if="form.strategyList.length > 1"
                @click="removeStrategyGroup(index)"
              />
            </div>
          </div>
        </div>
        <a-form-model-item>
          <a-row :gutter="16">
            <a-col :span="4">
              <a-button
                block
                type="dashed"
                icon="plus"
                :size="$globalSize"
                @click="addStrategyGroup"
              >
                {{ $t("message.strategyPushMgt.addStrategy") }}
              </a-button>
            </a-col>
            <a-col :span="4">
              <a-upload
                name="file"
                :multiple="false"
                :show-upload-list="false"
                :before-upload="beforeUpload"
                accept=".xlsx,.xls"
              >
                <a-button
                  block
                  type="dashed"
                  icon="upload"
                  :size="$globalSize"
                  :loading="uploadLoading"
                >
                  {{ $t("message.commonUsage.upload") }}
                </a-button>
              </a-upload>
            </a-col>
          </a-row>
        </a-form-model-item>
        <a-row :gutter="16">
          <a-col :span="24">
            <a-form-model-item
              :label="$t('message.strategyStore.strategyID')"
              prop="selectedStrategies"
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
                v-model="form.selectedStrategies"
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
          </a-col>
        </a-row>
        <a-row :gutter="16">
          <a-col :span="24">
            <a-form-model-item
              :label="$t('message.strategyPushMgt.PushTime')"
              prop="pushTime"
              :rules="{
                required: true,
                message: $t('message.pushStrategy.pleaseSelect'),
                trigger: 'change'
              }"
            >
              <a-select
                :size="$globalSize"
                v-model="form.pushTime"
                :placeholder="$t('message.pushStrategy.pleaseSelect')"
                style="width: 100%"
              >
                <a-select-option
                  v-for="time in reminderTimeOpt"
                  :key="time.value"
                  :value="time.value"
                >
                  {{ time.label }}
                </a-select-option>
              </a-select>
            </a-form-model-item>
          </a-col>
        </a-row>
      </div>
    </a-form-model>
  </a-modal>
</template>

<script>
import contentListService from "@/interface/pages/TxtManagement/contentListService";
import launchStrategyService from "@/interface/pages/Strategy/launchStrategyService";

export default {
  name: "createSmartSmsStrategy",
  props: {},
  data() {
    return {
      visible: false,
      confirmLoading: false,
      form: {
        enable_sms: true,
        enable_wecom: true,
        strategyList: [
          {
            strategy_name: "",
            coupon_id: undefined,
            content_id: undefined,
            wecom_content_id: undefined
          }
        ],
        selectedStrategies: [],
        pushTime: undefined
      },
      rules: {},
      couponList: [],
      couponLoading: false,
      contentList: [],
      weComContentList: [],
      contentLoading: false,
      strategyOptionList: [],
      strategyListLoading: false,
      reminderTimeOpt: [],
      uploadLoading: false
    };
  },
  methods: {
    showModal() {
      this.visible = true;
      this.getCouponList();
      this.getContentList();
      this.getWeComContentList();
      this.getStrategyList();
      this.initReminderTimeOpt();
    },
    initReminderTimeOpt() {
      const options = [];
      for (let hour = 0; hour < 24; hour++) {
        for (let minute = 0; minute < 60; minute += 15) {
          const h = String(hour).padStart(2, '0');
          const m = String(minute).padStart(2, '0');
          const time = `${h}:${m}`;
          options.push({ label: time, value: time });
        }
      }
      this.reminderTimeOpt = options;
    },
    addStrategyGroup() {
      this.form.strategyList.push({
        strategy_name: "",
        coupon_id: undefined,
        content_id: undefined,
        wecom_content_id: undefined
      });
    },
    onSwitchChange() {
      // 确保至少有一个开关为true
      if (!this.form.enable_sms && !this.form.enable_wecom) {
        this.$message.warning('至少需要启用一种推送方式');
        // 恢复之前的状态
        this.$nextTick(() => {
          this.form.enable_sms = true;
        });
      }

      // 清理不需要的字段
      this.form.strategyList.forEach(item => {
        if (!this.form.enable_sms) {
          item.content_id = undefined;
        }
        if (!this.form.enable_wecom) {
          item.wecom_content_id = undefined;
        }
      });
    },
    removeStrategyGroup(index) {
      if (this.form.strategyList.length > 1) {
        this.form.strategyList.splice(index, 1);
      }
    },
    handleSubmit() {
      this.$refs.ruleForm.validate(async (valid) => {
        if (valid) {
          const incompleteGroups = this.form.strategyList.some(item => {
            const missingRequired = !item.strategy_name || !item.coupon_id;
            const missingSms = this.form.enable_sms && !item.content_id;
            const missingWecom = this.form.enable_wecom && !item.wecom_content_id;
            return missingRequired || missingSms || missingWecom;
          });

          if (incompleteGroups) return false;
          this.confirmLoading = true;
          try {
            const params = {
              strategy_all: this.form.strategyList,
              strategy_id: this.form.selectedStrategies.join(","),
              pushTime: this.form.pushTime,
              enable_sms: this.form.enable_sms,
              enable_wecom: this.form.enable_wecom
            };
            const { data: res } = await launchStrategyService.createSmartSmsStrategy(this, { data: params });
            if (res.code == "200") {
              this.$message.success(res.message || "保存成功");
              this.$emit("refresh");
              this.visible = false;
            } else {
              this.$message.error(res.message || "保存失败");
            }
          } catch (error) {
            this.$message.error("提交失败，请重试");
          } finally {
            this.confirmLoading = false;
          }
        }
      });
    },
    afterClose() {
      this.form = {
        enable_sms: true,
        enable_wecom: true,
        strategyList: [
          {
            strategy_name: "",
            coupon_id: undefined,
            content_id: undefined,
            wecom_content_id: undefined
          }
        ],
        selectedStrategies: [],
        pushTime: undefined
      };
      if (this.$refs.ruleForm) {
        this.$refs.ruleForm.clearValidate();
      }
    },
    filterOption(input, option) {
      const text = option.componentOptions.children[0].text || "";
      return text.toLowerCase().indexOf(input.toLowerCase()) >= 0;
    },
    beforeUpload(file) {
      const isValidType = [
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        "application/vnd.ms-excel"
      ].includes(file.type) || file.name.endsWith(".xlsx") || file.name.endsWith(".xls");
      if (!isValidType) {
        this.$message.error("请上传 Excel 文件！");
        return false;
      }
      const isLt10M = file.size / 1024 / 1024 < 10;
      if (!isLt10M) {
        this.$message.error("文件大小不能超过 10MB！");
        return false;
      }
      this.handleFileUpload(file);
      return false;
    },
    async handleFileUpload(file) {
      this.uploadLoading = true;
      try {
        const params = { data: { file } };
        const { data: res } = await launchStrategyService.uploadStrategyExcel(this, params);
        if (res.code == "200") {
          this.form.strategyList = res.data || [];
          this.$message.success(res.message || "文件上传成功");
        } else {
          this.$message.error(res.message || "文件上传失败");
        }
      } catch (error) {
        this.$message.error("文件上传失败，请重试");
      } finally {
        this.uploadLoading = false;
      }
    },
    // 获取优惠券列表
    async getCouponList() {
      this.couponLoading = true;
      try {
        const params = {
          tenantId: localStorage.getItem("tenantId")
        };
        const { data: res } = await contentListService.getCouponOptionTypes(this, params);
        if (res.code == "200") {
          this.couponList = (res.data || []).map(v => ({
            label: `${v.coupon_name} (${v.coupon_id})`,
            value: v.coupon_id,
            ...v
          }));
        } else {
          this.$message.error(res.message || "获取券列表失败");
        }
      } catch (error) {
        this.$message.error("获取券列表失败");
      } finally {
        this.couponLoading = false;
      }
    },
    // 获取短信文案列表
    async getContentList() {
      this.contentLoading = true;
      try {
        const params = { channel: "1" };
        const { data: res } = await contentListService.getAllContentList(this, { params });
        if (res.code == "200") {
          this.contentList = res.data || [];
        } else {
          this.$message.error((res && res.message) || "获取文案列表失败");
        }
      } catch (error) {
        this.$message.error("获取文案列表失败");
      } finally {
        this.contentLoading = false;
      }
    },
    // 获取企业微信1v1文案列表
    async getWeComContentList() {
      this.contentLoading = true;
      try {
        const params = { channel: "5" };
        const { data: res } = await contentListService.getAllContentList(this, { params });
        if (res.code == "200") {
          this.weComContentList = res.data || [];
        } else {
          this.$message.error((res && res.message) || "获取文案列表失败");
        }
      } catch (error) {
        this.$message.error("获取文案列表失败");
      } finally {
        this.contentLoading = false;
      }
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
    }
  }
};
</script>

<style scoped lang="less">
.form-content-box {
  max-height: 500px;
  overflow-y: auto;
  overflow-x: hidden;

  .strategy-group {
    margin-bottom: 16px;

    .strategy-row {
      display: flex;
      gap: 10px;
      align-items: flex-start;

      .strategy-item {
        flex: 1;
        min-width: 150px;
      }

      .strategy-delete {
        flex-shrink: 0;
        display: flex;
        align-items: flex-end;
        padding-top: 30px;
      }
    }
  }
}
</style>
