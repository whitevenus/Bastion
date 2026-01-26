<template>
  <div>
    <!-- header -->
    <a-page-header style="width: 105%; margin-left: -20px" title="">
      <template slot="tags">
        <a-breadcrumb>
          <a-breadcrumb-item href="">
            <a-icon type="safety-certificate" />
            <span>{{ $t("message.logData.title1") }}</span>
          </a-breadcrumb-item>
          <a-breadcrumb-item href="">
            <a-icon type="safety-certificate" />
            <span>{{ $t("message.securityAudit.title") }}</span>
          </a-breadcrumb-item>
        </a-breadcrumb>
      </template>
    </a-page-header>
    <div class="page-title" style="margin-bottom: 20px">
      {{ $t("message.securityAudit.pageTitle") }}
    </div>

    <!-- search card -->
    <div class="search">
      <a-card>
        <a-row :gutter="32">
          <a-col class="gutter-row" :span="6">
            <a-input
              :size="$globalSize"
              :placeholder="$t('message.securityAudit.searchUser')"
              v-model="searchForm.userName"
              allowClear
            >
              <div slot="addonBefore">
                {{ $t("message.securityAudit.userName") }}：
              </div>
            </a-input>
          </a-col>
          <a-col class="gutter-row" :span="6">
            <a-select
              :size="$globalSize"
              :placeholder="$t('message.securityAudit.selectType')"
              v-model="searchForm.eventType"
              allowClear
              style="width: 100%"
            >
              <a-select-option
                v-for="(type, index) in eventTypes"
                :key="String(type.value) + '-' + index"
                :value="type.value"
              >
                {{ type.label }}
              </a-select-option>
            </a-select>
          </a-col>
          <a-col class="gutter-row" :span="10">
            <a-range-picker
              :size="$globalSize"
              v-model="dateRange"
              :show-time="{ format: 'HH:mm:ss' }"
              format="YYYY-MM-DD HH:mm:ss"
              :placeholder="[
                $t('message.securityAudit.startTime'),
                $t('message.securityAudit.endTime')
              ]"
              style="width: 100%"
            />
          </a-col>
          <a-col class="gutter-row" :span="2">
            <a-button
              :size="$globalSize"
              style="float: right; width: 80px"
              type="primary"
              :disabled="tableLoading"
              @click="onSearch"
            >
              {{ $t("message.userManagement.searchBtn1") }}
            </a-button>
          </a-col>
        </a-row>
      </a-card>
    </div>

    <!-- table card -->
    <div class="content">
      <a-card>
        <a-layout>
          <a-layout-header style="background-color: white; padding: 0;">
            <a-row
              :gutter="16"
              class="table-header-row"
            >
              <a-col :span="4">
                <div class="table-title">
                  {{ $t("message.securityAudit.tableTitle") }}
                </div>
              </a-col>
            </a-row>
          </a-layout-header>
          <a-layout-content style="background-color: white; padding-top: 16px;">
            <a-table
              :columns="columns"
              :data-source="auditList"
              rowKey="auditId"
              :loading="tableLoading"
              :pagination="false"
              :scroll="{ x: 1500 }"
            >
              <template slot="eventType" slot-scope="text">
                <a-tag :color="getTypeColor(text)">{{ getEventTypeLabel(text) }}</a-tag>
              </template>
              <template slot="severity" slot-scope="text">
                <a-tag :color="getSeverityColor(text)">
                  {{ getSeverityLabel(text) }}
                </a-tag>
              </template>
              <template slot="status" slot-scope="text">
                <a-tag :color="getStatusColor(text)">
                  {{ getStatusLabel(text) }}
                </a-tag>
              </template>
              <template slot="auditTime" slot-scope="text">
                <span>{{ convertToDefaultTimezone(showTime(text)) }}</span>
              </template>
              <template slot="action" slot-scope="text, record">
                <a-button
                  type="link"
                  :size="$globalSize"
                  @click="viewDetail(record)"
                >
                  {{ $t("message.commonUsage.view") }}
                </a-button>
                <a-button
                  v-if="record.status === 'unhandled'"
                  type="link"
                  :size="$globalSize"
                  @click="handleAudit(record)"
                >
                  {{ $t("message.securityAudit.handle") }}
                </a-button>
              </template>
            </a-table>
          </a-layout-content>
          <a-layout-footer style="background-color: white">
            <my-pagination
              ref="myPaginationRef"
              @change="getAuditList"
              :total="totalCount"
              style="padding-top: 20px"
            ></my-pagination>
          </a-layout-footer>
        </a-layout>
      </a-card>
    </div>

    <!-- detail modal -->
    <a-modal
      :title="$t('message.securityAudit.detailTitle')"
      :visible="detailVisible"
      :footer="null"
      @cancel="detailVisible = false"
      width="800px"
      destroyOnClose
    >
      <a-descriptions :column="2" bordered v-if="currentRecord">
        <a-descriptions-item :label="$t('message.securityAudit.auditId')">
          {{ currentRecord.auditId }}
        </a-descriptions-item>
        <a-descriptions-item :label="$t('message.securityAudit.userName')">
          {{ currentRecord.userName }}
        </a-descriptions-item>
        <a-descriptions-item :label="$t('message.securityAudit.eventType')">
          {{ currentRecord.eventType }}
        </a-descriptions-item>
        <a-descriptions-item :label="$t('message.securityAudit.severity')">
          <a-tag :color="getSeverityColor(currentRecord.severity)">
            {{ $t(`message.securityAudit.${currentRecord.severity}`) }}
          </a-tag>
        </a-descriptions-item>
        <a-descriptions-item :label="$t('message.securityAudit.status')">
          <a-tag :color="getStatusColor(currentRecord.status)">
            {{ $t(`message.securityAudit.${currentRecord.status}`) }}
          </a-tag>
        </a-descriptions-item>
        <a-descriptions-item :label="$t('message.securityAudit.auditTime')">
          {{ convertToDefaultTimezone(showTime(currentRecord.auditTime)) }}
        </a-descriptions-item>
        <a-descriptions-item :label="$t('message.securityAudit.ipAddress')" :span="2">
          {{ currentRecord.ipAddress }}
        </a-descriptions-item>
        <a-descriptions-item :label="$t('message.securityAudit.requestUrl')" :span="2">
          {{ currentRecord.requestUrl }}
        </a-descriptions-item>
        <a-descriptions-item :label="$t('message.securityAudit.requestMethod')">
          {{ currentRecord.requestMethod }}
        </a-descriptions-item>
        <a-descriptions-item :label="$t('message.securityAudit.userAgent')" :span="2">
          {{ currentRecord.userAgent }}
        </a-descriptions-item>
        <a-descriptions-item :label="$t('message.securityAudit.eventDesc')" :span="2">
          {{ currentRecord.eventDesc }}
        </a-descriptions-item>
        <a-descriptions-item
          v-if="currentRecord.handleUser"
          :label="$t('message.securityAudit.handleUser')"
        >
          {{ currentRecord.handleUser }}
        </a-descriptions-item>
        <a-descriptions-item
          v-if="currentRecord.handleTime"
          :label="$t('message.securityAudit.handleTime')"
        >
          {{ convertToDefaultTimezone(showTime(currentRecord.handleTime)) }}
        </a-descriptions-item>
        <a-descriptions-item
          v-if="currentRecord.handleRemark"
          :label="$t('message.securityAudit.handleRemark')"
          :span="2"
        >
          {{ currentRecord.handleRemark }}
        </a-descriptions-item>
      </a-descriptions>
    </a-modal>

    <!-- handle modal -->
    <a-modal
      :title="$t('message.securityAudit.handleTitle')"
      :visible="handleVisible"
      @ok="confirmHandle"
      @cancel="handleVisible = false"
      :confirmLoading="handleLoading"
      width="600px"
      destroyOnClose
    >
      <a-form-model :model="handleForm" :rules="handleRules" ref="handleForm">
        <a-form-model-item :label="$t('message.securityAudit.handleStatus')" prop="status">
          <a-select v-model="handleForm.status" :size="$globalSize">
            <a-select-option value="handling">
              {{ $t("message.securityAudit.handling") }}
            </a-select-option>
            <a-select-option value="handled">
              {{ $t("message.securityAudit.handled") }}
            </a-select-option>
          </a-select>
        </a-form-model-item>
        <a-form-model-item :label="$t('message.securityAudit.handleRemark')" prop="remark">
          <a-textarea
            v-model="handleForm.remark"
            :rows="4"
            :placeholder="$t('message.securityAudit.handleRemarkPlaceholder')"
          />
        </a-form-model-item>
      </a-form-model>
    </a-modal>
  </div>
</template>

<script>
import securityAuditService from "@/interface/pages/System/securityAudit";
import MyPagination from "@/components/MyPagination";
import { showTime } from "@/utils/common";

export default {
  name: "SecurityAudit",
  components: {
    MyPagination,
  },
  data() {
    return {
      searchForm: {
        userName: undefined,
        eventType: undefined,
      },
      dateRange: [],
      tableLoading: false,
      auditList: [],
      totalCount: 0,
      eventTypes: [],
      detailVisible: false,
      currentRecord: null,
      handleVisible: false,
      handleLoading: false,
      handleForm: {
        status: "handled",
        remark: "",
      },
      handleRules: {
        status: [{ required: true, message: "请选择处理状态", trigger: "change" }],
      },
      columns: [
        {
          title: () => this.$t("message.securityAudit.auditId"),
          dataIndex: "auditId",
          align: "center",
        },
        {
          title: () => this.$t("message.securityAudit.userName"),
          dataIndex: "userName",
          align: "center",
        },
        {
          title: () => this.$t("message.securityAudit.eventType"),
          dataIndex: "eventType",
          align: "center",
          scopedSlots: { customRender: "eventType" },
        },
        {
          title: () => this.$t("message.securityAudit.severity"),
          dataIndex: "severity",
          align: "center",
          scopedSlots: { customRender: "severity" },
        },
        {
          title: () => this.$t("message.securityAudit.status"),
          dataIndex: "status",
          align: "center",
          scopedSlots: { customRender: "status" },
        },
        {
          title: () => this.$t("message.securityAudit.auditTime"),
          dataIndex: "auditTime",
          align: "center",
          scopedSlots: { customRender: "auditTime" },
        },
        {
          title: () => this.$t("message.securityAudit.ipAddress"),
          dataIndex: "ipAddress",
          align: "center",
        },
        {
          title: () => this.$t("message.securityAudit.tableAction"),
          dataIndex: "action",
          width: 150,
          align: "center",
          scopedSlots: { customRender: "action" },
        },
      ],
    };
  },
  mounted() {
    this.getEventTypes();
    this.getAuditList();
  },
  methods: {
    showTime,
    getTypeColor(type) {
      // 支持英文值和中文值的颜色映射
      const colorMap = {
        // 中文值
        登录失败: "red",
        权限异常: "orange",
        数据异常: "purple",
        系统异常: "red",
        // 英文值（常见事件类型）
        LOGIN_FAILED: "red",
        PERMISSION_DENIED: "orange",
        SENSITIVE_OPERATION: "orange",
        DATA_ABNORMAL_ACCESS: "purple",
        API_ABNORMAL_CALL: "purple",
        ACCOUNT_LOCKED: "red",
        ACCOUNT_UNLOCKED: "green",
      };
      // 默认使用蓝色，而不是 default（白色）
      return colorMap[type] || "blue";
    },
    getEventTypeLabel(type) {
      // 从 eventTypes 数组中查找对应的 label
      const typeObj = this.eventTypes.find(t => t.value === type);
      return typeObj ? typeObj.label : type;
    },
    getSeverityColor(severity) {
      const colorMap = {
        low: "cyan",
        medium: "orange",
        high: "red",
        critical: "purple",
      };
      // 默认使用蓝色，而不是 default（白色）
      return colorMap[severity] || "blue";
    },
    getSeverityLabel(severity) {
      if (!severity) return severity;
      const key = `message.securityAudit.${severity}`;
      const translated = this.$t(key);
      // 如果翻译结果和key相同，说明key不存在，返回原始值
      return translated !== key ? translated : severity;
    },
    getStatusColor(status) {
      const colorMap = {
        unhandled: "red",
        handling: "orange",
        handled: "green",
        PENDING: "orange",
      };
      // 默认使用蓝色，而不是 default（白色）
      return colorMap[status] || "blue";
    },
    getStatusLabel(status) {
      if (!status) return status;
      const key = `message.securityAudit.${status}`;
      const translated = this.$t(key);
      // 如果翻译结果和key相同，说明key不存在，返回原始值
      return translated !== key ? translated : status;
    },
    async getEventTypes() {
      try {
        const { data: res } = await securityAuditService.getEventTypes(this, {
          params: {
            tenantId: localStorage.getItem("tenantId"),
          },
        });
        if (res && res.code === "200" && res.data) {
          // 如果后端返回的数据已经是 {value, label} 格式，直接使用；否则转换为字符串
          this.eventTypes = res.data.map((item) => {
            if (typeof item === 'object' && item !== null && item.value && item.label) {
              return {
                value: String(item.value),
                label: String(item.label),
              };
            } else {
              return {
                value: String(item),
                label: String(item),
              };
            }
          });
        }
      } catch (error) {
        console.error("获取事件类型失败", error);
      }
    },
    async getAuditList() {
      this.tableLoading = true;
      try {
        const params = {
          tenantId: localStorage.getItem("tenantId"),
          page: this.$refs.myPaginationRef
            ? this.$refs.myPaginationRef.pagination.current
            : 1,
          pageSize: this.$refs.myPaginationRef
            ? this.$refs.myPaginationRef.pagination.pageSize
            : 10,
        };
        if (this.searchForm.userName) {
          params.userName = this.searchForm.userName;
        }
        if (this.searchForm.eventType) {
          params.eventType = this.searchForm.eventType;
        }
        if (this.dateRange && this.dateRange.length === 2) {
          params.startTime = this.dateRange[0].format("YYYY-MM-DD HH:mm:ss");
          params.endTime = this.dateRange[1].format("YYYY-MM-DD HH:mm:ss");
        }
        const { data: res } = await securityAuditService.getSecurityAuditList(
          this,
          { params }
        );
        if (res && res.code === "200") {
          this.auditList = res.data && res.data.list ? res.data.list : [];
          this.totalCount = res.data && res.data.total ? res.data.total : 0;
        } else {
          this.$message.error(res.message || this.$t("message.securityAudit.queryFailed"));
        }
      } catch (error) {
        console.error("查询安全审计日志失败", error);
        this.$message.error(this.$t("message.securityAudit.queryFailed"));
      } finally {
        this.tableLoading = false;
      }
    },
    onSearch() {
      if (this.$refs.myPaginationRef) {
        this.$refs.myPaginationRef.pagination.current = 1;
      }
      this.getAuditList();
    },
    async viewDetail(record) {
      try {
        const { data: res } = await securityAuditService.getSecurityAuditDetail(
          this,
          {
            params: {
              auditId: record.auditId,
              tenantId: localStorage.getItem("tenantId"),
            },
          }
        );
        if (res && res.code === "200" && res.data) {
          this.currentRecord = res.data;
          this.detailVisible = true;
        } else {
          this.$message.error(res.message || this.$t("message.securityAudit.queryFailed"));
        }
      } catch (error) {
        console.error("查询审计详情失败", error);
        this.$message.error(this.$t("message.securityAudit.queryFailed"));
      }
    },
    handleAudit(record) {
      this.currentRecord = record;
      this.handleForm = {
        status: "handled",
        remark: "",
      };
      this.handleVisible = true;
    },
    async confirmHandle() {
      this.$refs.handleForm.validate(async (valid) => {
        if (valid) {
          this.handleLoading = true;
          try {
            const { data: res } = await securityAuditService.updateSecurityAuditStatus(
              this,
              {
                data: {
                  auditId: this.currentRecord.auditId,
                  status: this.handleForm.status,
                  remark: this.handleForm.remark,
                  tenantId: localStorage.getItem("tenantId"),
                  userId: localStorage.getItem("userId"),
                },
              }
            );
            if (res && res.code === "200") {
              this.$message.success(this.$t("message.securityAudit.handleSuccess"));
              this.handleVisible = false;
              this.getAuditList();
            } else {
              this.$message.error(res.message || this.$t("message.securityAudit.handleFailed"));
            }
          } catch (error) {
            console.error("处理审计日志失败", error);
            this.$message.error(this.$t("message.securityAudit.handleFailed"));
          } finally {
            this.handleLoading = false;
          }
        }
      });
    },
  },
};
</script>

<style scoped>
.page-title {
  font-size: 20px;
  font-weight: 600;
  margin-top: 16px;
}
.search {
  margin-bottom: 16px;
}
.content {
  margin-bottom: 16px;
}
.title {
  font-size: 16px;
  font-weight: 600;
}
.table-header-row {
  border-bottom: 1px solid rgba(0, 0, 0, 0.1);
  margin-bottom: 16px;
  padding: 24px 0 16px 0;
}
.table-title {
  font-size: 16px;
  font-weight: 600;
  color: rgba(0, 0, 0, 0.85);
  line-height: 24px;
}
</style>

