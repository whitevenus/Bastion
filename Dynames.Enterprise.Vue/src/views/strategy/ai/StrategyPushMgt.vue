<template>
  <div>
    <!--  header-->
    <a-page-header style="width: 105%; margin-left: -20px" title="">
      <template slot="tags">
        <a-breadcrumb>
          <a-breadcrumb-item href="">
            <a-icon type="rocket" />
            <span>{{ $t("message.txtManagement.title1") }}</span>
          </a-breadcrumb-item>
          <a-breadcrumb-item href="">
            <a-icon type="book" />
            <span>{{ $t("message.strategyPushMgt.DelivStrat") }}</span>
          </a-breadcrumb-item>
        </a-breadcrumb>
      </template>
    </a-page-header>
    <div class="page-title">{{ $t("message.strategyPushMgt.DelivStrat") }}</div>

    <div class="search">
      <a-tabs v-model="pageTab" @change="onSearch" :animated="false">
        <a-tab-pane key="all" :tab="$t('message.userAnalysis.all')"></a-tab-pane>
        <a-tab-pane key="run" :tab="$t('message.strategyPushMgt.InProgress')"></a-tab-pane>
        <a-tab-pane key="wait" :tab="$t('message.strategyPushMgt.ToBeStarted')"></a-tab-pane>
        <a-tab-pane key="over" :tab="$t('message.strategyPushMgt.Expired')"></a-tab-pane>
        <a-tab-pane key="stop" :tab="$t('message.strategyPushMgt.Stopped')"></a-tab-pane>
        <div slot="tabBarExtraContent">
          <a-button
            :size="$globalSize"
            type="primary"
            icon="plus-circle"
            style="margin-right: 16px;"
            @click="handleAddSmartSmsStrategy"
          >
            {{ $t("message.strategyPushMgt.smartSmsStrategy") }}
          </a-button>
          <a-button :size="$globalSize" type="primary" icon="plus-circle"  @click="addActivity" style="margin-right: 16px;">
            {{ $t("message.strategyPushMgt.createStrategy") }}
          </a-button>
          <a-dropdown :trigger="['hover']" >
            <a-button :size="$globalSize" type="primary">
              {{ $t("message.strategyPushMgt.fileOperations") }}
              <a-icon type="down" />
            </a-button>
            <a-menu slot="overlay">
              <a-menu-item key="export" @click="showExportModal">
                <a-icon type="export" />
                {{ $t("message.commonUsage.export") }}
              </a-menu-item>
              <a-menu-item key="upload" @click="goToUploadPage">
                <a-icon type="upload" />
                {{ $t("message.commonUsage.upload") }}
              </a-menu-item>
            </a-menu>
          </a-dropdown>
        </div>
      </a-tabs>

      <a-card>
        <a-row :gutter="32">
          <a-col class="gutter-row" :span="7">
            <a-input :size="$globalSize" v-model="strategyName"
              :placeholder="$t('message.strategyManagement.strategyLabel2')">
              <div slot="addonBefore" style="margin-right: 20px">
                {{ $t("message.strategyManagement.strategyLabel2") }}:
              </div>
            </a-input>
          </a-col>
          <a-col class="gutter-row" :span="7">
            <a-input :size="$globalSize" :placeholder="$t('message.strategyManagement.strategyLabel1')"
              v-model="strategyId">
              <div slot="addonBefore" style="margin-right: 20px">
                {{ $t("message.strategyManagement.strategyLabel1") }}:
              </div>
            </a-input>
          </a-col>
          <a-col class="gutter-row" :span="10">
            <a-button :size="$globalSize" style="float: right; width: 100px" type="primary"
              :disabled="strategyListLoading" @click="onSearch">{{ $t("message.commonUsage.search") }}</a-button>
          </a-col>
        </a-row>
      </a-card>

      <div class="content">
        <a-card>
          <a-table :loading="strategyListLoading" class="components-table-demo-nested"
            :columns="tableColumns" :data-source="tableData" :pagination="false" rowKey="strategy_id">
            <a slot="operation" slot-scope="text, record">
              <a-dropdown>
                <a-menu
                  slot="overlay"
                  @click="(e) => handleOptClick(e, record)"
                >
                  <a-menu-item key="addAction" v-if="record.strategy_status !== '2'">
                    {{ $t("message.strategyPushMgt.AddDelivery") }}
                  </a-menu-item>
                  <a-menu-item key="copy" >
                    {{ $t("message.commonUsage.copy") }}
                  </a-menu-item>
                  <a-menu-item key="edit" >
                    {{ $t("message.commonUsage.edit") }}
                  </a-menu-item>
                  <a-menu-item key="delete">
                    {{ $t("message.commonUsage.delete") }}
                  </a-menu-item>
                </a-menu>
                <a-button>
                  操作 <a-icon type="down" />
                </a-button>
              </a-dropdown>
            </a>
            <template slot="strategy_name" slot-scope="text,record">
              <a-popover trigger="hover">
                <template slot="content">
                  <p>{{ text }}</p>
                </template>
                <div v-if="text.length > 20" style="cursor: pointer;color:var(--main-color)" @click="editActivity(record, 'view')">{{ text.substr(0, 20) }} ...</div>
                <div v-else @click="editActivity(record, 'view')" style="cursor: pointer;color:var(--main-color)">{{ text }}</div>
              </a-popover>
            </template>
            <template slot="expiry_start_date" slot-scope="text, recordAll">
              {{ showTime(text) }} ~ {{ showTime(recordAll.expiry_end_date) }}
            </template>
            <template slot="strategy_status" slot-scope="text, recordAll">
              {{ showStatus(recordAll) }}
            </template>
            <template slot="create_time" slot-scope="text">
              {{
                convertToDefaultTimezone(showTime(text, "yyyy-MM-dd hh:mm:ss"))
              }}
            </template>
            <template slot="status" slot-scope="text, record">
              <a-tooltip placement="top" v-if="record.strategy_status !== '2'">
                <template slot="title">
                  <span>{{
                    text
                      ? $t("message.userGroupList.enable")
                      : $t("message.userGroupList.disable")
                  }}</span>
                </template>
                <a-switch :checked="!!text" @click="disabledBtn(record)" />
              </a-tooltip>
            </template>
           <a-table
                slot="expandedRowRender"
                slot-scope="operation"
                :columns="innerColumns"
                :data-source="operation.strategyActionList"
                :pagination="false"
                rowKey="id"
              >
              <template slot="detail_id" slot-scope="text,record">
                  {{ record.action_type == 4 ? (Array.isArray(record.coupon_id) ? record.coupon_id.join(',') : record.coupon_id) : text }}
              </template>
              <template slot="push_time" slot-scope="text">
                {{ text }}
              </template>
              <template slot="send_type" slot-scope="text">
                {{ text == 1 ? $t('message.strategyPushMgt.PlatformSend') : $t('message.strategyPushMgt.IntelligentSend') }}
              </template>
              <span slot="operation" slot-scope="text, record" class="table-operation">
                <a-tooltip placement="top">
                  <template slot="title">
                    <span>{{ $t("message.strategyPushMgt.Details") }}</span>
                  </template>
                  <a-button type="primary" shape="circle" class="detail-btn-icon"
                    @click="editBehavior(record, operation, 'view')" />
                </a-tooltip>

                <a-tooltip placement="top" v-if="operation.strategy_status !== '2'">
                  <template slot="title">
                    <span>{{ $t("message.commonUsage.edit") }}</span>
                  </template>
                  <a-button type="primary" shape="circle" class="edit-btn-icon"
                    @click="editBehavior(record, operation, 'edit')" />
                </a-tooltip>
                <!-- 移除 删除禁用逻辑 v-if="operation.strategy_status !== '2'" -->
                <a-tooltip placement="bottom">
                  <template slot="title">
                    <span>{{ $t("message.commonUsage.delete") }}</span>
                  </template>
                  <a-tooltip placement="top">
                    <a-button type="primary" shape="circle" class="delete-btn-icon"
                      @click="deleteBehavior(record)"></a-button>
                  </a-tooltip>
                  <!-- <a-button  :size="$globalSize"  v-else :disabled="true" type="primary" shape="circle" icon="delete"></a-button> -->
                </a-tooltip>
              </span>
            </a-table>
          </a-table>
          <my-pagination ref="myPaginationRef" :total="tableTotalCount" @change="getStrategyList"></my-pagination>
        </a-card>
      </div>

    <!-- 策略投放信息弹窗 -->
    <strategy-push-dialog ref="strategyPushDialogRef" @confirm="handleSaveStrategy" @refresh="refreshStrategyTable" />
    </div>

    <!-- 行为 -->
    <action-mgt :strategyAction="strategyAction" ref="actionMgtRef" :mode="actionMode" :editData="actionMgtEditData" @refreshStrategyTable="refreshStrategyTable">
    </action-mgt>

    <!-- copy strategy -->
    <copy-strategy ref="copyStrategyRef" @refresh="refreshStrategyTable"></copy-strategy>

    <!-- create smart sms strategy -->
    <create-smart-sms-strategy
      ref="createSmartSmsStrategyRef"
      @refresh="refreshStrategyTable"
    ></create-smart-sms-strategy>

    <!-- export modal -->
    <a-modal
      v-model="exportVisible"
      :title="$t('message.strategyPushMgt.exportStrategy')"
      :maskClosable="false"
      width="600px"
    >
      <template #footer>
        <a-button
          @click="exportVisible = false"
        >
          {{ $t('message.commonUsage.cancel') }}
        </a-button>
        <a-button
          type="primary"
          :loading="exportLoading"
          @click="handleExport"
        >
          {{ $t('message.commonUsage.confirm') }}
        </a-button>
      </template>
      <a-form-model
        ref="exportFormRef"
        :model="exportForm"
        :label-col="{ span: 6 }"
        :wrapper-col="{ span: 16 }"
      >
        <a-form-model-item :label="$t('message.strategyPushMgt.dateRange')" prop="dateRange">
          <a-range-picker
            :size="$globalSize"
            v-model="exportForm.dateRange"
            format="YYYY-MM-DD"
            value-format="YYYY-MM-DD"
            style="width: 100%"
          />
        </a-form-model-item>
        <a-form-model-item :label="$t('message.strategyPushMgt.strategyStatus')" prop="status">
          <a-select
            :size="$globalSize"
            v-model="exportForm.status"
            style="width: 100%"
          >
            <a-select-option value="all">{{ $t('message.userAnalysis.all') }}</a-select-option>
            <a-select-option value="run">{{ $t('message.strategyPushMgt.InProgress') }}</a-select-option>
            <a-select-option value="wait">{{ $t('message.strategyPushMgt.ToBeStarted') }}</a-select-option>
            <a-select-option value="over">{{ $t('message.strategyPushMgt.Expired') }}</a-select-option>
            <a-select-option value="stop">{{ $t('message.strategyPushMgt.Stopped') }}</a-select-option>
          </a-select>
        </a-form-model-item>
      </a-form-model>
    </a-modal>
  </div>
</template>

<script>
import utils from "@/utils";
import moment from "moment";
import launchStrategyService from "@/interface/pages/Strategy/launchStrategyService";
import ActionMgt from "./components/ActionMgt.vue";
import CopyStrategy from "./components/CopyStrategy.vue";
import createSmartSmsStrategy from "./components/createSmartSmsStrategy.vue";
import StrategyPushDialog from "./components/StrategyPushDialog.vue";
import MyPagination from "@/components/MyPagination";
import MyButton from "@/components/MyButton/index";
import { contentChannel } from '../../../utils/constant';


const strategyMainBackup = {
  strategy_id: null,
};
export default {
  name: "StrategyPushMgt",
  components: {
    ActionMgt,
    MyPagination,
    MyButton,
    CopyStrategy,
    createSmartSmsStrategy,
    StrategyPushDialog
  },
  data() {
    return {
      contentChannel,
      pageTab: "all", //tab切换
      tableColumns: [
        {
          title: () => this.$t("message.strategyManagement.strategyLabel1"),
          dataIndex: "strategy_id",
          width: "180",
        },
        {
          title: () => this.$t("message.strategyManagement.strategyLabel2"),
          dataIndex: "strategy_name",
          width: "180",
          scopedSlots: { customRender: "strategy_name" },
        },
        {
          title: () => this.$t("message.strategyStore.timezone"),
          dataIndex: "time_zone",
          width: "180",
        },
        {
          title: () => this.$t("message.strategyPushMgt.StartEndDate"),
          dataIndex: "expiry_start_date",
          width: "260",
          scopedSlots: { customRender: "expiry_start_date" },
        },
        {
          title: () => this.$t("message.userGroupList.status"),
          dataIndex: "strategy_status",
          scopedSlots: { customRender: "strategy_status" },
        },
        // { title: '状态', scopedSlots: { customRender: 'if_valid' }, key: 'if_valid', dataIndex: 'if_valid' },
        {
          title: () => this.$t("message.userGroupList.audienceID"),
          dataIndex: "segment_id",
          width: "180",
        },
        {
          title: () => this.$t("message.strategyPushMgt.InProgressCount"),
          dataIndex: "user_total_count",
        },
        {
          title: () => this.$t("message.userGroupList.creator"),
          dataIndex: "created_user_name",
        },
        {
          title: () => this.$t("message.userGroupList.creationTime"),
          dataIndex: "created_time",
          scopedSlots: { customRender: "create_time" },
        },
        {
          title: () => this.$t("message.userGroupList.operation"),
          key: "op",
          scopedSlots: { customRender: "operation" },
          width: 150,
        },
        {
          title: () => {
            return (
              this.$t("message.userGroupList.disable") +
              "/" +
              this.$t("message.userGroupList.enable")
            );
          },
          align: "center",
          dataIndex: "status",
          key: "status",
          width: 150,
          scopedSlots: { customRender: "status" },
        },
      ], //表格列

      innerColumns: [
        { title: "ID", dataIndex: "id" },
        {
          title: () => this.$t("message.strategyPushMgt.DeliveryType"),
          dataIndex: "action_name",
        },
        {
          title: () => this.$t("message.txtManagement.tableTitle3"),
          dataIndex: "channel_name",
        },
        {
          title: () => this.$t("message.strategyPushMgt.couponsCopywritingID"),
          dataIndex: "detail_id",
          scopedSlots: { customRender: "detail_id" },
        },
        {
          title: () => this.$t("message.strategyPushMgt.DelivTitle"),
          dataIndex: "detail_name",
          ellipsis: true,
        },
        {
          title: () => this.$t("message.strategyPushMgt.PushTime"),
          dataIndex: "push_time",
          scopedSlots: { customRender: "push_time" },
        },
        {
          title: () => this.$t("message.strategyPushMgt.SendType"),
          dataIndex: "send_type",
          scopedSlots: { customRender: "send_type" },
        },
        {
          title: () => this.$t("message.userGroupList.operation"),
          dataIndex: "operation",
          scopedSlots: { customRender: "operation" },
          width: 170,
        },
      ],
      tableData: [], //表格数据
      tableTotalCount: 0,

      curEditStrategy: {},
      // 导出相关
      exportVisible: false,
      exportLoading: false,
      exportForm: {
        dateRange: [],
        status: 'all'
      },
      strategyAction: {
        strategy_id: null,
        action_type: 1,
        action_name: "塞券",
        channel_id: "2",
        channel_name: "Email",
        detail_id: null,
        detail_name: "",
        push_time: "",
      },
      actionMode: 'add',
      actionMgtEditData: {},
      strategyId: null,
      strategyName: null,
      strategyListLoading: false,
    };
  },
  computed: {},
  mounted() {
    utils.languageChange(
      this,
      { labelCol: 8, wrapperCol: 14 },
      { labelCol: 6, wrapperCol: 16 }
    );
  },

  watch: {},
  methods: {

    // 禁用
    disabledBtn(record) {
      var that = this;
      this.$confirm({
        title:
          record.status == 1
            ? this.$t("message.strategyPushMgt.disableThisStrategyConfirm")
            : this.$t("message.strategyPushMgt.enableThisStrategyConfirm"),
        okText: this.$t("message.userGroupList.confirm"),
        okType: "primary",
        cancelText: this.$t("message.userGroupList.cancel"),
        onOk() {
          return new Promise((resolve, reject) => {
            that.disabledConfirm(record, resolve, reject);
          });
        },
        onCancel() {
          that.$message.warning(
            record.status
              ? that.$t("message.userGroupList.disableThisAudienceCancel")
              : that.$t("message.userGroupList.enableThisAudienceCancel")
          );
        },
      });
    },
    disabledConfirm(record, resolve, reject) {
      let data = {
        ...record,
        status: record.status == 0 ? 1 : 0,
      };
      data.expiry_start_date =
        moment(record.expiry_start_date).format("YYYY-MM-DD") +
        " 00:00:00";

      if (data.strategy_type === "SingleTime") {
        data.expiry_end_date = data.expiry_start_date.replace(
          "00:00:00",
          "23:59:59"
        );
      } else {
        data.expiry_end_date =
          moment(record.expiry_end_date).format("YYYY-MM-DD") +
          " 23:59:59";
      }
      launchStrategyService
        .updStrategy(this, { data })
        .then((response) => {
          let res = response.data;
          if (res.code == 200) {
            this.$message.success(res.message);
            this.pageTab = "all";
            this.getStrategyList();
            resolve();
          } else {
            this.loading_step = false;
            if (res.code !== '400') {
              this.$message.error(res.message);
            }
            reject();
          }
        })
        .catch((error) => {
          this.loading_step = false;
          this.$message.error(error);
          reject();
        });
    },

    //添加行为之后关闭弹窗，刷新页面
    refreshStrategyTable() {
      this.pageTab = "all";
      this.getStrategyList();
    },

    forceUpdate() {
      this.$forceUpdate();
    },
    removeCompletely(record) {
      let _self = this;
      this.$confirm({
        title: this.$t("message.commonUsage.deleteConfirmMsg"),
        okText: this.$t("message.commonUsage.delete"),
        okType: "primary",
        cancelText: this.$t("message.commonUsage.cancel"),
        onOk() {
          return new Promise(function (resolve, reject) {
            _self.delStrategyBack(record.strategy_id, resolve);
          });
        },
        onCancel() {
          console.log("Cancel");
        },
      });
    },
    delStrategyBack(id, resolve = () => { }) {
      let params = {
        strategy_id: id,
      };
      launchStrategyService
        .delStrategyBack(this, { params })
        .then(
          function (response) {
            let res = response.data;
            if (res.code == "200") {
              this.$message.success(res.message);
              this.getStrategyList();
              resolve();
            } else {
              if (res.code !== '400') {
                this.$message.error(res.message);
              }
            }
          }.bind(this)
        )
        .catch((response) => {
          this.$message.error(response);
        });
    },
    addAction(record) {
      this.strategyAction.action_name = "塞券";
      this.strategyAction.action_type = 1;
      this.strategyAction.strategy_id = record.strategy_id;
      this.strategyAction.id = 0;

      this.strategyAction.detail_id = "";
      this.strategyAction.detail_name = "";
      this.strategyAction.time_zone = record.time_zone;
      this.strategyAction.expiry_start_date = record.expiry_start_date;
      this.strategyAction.strategy_type = record.strategy_type;

      this.$refs.actionMgtRef.showModal();
      console.log('showModal','add')
    },
    editBehavior(record, option, mode = "edit") {
      //编辑
      this.actionMode = mode;
      this.strategyAction = { ...record};
      this.actionMgtEditData= { ...record};
      this.$nextTick(() => {
        this.$refs.actionMgtRef.showModal('edit');
      });
    },
    deleteBehavior(record) {
      var that = this;
      this.$confirm({
        title: this.$t("message.commonUsage.delete"),
        okText: this.$t("message.commonUsage.delete"),
        okType: "primary",
        cancelText: this.$t("message.commonUsage.cancel"),
        onOk() {
          return new Promise((resolve, reject) => {
            let body = { id: record.id };
            launchStrategyService
              .delStrategyActionById(that, { data: body })
              .then((response) => {
                let res = response.data;
                if (res.code == 200) {
                  that.$message.success(res.message);
                  that.getStrategyList();
                  resolve();
                } else {
                  that.$message.error(res.message);
                  reject();
                }
              })
              .catch((error) => {
                console.log("查询失败！" + error);
                reject();
              });
          });
        },
        onCancel() {
          that.$message.warning(that.$t("message.txtManagement.txtMgtMsg4"));
        },
      });
    },
    handleAddSmartSmsStrategy() {
      this.$refs.createSmartSmsStrategyRef.showModal();
    },
    // 显示导出弹窗
    showExportModal() {
      this.exportVisible = true;
      this.exportForm.status = this.pageTab;
      this.exportForm.dateRange = [];
    },
    // 导出
    handleExport() {
      this.exportLoading = true;
      const [startDate, endDate] = this.exportForm.dateRange || [];
      const status = this.exportForm.status;
      const timestamp = moment().format('YYYYMMDDHHmmss');
      const fileName = `${this.$t('message.strategyPushMgt.strategyManagement')}_${timestamp}.xlsx`;

      const params = {
        start_date:startDate ? startDate : '',
        end_date:endDate ? endDate : '',
        status,
      };

      launchStrategyService
        .exportStrategyList(this, { params })
        .then((response) => {
          // 创建blob对象
          const blob = new Blob([response.data], {
            type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
          });

          // 创建下载链接
          const url = window.URL.createObjectURL(blob);
          const link = document.createElement('a');
          link.href = url;
          link.download = fileName;
          document.body.appendChild(link);
          link.click();
          document.body.removeChild(link);
          window.URL.revokeObjectURL(url);

          this.$message.success({
            content: this.$t('message.strategyPushMgt.exportSuccess'),
          });
          this.exportVisible = false;
        })
        .catch((error) => {
          console.error('导出失败:', error);
          this.$message.error({
            content: this.$t('message.strategyPushMgt.exportFailed'),
          });
        })
        .finally(() => {
          this.exportLoading = false;
        });
    },
    goToUploadPage() {
      this.$router.push("/strategy/mgmt/uploadStrategy");
    },
    addActivity() {
      this.$refs.strategyPushDialogRef.show(null, "add");
    },
    editActivity(record, mode = "edit") {
      this.$refs.strategyPushDialogRef.show(record, mode);
    },
    delActivity(record) {
      var that = this;
      this.$confirm({
        title: this.$t("message.strategyManagement.operateTip4"),
        okText: this.$t("message.commonUsage.delete"),
        okType: "primary",
        cancelText: this.$t("message.commonUsage.cancel"),
        onOk() {
          return new Promise((resolve, reject) => {
            let body = {
              id: record.id,
              loginId: localStorage.getItem("userId"),
            };
            launchStrategyService
              .delStrategy(that, { params: body })
              .then((response) => {
                let res = response.data;
                if (res.code == 200) {
                  that.$message.success(res.message);
                  resolve();
                  that.getStrategyList();
                } else {
                  that.$message.error(res.message);
                  reject();
                }
              })
              .catch((error) => {
                reject();
                that.$message.error(error);
              });
          });
        },
        onCancel() {
          that.$message.warning(that.$t("message.txtManagement.txtMgtMsg4"));
        },
      });
    },
    // 查询策略列表
    getStrategyList() {
      this.strategyListLoading = true;
      const params = {
        tabName: this.pageTab,
        ...this.$refs.myPaginationRef.pagination,
      }
      this.strategyId && (params.strategyId = this.strategyId);
      this.strategyName && (params.strategyName = this.strategyName);
      launchStrategyService
        .getStrategyList(this, {
          params,
        })
        .then(
          function (response) {
            let res = response.data;
            if (res.code == "200") {
              this.tableData = res.data;
              this.tableTotalCount = res.totalCount;
              this.strategyListLoading = false;
            } else {
              if (res.code !== '400') {
                this.$message.error(res.message);
              }
            }
          }.bind(this)
        )
        .catch((response) => {
          this.$message.error(response);
        });
    },

    moment,

    showTime(value, formate) {
      let type = formate || "yyyy-MM-dd";
      if (typeof value == "undefined" || value == null || value == "") {
        return "-";
      }
      return utils.formatDate(new Date(value), type);
    },
    showStatus(record) {
      let status = "";
      switch (record.strategy_status) {
        case "0":
          status = this.$t("message.strategyPushMgt.Stopped");
          break;
        case "1":
          status = this.$t("message.strategyPushMgt.InProgress");
          break;
        case "2":
          status = this.$t("message.strategyPushMgt.Expired");
          break;
        case "3":
          status = this.$t("message.strategyPushMgt.ToBeStarted");
          break;
        case "4":
          status = this.$t("message.strategyPushMgt.AlreadyDeleted");
          break;
      }
      return status;
    },
    filterOption(input, option) {
      const o = option.componentOptions.children[0].text.toLowerCase()
      return (
        o ? o.indexOf(input.toLowerCase()) >= 0 : false
      );
    },
    onSearch() {
      this.$refs.myPaginationRef.initCurrent();
      this.getStrategyList();
    },
    async handleSaveStrategy(data) {
      const dialogRef = this.$refs.strategyPushDialogRef;
      try {
        let func = data.id ? launchStrategyService.updStrategy : launchStrategyService.createStrategy;

        // 格式化日期，如果子组件已经处理好格式，这里可以简化
        // 子组件在 handleStrategyData 中已经处理了一部分，但 expiry_start_date 的 00:00:00 逻辑通常在提交前
        data.expiry_start_date = moment(data.expiry_start_date).format("YYYY-MM-DD") + " 00:00:00";
        if (data.strategy_type === "SingleTime") {
          data.expiry_end_date = data.expiry_start_date.replace("00:00:00", "23:59:59");
        } else {
          data.expiry_end_date = moment(data.expiry_end_date).format("YYYY-MM-DD") + " 23:59:59";
        }

        const { data: res } = await func(this, { data });
        if (res.code == 200) {
          this.$message.success(res.message);
          this.refreshStrategyTable();
          dialogRef.visible = false;
        } else {
          dialogRef.loading = false;
        }
      } catch (error) {
        console.error(error);
        dialogRef.loading = false;
      } finally {
        dialogRef.loading = false;
      }
    },
    tabChangeXun(val) {
      //多选 但是传给后端只取第一个 新增
      let tab_value = val[0];
      this.strategyAction.detail_id = tab_value.key;
      let label = tab_value.label;
      let index = label ? label.indexOf("(") : 0;
      this.strategyAction.detail_name = label.slice(0, index);
    },
    txtFilterOption(input, option) {
      const o = option.componentOptions.children[0].text.toLowerCase()
      return (

        o ? o.indexOf(input.toLowerCase()) >= 0 : false
      );
    },
    handleOptClick(e, record) {
      switch (e.key) {
        case "addAction":
          this.addAction(record);
          break;
        case "copy":
          this.$refs.copyStrategyRef.show(record);
          break;
        case "edit":
          this.editActivity(record, "edit");
          break;
        case "delete":
          this.delActivity(record);
          break;
      }
    }
  },
};
</script>

<style scoped>
.no-required-text {
  padding-left: 11px;
}

.need-required-text {
  display: inline-block;
  color: #f5222d;
  width: 12px;
}

#strategyManagementModal ::v-deep .ant-card-bordered {
  border: 1px black solid;
}

.icon {
  font-size: 30px;
  color: #ffbc0d;
}

.add-btn {
  margin-left: 10px;
  cursor: pointer;
  color: rgb(255, 188, 13);
  font-size: 18px;
}

.add-btn:hover {
  color: rgba(255, 188, 13, 0.6);
}

.radio-container>>>.ant-radio-wrapper {
  margin-bottom: 10px;
}

.btn-container {
  display: flex;
  justify-content: flex-end;
}

.classification-modification {
  margin-right: 20px;
}

.event-type-tab>>>.ant-radio-button-wrapper {
  border: 1px solid #d8d8d8;
}

.event-type-tab>>>.ant-radio-group-solid .ant-radio-button-wrapper-checked:not(.ant-radio-button-wrapper-disabled) {
  color: #000000;
  background: #e7e7e7;
  border: 1px solid #e7e7e7;
}

.event-type-tab>>>.ant-radio-button-wrapper-disabled {
  background: #fff;
}

.event-type-text {
  width: 200px;
  text-align: center;
}

.filter-rule>>>.ant-form-item-control-wrapper {
  margin-top: 8px;
}

.rule-text {
  color: rgba(0, 0, 0, 0.65);
}

.tfxw-container>>>.ant-radio-button-wrapper {
  height: 120px;
  width: 166px;
  padding-top: 30px;
  text-align: center;
  margin-right: 14px;
  background: #f0f0f0;
  border: none;
  color: #000000;
}

.tfxw-container>>>.ant-radio-group label span {
  display: flex;
  align-items: center;
  justify-content: center;
}

.tfxw-container ::v-deep .ant-radio-button-wrapper.ant-radio-button-wrapper-checked {
  color: var(--font-color);
  background-color: var(--main-color);
  border: none;
}

.tfxw-container ::v-deep .ant-radio-button-wrapper:not(:first-child)::before {
  background-color: transparent;
}

.title-name {
  font-weight: bold;
  color: #000000;
}

.inline-block {
  display: flex;
}

</style>
