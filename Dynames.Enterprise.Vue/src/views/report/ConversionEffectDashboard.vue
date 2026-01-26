<template>
  <div>
    <a-page-header style="width: 105%; margin-left: -20px" title="">
      <template slot="tags">
        <a-breadcrumb>
          <a-breadcrumb-item href="">
            <a-icon type="key" />
            <span>{{ $t('message.conversionEffect.conversionDashboard') || '分析报告' }}</span>
          </a-breadcrumb-item>
        </a-breadcrumb>
      </template>
    </a-page-header>
    <div class="page-title">{{ $t('message.conversionEffect.conversionDashboard') || '分析报告' }}</div>

    <a-spin :spinning="spinning">
      <!-- 筛选区域 -->
      <a-card class="filter-card mb16">
        <a-form-model layout="inline" :model="filterForm">
          <a-form-model-item :label="$t('message.conversionEffect.timeRange')">
            <a-range-picker
              :size="$globalSize"
              v-model="filterForm.timeRange"
              format="YYYY-MM-DD"
              :placeholder="[$t('message.commonUsage.startTime'), $t('message.commonUsage.endTime')]"
            />
          </a-form-model-item>
          <a-form-model-item :label="$t('message.conversionEffect.channel')">
            <a-select
              :size="$globalSize"
              v-model="filterForm.channel"
              :placeholder="$t('message.conversionEffect.selectChannel')"
              style="width: 200px"
              allowClear
            >
              <a-select-option value="all">{{ $t('message.conversionEffect.all') }}</a-select-option>
              <a-select-option
                v-for="item in channelOptions"
                :key="item.value"
                :value="item.value"
              >
                {{ item.label }}
              </a-select-option>
            </a-select>
          </a-form-model-item>
          <a-form-model-item :label="$t('message.conversionEffect.search')">
            <a-input
              :size="$globalSize"
              v-model="filterForm.searchKeyword"
              :placeholder="$t('message.conversionEffect.searchPlaceholder')"
              style="width: 250px"
              allowClear
            >
              <a-icon slot="prefix" type="search" />
            </a-input>
          </a-form-model-item>
          <a-form-model-item>
            <a-button :size="$globalSize" type="primary" @click="handleSearch">
              {{ $t('message.commonUsage.search') }}
            </a-button>
            <a-button :size="$globalSize" style="margin-left: 8px" @click="handleReset">
              {{ $t('message.commonUsage.reset') }}
            </a-button>
          </a-form-model-item>
          <a-form-model-item>
            <a-switch 
              v-model="showControlGroup" 
              :checked-children="'显示控制组'"
              :un-checked-children="'隐藏控制组'"
              @change="handleControlGroupToggle"
            />
            <span style="margin-left: 8px; color: #666;">控制组对比（10%用户）</span>
          </a-form-model-item>
        </a-form-model>
      </a-card>

      <!-- KPI卡片区域 -->
      <a-row :gutter="16" class="mb16">
        <a-col :xs="24" :sm="12" :md="6" :lg="6" :xl="6">
          <a-card class="kpi-card">
            <a-statistic
              :title="$t('message.conversionEffect.sentUsers')"
              :value="kpiData.sentUsers"
              :value-style="{ color: '#1890ff' }"
            >
              <template slot="prefix">
                <a-icon type="user-add" style="color: #1890ff" />
              </template>
            </a-statistic>
            <div class="kpi-trend" v-if="kpiData.sentUsersChange">
              <span :class="kpiData.sentUsersChange > 0 ? 'trend-up' : 'trend-down'">
                {{ kpiData.sentUsersChange > 0 ? '↑' : '↓' }}
                {{ Math.abs(kpiData.sentUsersChange) }}%
              </span>
              <span class="trend-label">{{ $t('message.conversionEffect.mom') }}</span>
            </div>
            <div v-if="showControlGroup && kpiData.controlGroupUsers !== undefined && kpiData.controlGroupUsers !== null" class="control-group-info">
              <div class="control-group-label">控制组: {{ formatNumber(kpiData.controlGroupUsers) }}</div>
            </div>
          </a-card>
        </a-col>
        <a-col :xs="24" :sm="12" :md="6" :lg="6" :xl="6">
          <a-card class="kpi-card">
            <a-statistic
              :title="$t('message.conversionEffect.convertedUsers')"
              :value="kpiData.convertedUsers"
              :value-style="{ color: '#52c41a' }"
            >
              <template slot="prefix">
                <a-icon type="team" style="color: #52c41a" />
              </template>
            </a-statistic>
            <div class="kpi-trend" v-if="kpiData.convertedUsersChange">
              <span :class="kpiData.convertedUsersChange > 0 ? 'trend-up' : 'trend-down'">
                {{ kpiData.convertedUsersChange > 0 ? '↑' : '↓' }}
                {{ Math.abs(kpiData.convertedUsersChange) }}%
              </span>
              <span class="trend-label">{{ $t('message.conversionEffect.mom') }}</span>
            </div>
            <div v-if="showControlGroup && kpiData.controlGroupConvertedUsers !== undefined && kpiData.controlGroupConvertedUsers !== null" class="control-group-info">
              <div class="control-group-label">控制组: {{ formatNumber(kpiData.controlGroupConvertedUsers) }}</div>
            </div>
          </a-card>
        </a-col>
        <a-col :xs="24" :sm="12" :md="6" :lg="6" :xl="6">
          <a-card class="kpi-card">
            <a-statistic
              :title="$t('message.conversionEffect.userConversionRate')"
              :value="kpiData.userConversionRate"
              suffix="%"
              :value-style="{ color: '#faad14' }"
            >
              <template slot="prefix">
                <a-icon type="percentage" style="color: #faad14" />
              </template>
            </a-statistic>
            <div class="kpi-trend" v-if="kpiData.userConversionRateChange">
              <span :class="kpiData.userConversionRateChange > 0 ? 'trend-up' : 'trend-down'">
                {{ kpiData.userConversionRateChange > 0 ? '↑' : '↓' }}
                {{ Math.abs(kpiData.userConversionRateChange) }}%
              </span>
              <span class="trend-label">{{ $t('message.conversionEffect.mom') }}</span>
            </div>
            <div v-if="showControlGroup && kpiData.controlGroupUserConversionRate !== undefined && kpiData.controlGroupUserConversionRate !== null" class="control-group-info">
              <div class="control-group-label">控制组: {{ kpiData.controlGroupUserConversionRate }}%</div>
              <div v-if="kpiData.liftRate !== undefined && kpiData.liftRate !== null" class="lift-rate">
                提升率: <span :class="kpiData.liftRate > 0 ? 'lift-positive' : 'lift-negative'">{{ kpiData.liftRate > 0 ? '+' : '' }}{{ kpiData.liftRate }}%</span>
              </div>
            </div>
          </a-card>
        </a-col>
        <a-col :xs="24" :sm="12" :md="6" :lg="6" :xl="6">
          <a-card class="kpi-card">
            <a-statistic
              :title="$t('message.conversionEffect.orderConversionRate')"
              :value="kpiData.orderConversionRate"
              suffix="%"
              :value-style="{ color: '#722ed1' }"
            >
              <template slot="prefix">
                <a-icon type="shopping-cart" style="color: #722ed1" />
              </template>
            </a-statistic>
            <div class="kpi-trend" v-if="kpiData.orderConversionRateChange">
              <span :class="kpiData.orderConversionRateChange > 0 ? 'trend-up' : 'trend-down'">
                {{ kpiData.orderConversionRateChange > 0 ? '↑' : '↓' }}
                {{ Math.abs(kpiData.orderConversionRateChange) }}%
              </span>
              <span class="trend-label">{{ $t('message.conversionEffect.mom') }}</span>
            </div>
            <div v-if="showControlGroup && kpiData.controlGroupOrderConversionRate !== undefined && kpiData.controlGroupOrderConversionRate !== null" class="control-group-info">
              <div class="control-group-label">控制组: {{ kpiData.controlGroupOrderConversionRate }}%</div>
            </div>
          </a-card>
        </a-col>
      </a-row>

      <a-row :gutter="16" class="mb16">
        <a-col :xs="24" :sm="12" :md="12" :lg="12" :xl="12">
          <a-card class="kpi-card">
            <a-statistic
              :title="$t('message.conversionEffect.avgOrderValue')"
              :value="kpiData.avgOrderValue"
              :precision="2"
              :value-style="{ color: '#eb2f96' }"
            >
              <template slot="prefix">
                <a-icon type="dollar" style="color: #eb2f96" />
              </template>
            </a-statistic>
            <div class="kpi-trend" v-if="kpiData.avgOrderValueChange">
              <span :class="kpiData.avgOrderValueChange > 0 ? 'trend-up' : 'trend-down'">
                {{ kpiData.avgOrderValueChange > 0 ? '↑' : '↓' }}
                {{ Math.abs(kpiData.avgOrderValueChange) }}%
              </span>
              <span class="trend-label">{{ $t('message.conversionEffect.mom') }}</span>
            </div>
            <div v-if="showControlGroup && kpiData.controlGroupAvgOrderValue !== undefined && kpiData.controlGroupAvgOrderValue !== null" class="control-group-info">
              <div class="control-group-label">控制组: {{ formatCurrency(kpiData.controlGroupAvgOrderValue) }}</div>
            </div>
          </a-card>
        </a-col>
        <a-col :xs="24" :sm="12" :md="12" :lg="12" :xl="12">
          <a-card class="kpi-card">
            <a-statistic
              :title="$t('message.conversionEffect.roi')"
              :value="kpiData.roi"
              :precision="2"
              :value-style="{ color: '#13c2c2' }"
            >
              <template slot="prefix">
                <a-icon type="area-chart" style="color: #13c2c2" />
              </template>
            </a-statistic>
            <div class="kpi-trend" v-if="kpiData.roiChange">
              <span :class="kpiData.roiChange > 0 ? 'trend-up' : 'trend-down'">
                {{ kpiData.roiChange > 0 ? '↑' : '↓' }}
                {{ Math.abs(kpiData.roiChange) }}%
              </span>
              <span class="trend-label">{{ $t('message.conversionEffect.mom') }}</span>
            </div>
            <div v-if="showControlGroup && kpiData.controlGroupRoi !== undefined && kpiData.controlGroupRoi !== null" class="control-group-info">
              <div class="control-group-label">控制组: {{ kpiData.controlGroupRoi.toFixed(2) }}</div>
            </div>
          </a-card>
        </a-col>
      </a-row>

      <!-- 数据表格区域 -->
      <a-card>
        <div slot="title" class="table-header">
          <span>{{ $t('message.conversionEffect.strategyDetails') }}</span>
          <div class="table-header-actions">
            <a-radio-group
              :size="$globalSize"
              v-model="viewMode"
              @change="handleViewModeChange"
              style="margin-right: 16px"
            >
              <a-radio-button value="all">{{ $t('message.conversionEffect.allData') }}</a-radio-button>
              <a-radio-button value="7days">{{ $t('message.conversionEffect.last7Days') }}</a-radio-button>
              <a-radio-button value="range">{{ $t('message.conversionEffect.byRange') }}</a-radio-button>
            </a-radio-group>
            <a-input
              :size="$globalSize"
              v-model="tableSearchKeyword"
              :placeholder="$t('message.conversionEffect.searchStrategyName')"
              style="width: 250px"
              allowClear
              @pressEnter="handleTableSearch"
            >
              <a-icon slot="prefix" type="search" />
            </a-input>
          </div>
        </div>
        <a-table
          :columns="columns"
          :data-source="tableData"
          :pagination="pagination"
          :loading="tableLoading"
          :row-key="getRowKey"
          :scroll="{ x: 1500 }"
          @change="handleTableChange"
        >
          <template slot="sentUsers" slot-scope="text">
            <span>{{ formatNumber(text) }}</span>
          </template>
          <template slot="convertedUsers" slot-scope="text">
            <span>{{ formatNumber(text) }}</span>
          </template>
          <template slot="userConversionRate" slot-scope="text">
            <span>{{ text }}%</span>
          </template>
          <template slot="orderConversionRate" slot-scope="text">
            <span>{{ text }}%</span>
          </template>
          <template slot="avgOrderValue" slot-scope="text">
            <span>{{ formatCurrency(text) }}</span>
          </template>
          <template slot="roi" slot-scope="text">
            <span :class="text > 1 ? 'positive-value' : ''">{{ text }}</span>
          </template>
          <template slot="controlGroupUserConversionRate" slot-scope="text">
            <span>{{ text !== null && text !== undefined ? text + '%' : '-' }}</span>
          </template>
          <template slot="liftRate" slot-scope="text">
            <span :class="text > 0 ? 'lift-positive' : text < 0 ? 'lift-negative' : ''">
              {{ text !== null && text !== undefined ? (text > 0 ? '+' : '') + text + '%' : '-' }}
            </span>
          </template>
          <template slot="channel" slot-scope="text">
            <a-tag :color="getChannelColor(text)">{{ text }}</a-tag>
          </template>
        </a-table>
      </a-card>
    </a-spin>
  </div>
</template>

<script>
import moment from "moment";
import conversionEffectService from "@/interface/pages/ConversionEffect/conversionEffect";
import utils from "@/utils";

export default {
  name: "ConversionEffectDashboard",
  data() {
    return {
      spinning: false,
      tableLoading: false,
      filterForm: {
        timeRange: [moment().subtract(7, 'days'), moment()],
        channel: undefined,
        searchKeyword: ''
      },
      channelOptions: [
        { label: '短信', value: 'sms' },
        { label: 'APP推送', value: 'app_push' },
        { label: '微信', value: 'wechat' },
        { label: '企微', value: 'wecom' },
        { label: '邮件', value: 'email' }
      ],
      kpiData: {
        sentUsers: 0,
        sentUsersChange: 0,
        convertedUsers: 0,
        convertedUsersChange: 0,
        userConversionRate: 0,
        userConversionRateChange: 0,
        orderConversionRate: 0,
        orderConversionRateChange: 0,
        avgOrderValue: 0,
        avgOrderValueChange: 0,
        roi: 0,
        roiChange: 0,
        // 控制组数据
        controlGroupUsers: 0,
        controlGroupConvertedUsers: 0,
        controlGroupUserConversionRate: 0,
        controlGroupOrderConversionRate: 0,
        controlGroupAvgOrderValue: 0,
        controlGroupRoi: 0,
        liftRate: 0  // 提升率
      },
      viewMode: 'all',
      tableSearchKeyword: '',
      tableData: [],
      showControlGroup: false,  // 是否显示控制组对比
      pagination: {
        current: 1,
        pageSize: 10,
        total: 0,
        showTotal: (total) => `${this.$t('message.commonUsage.total')} ${total} ${this.$t('message.commonUsage.records')}`,
        showSizeChanger: true,
        pageSizeOptions: ['10', '20', '50', '100'],
        showQuickJumper: true
      },
      columns: []
    };
  },
  mounted() {
    this.initColumns();
    this.loadData();
  },
  methods: {
    initColumns() {
      const baseColumns = [
        {
          title: this.$t('message.conversionEffect.strategyName'),
          dataIndex: 'strategyName',
          key: 'strategyName',
          fixed: 'left',
          width: 200,
          sorter: true
        },
        {
          title: this.$t('message.conversionEffect.channel'),
          dataIndex: 'channel',
          key: 'channel',
          width: 120,
          scopedSlots: { customRender: 'channel' },
          filters: [
            { text: '短信', value: 'sms' },
            { text: 'APP推送', value: 'app_push' },
            { text: '微信', value: 'wechat' },
            { text: '企微', value: 'wecom' },
            { text: '邮件', value: 'email' }
          ]
        },
        {
          title: this.$t('message.conversionEffect.sentUsers'),
          dataIndex: 'sentUsers',
          key: 'sentUsers',
          width: 120,
          sorter: true,
          scopedSlots: { customRender: 'sentUsers' }
        },
        {
          title: this.$t('message.conversionEffect.convertedUsers'),
          dataIndex: 'convertedUsers',
          key: 'convertedUsers',
          width: 120,
          sorter: true,
          scopedSlots: { customRender: 'convertedUsers' }
        },
        {
          title: this.$t('message.conversionEffect.userConversionRate'),
          dataIndex: 'userConversionRate',
          key: 'userConversionRate',
          width: 150,
          sorter: true,
          scopedSlots: { customRender: 'userConversionRate' }
        },
        {
          title: this.$t('message.conversionEffect.orderConversionRate'),
          dataIndex: 'orderConversionRate',
          key: 'orderConversionRate',
          width: 150,
          sorter: true,
          scopedSlots: { customRender: 'orderConversionRate' }
        },
        {
          title: this.$t('message.conversionEffect.avgOrderValue'),
          dataIndex: 'avgOrderValue',
          key: 'avgOrderValue',
          width: 120,
          sorter: true,
          scopedSlots: { customRender: 'avgOrderValue' }
        },
        {
          title: this.$t('message.conversionEffect.roi'),
          dataIndex: 'roi',
          key: 'roi',
          width: 100,
          sorter: true,
          scopedSlots: { customRender: 'roi' }
        }
      ];

      // 如果显示控制组，添加控制组相关列
      if (this.showControlGroup) {
        baseColumns.push(
          {
            title: '控制组转化率',
            dataIndex: 'controlGroupUserConversionRate',
            key: 'controlGroupUserConversionRate',
            width: 130,
            sorter: true,
            scopedSlots: { customRender: 'controlGroupUserConversionRate' }
          },
          {
            title: '提升率',
            dataIndex: 'liftRate',
            key: 'liftRate',
            width: 100,
            sorter: true,
            scopedSlots: { customRender: 'liftRate' }
          }
        );
      }

      baseColumns.push({
        title: this.$t('message.conversionEffect.last7DaysConversionRate'),
        dataIndex: 'last7DaysConversionRate',
        key: 'last7DaysConversionRate',
        width: 180,
        sorter: true,
        scopedSlots: { customRender: 'userConversionRate' }
      });

      this.columns = baseColumns;
    },
    loadData() {
      this.loadKpiData();
      this.loadTableData();
    },
    loadKpiData() {
      this.spinning = true;
      const params = {
        startDate: this.filterForm.timeRange ? this.filterForm.timeRange[0].format('YYYY-MM-DD') : '',
        endDate: this.filterForm.timeRange ? this.filterForm.timeRange[1].format('YYYY-MM-DD') : '',
        channel: this.filterForm.channel,
        includeControlGroup: this.showControlGroup  // 是否包含控制组数据
      };
      conversionEffectService.getKpiData(this, { params })
        .then((response) => {
          const res = response.data;
          if (res.code === '200' || res.code === 200) {
            this.kpiData = res.data || this.kpiData;
          } else {
            this.$message.error(res.message || '获取数据失败');
          }
        })
        .catch((error) => {
          console.error('获取KPI数据失败:', error);
          this.$message.error('获取数据失败');
        })
        .finally(() => {
          this.spinning = false;
        });
    },
    loadTableData() {
      this.tableLoading = true;
      const params = {
        current: this.pagination.current,
        pageSize: this.pagination.pageSize,
        startDate: this.filterForm.timeRange ? this.filterForm.timeRange[0].format('YYYY-MM-DD') : '',
        endDate: this.filterForm.timeRange ? this.filterForm.timeRange[1].format('YYYY-MM-DD') : '',
        channel: this.filterForm.channel,
        searchKeyword: this.tableSearchKeyword || this.filterForm.searchKeyword,
        viewMode: this.viewMode,
        includeControlGroup: this.showControlGroup  // 是否包含控制组数据
      };
      conversionEffectService.getTableData(this, { params })
        .then((response) => {
          const res = response.data;
          if (res.code === '200' || res.code === 200) {
            this.tableData = res.data && res.data.list ? res.data.list : [];
            this.pagination.total = res.data && res.data.total ? res.data.total : 0;
          } else {
            this.$message.error(res.message || '获取数据失败');
          }
        })
        .catch((error) => {
          console.error('获取表格数据失败:', error);
          this.$message.error('获取数据失败');
        })
        .finally(() => {
          this.tableLoading = false;
        });
    },
    handleSearch() {
      this.pagination.current = 1;
      this.loadData();
    },
    handleReset() {
      this.filterForm = {
        timeRange: [moment().subtract(7, 'days'), moment()],
        channel: undefined,
        searchKeyword: ''
      };
      this.tableSearchKeyword = '';
      this.viewMode = 'all';
      this.pagination.current = 1;
      this.loadData();
    },
    handleTableSearch() {
      this.pagination.current = 1;
      this.loadTableData();
    },
    handleViewModeChange() {
      this.pagination.current = 1;
      this.loadTableData();
    },
    handleTableChange(pagination, filters, sorter) {
      this.pagination.current = pagination.current;
      this.pagination.pageSize = pagination.pageSize;
      // 处理排序和筛选
      this.loadTableData();
    },
    formatNumber(num) {
      return utils.showThousandNumber(num);
    },
    formatCurrency(num) {
      return `¥${this.formatNumber(num)}`;
    },
    getChannelColor(channel) {
      const colorMap = {
        'sms': 'red',
        'app_push': 'blue',
        'wechat': 'green',
        'wecom': 'orange',
        'email': 'purple'
      };
      return colorMap[channel] || 'default';
    },
    getRowKey(record, index) {
      // 如果记录有 id 且不为 null，使用 id；否则使用索引
      return record && (record.id !== null && record.id !== undefined) ? record.id : index;
    },
    handleControlGroupToggle(checked) {
      this.showControlGroup = checked;
      this.initColumns();  // 重新初始化列，添加或移除控制组列
      this.loadData();  // 重新加载数据
    }
  }
};
</script>

<style scoped>
.filter-card {
  margin-bottom: 16px;
}

.kpi-card {
  text-align: center;
  height: 100%;
}

.kpi-card .ant-statistic-title {
  font-size: 14px;
  color: #666;
  margin-bottom: 8px;
}

.kpi-card .ant-statistic-content {
  font-size: 24px;
  font-weight: 600;
}

.kpi-trend {
  margin-top: 8px;
  font-size: 12px;
}

.trend-up {
  color: #52c41a;
  margin-right: 4px;
}

.trend-down {
  color: #f5222d;
  margin-right: 4px;
}

.trend-label {
  color: #999;
}

.table-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.table-header-actions {
  display: flex;
  align-items: center;
}

.positive-value {
  color: #52c41a;
  font-weight: 500;
}

.mb16 {
  margin-bottom: 16px;
}

.page-title {
  font-size: 20px;
  font-weight: 600;
  margin: 16px 0;
  padding-left: 8px;
}

.control-group-info {
  margin-top: 8px;
  padding-top: 8px;
  border-top: 1px dashed #e8e8e8;
  font-size: 12px;
}

.control-group-label {
  color: #999;
  margin-bottom: 4px;
}

.lift-rate {
  margin-top: 4px;
  font-size: 12px;
  font-weight: 500;
}

.lift-positive {
  color: #52c41a;
}

.lift-negative {
  color: #f5222d;
}
</style>

