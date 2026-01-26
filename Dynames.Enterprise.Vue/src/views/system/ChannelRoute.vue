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
            <a-icon type="swap" />
            <span>{{ $t("message.channelRoute.title") }}</span>
          </a-breadcrumb-item>
        </a-breadcrumb>
      </template>
    </a-page-header>
    <div class="page-title" style="margin-bottom: 20px">
      {{ $t("message.channelRoute.pageTitle") }}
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
                  {{ $t("message.channelRoute.tableTitle") }}
                </div>
              </a-col>
              <a-col :span="20">
                <a-button
                  :size="$globalSize"
                  type="primary"
                  icon="plus-circle"
                  class="table-header-button"
                  @click="handleAdd"
                >
                  {{ $t("message.channelRoute.addRoute") }}
                </a-button>
              </a-col>
            </a-row>
          </a-layout-header>
          <a-layout-content style="background-color: white; padding-top: 16px;">
            <a-table
              :columns="columns"
              :data-source="routeList"
              rowKey="routeId"
              :loading="tableLoading"
              :pagination="false"
              :scroll="{ x: 1500 }"
            >
              <template slot="channelName" slot-scope="text, record">
                <span>{{ text }}</span>
              </template>
              <template slot="priority" slot-scope="text">
                <a-tag :color="getPriorityColor(text)">{{ text }}</a-tag>
              </template>
              <template slot="status" slot-scope="text">
                <a-tag :color="text === 'enabled' ? 'green' : 'red'">
                  {{ text === 'enabled' ? $t("message.commonUsage.enabled") : $t("message.commonUsage.disabled") }}
                </a-tag>
              </template>
              <template slot="healthStatus" slot-scope="text">
                <a-tag :color="getHealthColor(text)">
                  {{ getHealthText(text) }}
                </a-tag>
              </template>
              <template slot="createdAt" slot-scope="text">
                <span>{{ convertToDefaultTimezone(showTime(text)) }}</span>
              </template>
              <template slot="action" slot-scope="text, record">
                <a-button
                  type="link"
                  :size="$globalSize"
                  @click="handleEdit(record)"
                >
                  {{ $t("message.commonUsage.edit") }}
                </a-button>
                <a-button
                  type="link"
                  :size="$globalSize"
                  @click="handleTest(record)"
                >
                  {{ $t("message.channelRoute.test") }}
                </a-button>
                <a-button
                  type="link"
                  :size="$globalSize"
                  danger
                  @click="handleDelete(record)"
                >
                  {{ $t("message.commonUsage.delete") }}
                </a-button>
              </template>
            </a-table>
          </a-layout-content>
          <a-layout-footer style="background-color: white">
            <my-pagination
              ref="myPaginationRef"
              @change="getRouteList"
              :total="totalCount"
              style="padding-top: 20px"
            ></my-pagination>
          </a-layout-footer>
        </a-layout>
      </a-card>
    </div>

    <!-- Add/Edit Modal -->
    <a-modal
      :title="editModalTitle"
      :visible="editVisible"
      :confirm-loading="editLoading"
      @ok="handleSave"
      @cancel="handleCancel"
      :width="800"
    >
      <a-form-model
        ref="editForm"
        :model="editForm"
        :rules="editRules"
        :label-col="{ span: 6 }"
        :wrapper-col="{ span: 18 }"
      >
        <a-form-model-item :label="$t('message.channelRoute.channelName')" prop="channelName">
          <a-input
            v-model="editForm.channelName"
            :placeholder="$t('message.channelRoute.channelNamePlaceholder')"
            :size="$globalSize"
          />
        </a-form-model-item>
        <a-form-model-item :label="$t('message.channelRoute.routeRule')" prop="routeRule">
          <a-textarea
            v-model="editForm.routeRule"
            :placeholder="$t('message.channelRoute.routeRulePlaceholder')"
            :rows="4"
            :size="$globalSize"
          />
        </a-form-model-item>
        <a-form-model-item :label="$t('message.channelRoute.priority')" prop="priority">
          <a-input-number
            v-model="editForm.priority"
            :min="1"
            :max="100"
            :size="$globalSize"
            style="width: 200px"
          />
        </a-form-model-item>
        <a-form-model-item :label="$t('message.channelRoute.maxRetries')" prop="maxRetries">
          <a-input-number
            v-model="editForm.maxRetries"
            :min="0"
            :max="10"
            :size="$globalSize"
            style="width: 200px"
          />
        </a-form-model-item>
        <a-form-model-item :label="$t('message.channelRoute.retryInterval')" prop="retryInterval">
          <a-input-number
            v-model="editForm.retryInterval"
            :min="1"
            :max="3600"
            :size="$globalSize"
            style="width: 200px"
          />
          <span style="margin-left: 10px; color: #999">
            {{ $t("message.channelRoute.seconds") }}
          </span>
        </a-form-model-item>
        <a-form-model-item :label="$t('message.commonUsage.status')" prop="status">
          <a-radio-group v-model="editForm.status" :size="$globalSize">
            <a-radio value="enabled">{{ $t("message.commonUsage.enabled") }}</a-radio>
            <a-radio value="disabled">{{ $t("message.commonUsage.disabled") }}</a-radio>
          </a-radio-group>
        </a-form-model-item>
        <a-form-model-item :label="$t('message.channelRoute.description')" prop="description">
          <a-textarea
            v-model="editForm.description"
            :placeholder="$t('message.channelRoute.descriptionPlaceholder')"
            :rows="3"
            :size="$globalSize"
          />
        </a-form-model-item>
      </a-form-model>
    </a-modal>
  </div>
</template>

<script>
import channelRouteService from "@/interface/pages/System/channelRoute";
import MyPagination from "@/components/MyPagination";
import { showTime } from "@/utils/common";
import { message, Modal } from "ant-design-vue";

export default {
  name: "ChannelRoute",
  components: {
    MyPagination,
  },
  data() {
    return {
      tableLoading: false,
      routeList: [],
      totalCount: 0,
      editVisible: false,
      editLoading: false,
      currentRecord: null,
      editForm: {
        channelName: "",
        routeRule: "",
        priority: 1,
        maxRetries: 3,
        retryInterval: 60,
        status: "enabled",
        description: "",
      },
      editRules: {
        channelName: [
          { required: true, message: "请输入渠道名称", trigger: "blur" },
        ],
        routeRule: [
          { required: true, message: "请输入路由规则", trigger: "blur" },
        ],
        priority: [
          { required: true, message: "请输入优先级", trigger: "blur" },
        ],
      },
      columns: [
        {
          title: () => this.$t("message.channelRoute.routeId"),
          dataIndex: "routeId",
          align: "center",
        },
        {
          title: () => this.$t("message.channelRoute.channelName"),
          dataIndex: "channelName",
          align: "center",
          scopedSlots: { customRender: "channelName" },
        },
        {
          title: () => this.$t("message.channelRoute.routeRule"),
          dataIndex: "routeRule",
          align: "center",
          ellipsis: true,
        },
        {
          title: () => this.$t("message.channelRoute.priority"),
          dataIndex: "priority",
          align: "center",
          scopedSlots: { customRender: "priority" },
        },
        {
          title: () => this.$t("message.channelRoute.maxRetries"),
          dataIndex: "maxRetries",
          align: "center",
        },
        {
          title: () => this.$t("message.channelRoute.retryInterval"),
          dataIndex: "retryInterval",
          align: "center",
        },
        {
          title: () => this.$t("message.commonUsage.status"),
          dataIndex: "status",
          align: "center",
          scopedSlots: { customRender: "status" },
        },
        {
          title: () => this.$t("message.channelRoute.healthStatus"),
          dataIndex: "healthStatus",
          align: "center",
          scopedSlots: { customRender: "healthStatus" },
        },
        {
          title: () => this.$t("message.channelRoute.createdAt"),
          dataIndex: "createdAt",
          align: "center",
          scopedSlots: { customRender: "createdAt" },
        },
        {
          title: () => this.$t("message.channelRoute.tableAction"),
          dataIndex: "action",
          width: 200,
          align: "center",
          scopedSlots: { customRender: "action" },
        },
      ],
    };
  },
  computed: {
    editModalTitle() {
      return this.currentRecord
        ? this.$t("message.channelRoute.editRoute")
        : this.$t("message.channelRoute.addRoute");
    },
  },
  mounted() {
    this.getRouteList();
  },
  methods: {
    showTime,
    getPriorityColor(priority) {
      if (priority <= 20) return "red";
      if (priority <= 50) return "orange";
      return "green";
    },
    getHealthColor(status) {
      const colorMap = {
        healthy: "green",
        unhealthy: "red",
        unknown: "gray",
      };
      return colorMap[status] || "gray";
    },
    getHealthText(status) {
      const textMap = {
        healthy: this.$t("message.channelRoute.healthy"),
        unhealthy: this.$t("message.channelRoute.unhealthy"),
        unknown: this.$t("message.channelRoute.unknown"),
      };
      return textMap[status] || status;
    },
    async getRouteList() {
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
        const { data: res } = await channelRouteService.getChannelRouteList(
          this,
          { params }
        );
        if (res && res.code === "200") {
          const routeList = res.data && res.data.list ? res.data.list : [];
          // 将路由数据转换为渠道列表（扁平化）
          this.routeList = this.transformRouteData(routeList);
          this.totalCount = res.data && res.data.total ? res.data.total : 0;
        }
      } catch (error) {
        console.error("获取渠道路由列表失败", error);
        message.error(this.$t("message.channelRoute.fetchError"));
      } finally {
        this.tableLoading = false;
      }
    },
    transformRouteData(routeList) {
      // 将路由数据转换为渠道列表（每个渠道一行）
      const channelList = [];
      routeList.forEach((route) => {
        if (route.channels && route.channels.length > 0) {
          route.channels.forEach((channel) => {
            // 格式化路由规则
            const routeRule = this.formatRouteRule(route.matchRules);
            channelList.push({
              routeId: route.routeId,
              routeName: route.routeName,
              channelId: channel.channelId,
              channelName: channel.channelName,
              channelUrl: channel.channelUrl,
              routeRule: routeRule,
              priority: channel.weight || 0,
              maxRetries: (channel.retryConfig && channel.retryConfig.maxAttempts) ? channel.retryConfig.maxAttempts : 0,
              retryInterval: (channel.retryConfig && channel.retryConfig.retryDelay) ? channel.retryConfig.retryDelay : 0,
              status: channel.enabled ? "enabled" : "disabled",
              healthStatus: (channel.healthStatus && typeof channel.healthStatus === 'string') ? channel.healthStatus.toLowerCase() : "unknown",
              createdAt: channel.createdAt || route.createdAt,
              // 保留原始数据用于编辑
              _originalRoute: route,
              _originalChannel: channel,
            });
          });
        } else {
          // 如果没有渠道，仍然显示路由信息
          const routeRule = this.formatRouteRule(route.matchRules);
          channelList.push({
            routeId: route.routeId,
            routeName: route.routeName,
            channelId: null,
            channelName: route.routeName || "-",
            channelUrl: "-",
            routeRule: routeRule,
            priority: 0,
            maxRetries: 0,
            retryInterval: 0,
            status: route.enabled ? "enabled" : "disabled",
            healthStatus: "unknown",
            createdAt: route.createdAt,
            _originalRoute: route,
            _originalChannel: null,
          });
        }
      });
      return channelList;
    },
    formatRouteRule(matchRules) {
      if (!matchRules) return "-";
      const parts = [];
      if (matchRules.path) {
        parts.push(`Path: ${matchRules.path}`);
      }
      if (matchRules.methods && matchRules.methods.length > 0) {
        parts.push(`Methods: ${matchRules.methods.join(", ")}`);
      }
      if (matchRules.params && Object.keys(matchRules.params).length > 0) {
        parts.push(`Params: ${JSON.stringify(matchRules.params)}`);
      }
      if (matchRules.headers && Object.keys(matchRules.headers).length > 0) {
        parts.push(`Headers: ${JSON.stringify(matchRules.headers)}`);
      }
      return parts.length > 0 ? parts.join(" | ") : "-";
    },
    handleAdd() {
      this.currentRecord = null;
      this.editForm = {
        channelName: "",
        routeRule: "",
        priority: 1,
        maxRetries: 3,
        retryInterval: 60,
        status: "enabled",
        description: "",
      };
      this.editVisible = true;
    },
    handleEdit(record) {
      this.currentRecord = record;
      // 使用原始数据或当前记录数据
      const originalChannel = record._originalChannel || record;
      this.editForm = {
        routeId: record.routeId,
        channelId: originalChannel.channelId,
        channelName: record.channelName,
        routeRule: record.routeRule,
        priority: record.priority,
        maxRetries: record.maxRetries,
        retryInterval: record.retryInterval,
        status: record.status,
        description: originalChannel.description || record.description || "",
      };
      this.editVisible = true;
    },
    handleCancel() {
      this.editVisible = false;
      this.currentRecord = null;
      this.$refs.editForm && this.$refs.editForm.resetFields();
    },
    async handleSave() {
      try {
        await this.$refs.editForm.validate();
        this.editLoading = true;
        const data = {
          ...this.editForm,
          tenantId: localStorage.getItem("tenantId"),
        };
        let res;
        if (this.currentRecord) {
          const result = await channelRouteService.updateChannelRoute(this, {
            data,
          });
          res = result.data;
        } else {
          const result = await channelRouteService.createChannelRoute(this, {
            data,
          });
          res = result.data;
        }
        if (res && (res.code === "200" || res.code === 200)) {
          message.success(
            this.currentRecord
              ? this.$t("message.commonUsage.updateSuccess")
              : this.$t("message.commonUsage.createSuccess")
          );
          this.editVisible = false;
          this.currentRecord = null;
          await this.getRouteList();
        } else {
          throw new Error(res.message || "操作失败");
        }
      } catch (error) {
        if (error.errorFields) {
          // 表单验证错误
          return;
        }
        console.error("保存失败", error);
        message.error(
          this.currentRecord
            ? this.$t("message.commonUsage.updateFailed")
            : this.$t("message.commonUsage.createFailed")
        );
      } finally {
        this.editLoading = false;
      }
    },
    handleDelete(record) {
      Modal.confirm({
        title: this.$t("message.commonUsage.confirm"),
        content: this.$t("message.channelRoute.deleteConfirm"),
        okText: this.$t("message.commonUsage.confirm"),
        cancelText: this.$t("message.commonUsage.cancel"),
        onOk: async () => {
          try {
            const { data: res } = await channelRouteService.deleteChannelRoute(
              this,
              {
                data: {
                  routeId: record.routeId,
                  tenantId: localStorage.getItem("tenantId"),
                },
              }
            );
            if (res && (res.code === "200" || res.code === 200)) {
              message.success(this.$t("message.commonUsage.deleteSuccess"));
              await this.getRouteList();
            } else {
              throw new Error(res.message || "删除失败");
            }
          } catch (error) {
            console.error("删除失败", error);
            message.error(this.$t("message.commonUsage.deleteFailed"));
          }
        },
      });
    },
    async handleTest(record) {
      try {
        const { data: res } = await channelRouteService.testChannelRoute(this, {
          data: {
            routeId: record.routeId,
            tenantId: localStorage.getItem("tenantId"),
          },
        });
        if (res && (res.code === "200" || res.code === 200)) {
          message.success(this.$t("message.channelRoute.testSuccess"));
          // 刷新列表以更新健康状态
          await this.getRouteList();
        } else {
          message.error(res.message || this.$t("message.channelRoute.testFailed"));
        }
      } catch (error) {
        console.error("测试失败", error);
        message.error(this.$t("message.channelRoute.testFailed"));
      }
    },
  },
};
</script>

<style scoped>
.content {
  padding: 16px;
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

