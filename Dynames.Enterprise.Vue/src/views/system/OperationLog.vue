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
            <a-icon type="file-text" />
            <span>{{ $t("message.operationLog.title") }}</span>
          </a-breadcrumb-item>
        </a-breadcrumb>
      </template>
    </a-page-header>
    <div class="page-title" style="margin-bottom: 20px">
      {{ $t("message.operationLog.pageTitle") }}
    </div>

    <!-- search card -->
    <div class="search">
      <a-card>
        <a-row :gutter="32">
          <a-col class="gutter-row" :span="6">
            <a-input
              :size="$globalSize"
              :placeholder="$t('message.operationLog.searchUser')"
              v-model="searchForm.userName"
              allowClear
            >
              <div slot="addonBefore">
                {{ $t("message.operationLog.userName") }}：
              </div>
            </a-input>
          </a-col>
          <a-col class="gutter-row" :span="6">
            <a-select
              :size="$globalSize"
              :placeholder="$t('message.operationLog.selectType')"
              v-model="searchForm.operationType"
              allowClear
              style="width: 100%"
            >
              <a-select-option
                v-for="type in operationTypes"
                :key="type.value"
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
                $t('message.operationLog.startTime'),
                $t('message.operationLog.endTime')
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
                  {{ $t("message.operationLog.tableTitle") }}
                </div>
              </a-col>
              <a-col :span="20">
                <a-button
                  :size="$globalSize"
                  type="primary"
                  class="table-header-button"
                  icon="download"
                  :disabled="tableLoading"
                  @click="handleExport"
                >
                  {{ $t("message.operationLog.export") }}
                </a-button>
              </a-col>
            </a-row>
          </a-layout-header>
          <a-layout-content style="background-color: white; padding-top: 16px;">
            <a-table
              :columns="columns"
              :data-source="logList"
              rowKey="logId"
              :loading="tableLoading"
              :pagination="false"
              :scroll="{ x: 1500 }"
            >
              <template slot="operationType" slot-scope="text">
                <a-tag :color="getTypeColor(text)">{{ text }}</a-tag>
              </template>
              <template slot="success" slot-scope="text">
                <a-tag :color="text ? 'green' : 'red'">
                  {{ text ? $t("message.operationLog.success") : $t("message.operationLog.failed") }}
                </a-tag>
              </template>
              <template slot="operationTime" slot-scope="text">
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
              </template>
            </a-table>
          </a-layout-content>
          <a-layout-footer style="background-color: white">
            <my-pagination
              ref="myPaginationRef"
              @change="getLogList"
              :total="totalCount"
              style="padding-top: 20px"
            ></my-pagination>
          </a-layout-footer>
        </a-layout>
      </a-card>
    </div>

    <!-- detail modal -->
    <a-modal
      :title="$t('message.operationLog.detailTitle')"
      :visible="detailVisible"
      :footer="null"
      @cancel="detailVisible = false"
      width="800px"
      destroyOnClose
    >
      <a-descriptions :column="2" bordered v-if="currentRecord">
        <a-descriptions-item :label="$t('message.operationLog.logId')">
          {{ currentRecord.logId }}
        </a-descriptions-item>
        <a-descriptions-item :label="$t('message.operationLog.userName')">
          {{ currentRecord.userName }}
        </a-descriptions-item>
        <a-descriptions-item :label="$t('message.operationLog.operationType')">
          {{ currentRecord.operationType }}
        </a-descriptions-item>
        <a-descriptions-item :label="$t('message.operationLog.operationObject')">
          {{ currentRecord.operationObject }}
        </a-descriptions-item>
        <a-descriptions-item :label="$t('message.operationLog.success')">
          <a-tag :color="currentRecord.success ? 'green' : 'red'">
            {{ currentRecord.success ? $t("message.operationLog.success") : $t("message.operationLog.failed") }}
          </a-tag>
        </a-descriptions-item>
        <a-descriptions-item :label="$t('message.operationLog.operationTime')">
          {{ convertToDefaultTimezone(showTime(currentRecord.operationTime)) }}
        </a-descriptions-item>
        <a-descriptions-item :label="$t('message.operationLog.ipAddress')" :span="2">
          {{ currentRecord.ipAddress }}
        </a-descriptions-item>
        <a-descriptions-item :label="$t('message.operationLog.requestUrl')" :span="2">
          {{ currentRecord.requestUrl }}
        </a-descriptions-item>
        <a-descriptions-item :label="$t('message.operationLog.requestMethod')">
          {{ currentRecord.requestMethod }}
        </a-descriptions-item>
        <a-descriptions-item :label="$t('message.operationLog.userAgent')" :span="2">
          {{ currentRecord.userAgent }}
        </a-descriptions-item>
        <a-descriptions-item :label="$t('message.operationLog.operationDesc')" :span="2">
          {{ currentRecord.operationDesc }}
        </a-descriptions-item>
        <a-descriptions-item :label="$t('message.operationLog.errorMessage')" :span="2" v-if="!currentRecord.success">
          {{ currentRecord.errorMessage }}
        </a-descriptions-item>
      </a-descriptions>
    </a-modal>
  </div>
</template>

<script>
import operationLogService from "@/interface/pages/System/operationLog";
import MyPagination from "@/components/MyPagination";
import { showTime } from "@/utils/common";

export default {
  name: "OperationLog",
  components: {
    MyPagination,
  },
  data() {
    return {
      searchForm: {
        userName: undefined,
        operationType: undefined,
      },
      dateRange: [],
      tableLoading: false,
      logList: [],
      totalCount: 0,
      operationTypes: [],
      detailVisible: false,
      currentRecord: null,
      columns: [
        {
          title: () => this.$t("message.operationLog.logId"),
          dataIndex: "logId",
          align: "center",
        },
        {
          title: () => this.$t("message.operationLog.userName"),
          dataIndex: "userName",
          align: "center",
        },
        {
          title: () => this.$t("message.operationLog.operationType"),
          dataIndex: "operationType",
          align: "center",
          scopedSlots: { customRender: "operationType" },
        },
        {
          title: () => this.$t("message.operationLog.operationObject"),
          dataIndex: "operationObject",
          align: "center",
        },
        {
          title: () => this.$t("message.operationLog.success"),
          dataIndex: "success",
          align: "center",
          scopedSlots: { customRender: "success" },
        },
        {
          title: () => this.$t("message.operationLog.operationTime"),
          dataIndex: "operationTime",
          align: "center",
          scopedSlots: { customRender: "operationTime" },
        },
        {
          title: () => this.$t("message.operationLog.ipAddress"),
          dataIndex: "ipAddress",
          align: "center",
        },
        {
          title: () => this.$t("message.operationLog.tableAction"),
          dataIndex: "action",
          width: 100,
          align: "center",
          scopedSlots: { customRender: "action" },
        },
      ],
    };
  },
  mounted() {
    this.getOperationTypes();
    this.getLogList();
  },
  methods: {
    showTime,
    getTypeColor(type) {
      const colorMap = {
        创建: "blue",
        更新: "orange",
        删除: "red",
        查询: "green",
        登录: "purple",
        登出: "cyan",
      };
      // 默认使用蓝色，而不是 default（白色）
      return colorMap[type] || "blue";
    },
    async getOperationTypes() {
      try {
        const { data: res } = await operationLogService.getOperationTypes(this, {
          params: {
            tenantId: localStorage.getItem("tenantId"),
          },
        });
        if (res && res.code === "200" && res.data) {
          // 如果后端返回的数据已经是 {value, label} 格式，直接使用；否则转换为字符串
          this.operationTypes = res.data.map((item) => {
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
        console.error("获取操作类型失败", error);
      }
    },
    async getLogList() {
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
        if (this.searchForm.operationType) {
          params.operationType = this.searchForm.operationType;
        }
        if (this.dateRange && this.dateRange.length === 2) {
          params.startTime = this.dateRange[0].format("YYYY-MM-DD HH:mm:ss");
          params.endTime = this.dateRange[1].format("YYYY-MM-DD HH:mm:ss");
        }
        const { data: res } = await operationLogService.getOperationLogList(
          this,
          { params }
        );
        if (res && res.code === "200") {
          this.logList = res.data && res.data.list ? res.data.list : [];
          this.totalCount = res.data && res.data.total ? res.data.total : 0;
        } else {
          this.$message.error(res.message || this.$t("message.operationLog.queryFailed"));
        }
      } catch (error) {
        console.error("查询操作日志失败", error);
        this.$message.error(this.$t("message.operationLog.queryFailed"));
      } finally {
        this.tableLoading = false;
      }
    },
    onSearch() {
      if (this.$refs.myPaginationRef) {
        this.$refs.myPaginationRef.pagination.current = 1;
      }
      this.getLogList();
    },
    async viewDetail(record) {
      try {
        const { data: res } = await operationLogService.getOperationLogDetail(
          this,
          {
            params: {
              logId: record.logId,
              tenantId: localStorage.getItem("tenantId"),
            },
          }
        );
        if (res && res.code === "200" && res.data) {
          this.currentRecord = res.data;
          this.detailVisible = true;
        } else {
          this.$message.error(res.message || this.$t("message.operationLog.queryFailed"));
        }
      } catch (error) {
        console.error("查询日志详情失败", error);
        this.$message.error(this.$t("message.operationLog.queryFailed"));
      }
    },
    async handleExport() {
      try {
        const params = {
          tenantId: localStorage.getItem("tenantId"),
        };
        if (this.searchForm.userName) {
          params.userName = this.searchForm.userName;
        }
        if (this.searchForm.operationType) {
          params.operationType = this.searchForm.operationType;
        }
        if (this.dateRange && this.dateRange.length === 2) {
          params.startTime = this.dateRange[0].format("YYYY-MM-DD HH:mm:ss");
          params.endTime = this.dateRange[1].format("YYYY-MM-DD HH:mm:ss");
        }
        const { data: res } = await operationLogService.exportOperationLog(
          this,
          { params }
        );
        if (res) {
          const blob = new Blob([res], {
            type: "application/vnd.ms-excel",
          });
          const url = window.URL.createObjectURL(blob);
          const link = document.createElement("a");
          link.href = url;
          link.download = `操作日志_${new Date().getTime()}.xlsx`;
          link.click();
          window.URL.revokeObjectURL(url);
          this.$message.success(this.$t("message.operationLog.exportSuccess"));
        }
      } catch (error) {
        console.error("导出操作日志失败", error);
        this.$message.error(this.$t("message.operationLog.exportFailed"));
      }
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
.table-header-button {
  float: right;
}
</style>

