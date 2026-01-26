<template>
  <div>
    <a-page-header style="width: 105%; margin-left: -20px" title="">
      <template slot="tags">
        <a-breadcrumb>
          <a-breadcrumb-item href="">
            <a-icon type="setting" />
            <span>{{ $t('message.txtManagement.title1') }}</span>
          </a-breadcrumb-item>
          <a-breadcrumb-item href="">
            <a-icon type="deployment-unit" />
            <span>{{ $t('message.workflowManagement.title') }}</span>
          </a-breadcrumb-item>
        </a-breadcrumb>
      </template>
    </a-page-header>

    <!-- 搜索区域 -->
    <a-card class="search">
      <a-row :gutter="16">
        <a-col :md="{ span: 8 }" :xxl="{ span: 8 }">
            <a-input
            :size="$globalSize"
            :placeholder="$t('message.uploadGroup.title10')"
            v-model="searchForm.strategyName"
            allowClear
            >
            <div slot="addonBefore">
              {{ $t("message.workflowManagement.strategyName") }}：
            </div>
            </a-input>
        </a-col>
        <a-col :md="{ span: 13 }" :xxl="{ span: 14 }"></a-col>
        <a-col :md="{ span: 3 }" :xxl="{ span: 2 }">
            <a-button
              style="float: right; width: 80px"
              :size="$globalSize"
              type="primary"
              @click="handleSearch"
              :loading="tableLoading"
            >
              {{ $t('message.commonUsage.search') }}
            </a-button>
        </a-col>
      </a-row>
    </a-card>

    <!-- 表格区域 -->
    <a-card class="content">
      <a-layout>
        <a-layout-header>
          <a-row class="table-header-row"
          >
            <a-col :span="12">
              <div class="table-title" >
                {{ $t('message.workflowManagement.title') }}
              </div>
            </a-col>
            <a-col :span="12">
              <a-button
                style="float: right;"
                :size="$globalSize"
                type="primary"
                icon="plus-circle"
                @click="createFlow"
              >
                {{ $t('message.workflowManagement.createFlow') }}
              </a-button>
            </a-col>
          </a-row>
        </a-layout-header>
        <a-layout-content style="background-color: white; padding-top: 16px;">
          <a-spin :spinning="tableLoading">
            <a-table
              :columns="columns"
              :data-source="tableData"
              row-key="id"
              :pagination="false"
              :scroll="{ x: 1500 }"
            >
              <template slot="startEndDate" slot-scope="text, record">
                {{ formatDateRange(record.startDate, record.endDate) }}
              </template>

              <template slot="status" slot-scope="text, record">
                <a-tag :color="record.status === 1 ? 'green' : 'red'">
                  {{ record.status === 1 ? $t('message.workflowManagement.enabled') : $t('message.workflowManagement.disabled') }}
                </a-tag>
              </template>

              <template slot="createTime" slot-scope="text">
                {{ formatDateTime(text) }}
              </template>

              <template slot="operation" slot-scope="text, record">
                <a-tooltip placement="top">
                  <template slot="title">
                    <span>{{ record.status === 1 ? $t('message.workflowManagement.disable') : $t('message.workflowManagement.enable') }}</span>
                  </template>
                  <a-switch
                    checked-children=""
                    un-checked-children=""
                    :checked="record.status === 1"
                    @change="handleStatusChange(record)"
                  />
                </a-tooltip>
              </template>
            </a-table>
            <div style="padding: 20px 0">
              <my-pagination
                ref="myPaginationRef"
                :total="totalCount"
                @change="getStrategyList"
                :immediately="false"
              />
            </div>
          </a-spin>
        </a-layout-content>
      </a-layout>
    </a-card>
  </div>
</template>

<script>
import MyPagination from "@/components/MyPagination";
import workflowService from "@/interface/pages/System/workflowService";
import moment from "moment";
import { showTime } from "@/utils/common";

export default {
  name: "WorkflowRoute",
  components: {
    MyPagination
  },
  data() {
    return {
      tableLoading: false,
      searchForm: {
        strategyName: undefined
      },
      tableData: [],
      totalCount: 0,
      columns: [
        {
          title: () => this.$t('message.workflowManagement.strategyName'),
          dataIndex: 'strategyName',
          key: 'strategyName',
          width: 200,
          ellipsis: true
        },
        {
          title: () => this.$t('message.workflowManagement.timezone'),
          dataIndex: 'timezone',
          key: 'timezone',
          width: 120,
          ellipsis: true
        },
        {
          title: () => this.$t('message.workflowManagement.startEndDate'),
          key: 'startEndDate',
          width: 200,
          ellipsis: true,
          scopedSlots: { customRender: 'startEndDate' }
        },
        {
          title: () => this.$t('message.workflowManagement.status'),
          dataIndex: 'status',
          key: 'status',
          width: 100,
          align: 'center',
          scopedSlots: { customRender: 'status' }
        },
        {
          title: () => this.$t('message.workflowManagement.inProgressCount'),
          dataIndex: 'inProgressCount',
          key: 'inProgressCount',
          width: 120,
          align: 'center'
        },
        {
          title: () => this.$t('message.workflowManagement.creator'),
          dataIndex: 'creator',
          key: 'creator',
          width: 120,
          ellipsis: true
        },
        {
          title: () => this.$t('message.workflowManagement.createTime'),
          dataIndex: 'createTime',
          key: 'createTime',
          width: 180,
          ellipsis: true,
          scopedSlots: { customRender: 'createTime' }
        },
        {
          title: () => this.$t('message.workflowManagement.operation'),
          key: 'operation',
          width: 100,
          align: 'center',
          fixed: 'right',
          scopedSlots: { customRender: 'operation' }
        }
      ]
    };
  },
  mounted() {
    //this.getStrategyList();
  },
  methods: {
    showTime,
    // 搜索
    handleSearch() {
      this.$refs.myPaginationRef.initCurrent();
      this.getStrategyList();
    },
    // 创建流程
    createFlow() {
      this.$router.push('/system/workflow/addWorkflow');
    },
    // 获取策略列表
    async getStrategyList() {
      this.tableLoading = true;
      try {
        const params = {
          ...this.searchForm,
          ...this.$refs.myPaginationRef.pagination
        };
        const { data: res } = await workflowService.getStrategyList(this, { params });
        if (res.code == 200) {
          this.tableData = res.data || [];
          this.totalCount = res.totalCount || 0;
        } else {
          if (res.code !== '400') {
            this.$message.error(res.msg || res.message);
          }
        }
      } catch (error) {
        console.error('获取策略列表失败:', error);
        this.$message.error('获取策略列表失败');
      } finally {
        this.tableLoading = false;
      }
    },
    // 状态切换
    async handleStatusChange(record) {
      const newStatus = record.status === 1 ? 0 : 1;
      const action = newStatus === 1 ? 'enableStrategy' : 'disableStrategy';
      const actionText = newStatus === 1 ? '启用' : '禁用';

      try {
        const { data: res } = await workflowService[action](this, {
          data: {
            id: record.id || record.strategyId
          }
        });

        if (res.code == 200) {
          this.$message.success(`${actionText}成功`);
          this.getStrategyList();
        } else {
          this.$message.error(res.msg || res.message || `${actionText}失败`);
        }
      } catch (error) {
        console.error(`${actionText}失败:`, error);
        this.$message.error(`${actionText}失败`);
      }
    },
    // 格式化日期范围
    formatDateRange(startDate, endDate) {
      if (!startDate && !endDate) {
        return '-';
      }
      const start = startDate ? moment(startDate).format('YYYY-MM-DD') : '-';
      const end = endDate ? moment(endDate).format('YYYY-MM-DD') : '-';
      return `${start} ~ ${end}`;
    },
    // 格式化日期时间
    formatDateTime(dateTime) {
      if (!dateTime) {
        return '-';
      }
      return moment(dateTime).format('YYYY-MM-DD HH:mm:ss');
    }
  }
};
</script>

<style lang="less" scoped>
.mb16 {
  margin-bottom: 16px;
}

.mb20 {
  margin-bottom: 20px;
}

.pr24 {
  padding-right: 24px;
}

.page-title {
  font-family: PingFang SC;
  font-size: 18px;
  font-weight: 500;
  line-height: 26px;
  letter-spacing: 0em;
  color: rgba(0, 0, 0, 0.9);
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

