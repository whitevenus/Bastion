<!-- 过滤管理 -->
<template>
  <a-modal
      :visible="visibleFilterMgt"
      :title="$t('message.strategyManagement.filterTitle')"
      :width="1200"
      :footer="null"
      :maskClosable="false"
      @cancel="onCloseFilterMgt">
    <div style="min-height: 500px">
      <a-row type="flex" justify="end">
        <a-col :span="2">
          <a-button  :size="$globalSize"  type="primary" @click="onOpenFilterRule">{{ $t('message.strategyManagement.filterBtn1') }}</a-button>
        </a-col>
        <a-col :span="2">
          <a-button  :size="$globalSize"  type="primary" @click="onOpenGroupEdit('add')">{{ $t('message.strategyManagement.filterBtn3') }}</a-button>
        </a-col>
      </a-row>

      <a-table
          :columns="filterRuleGroupColumns"
          :data-source="filterRuleGroups"
          rowKey="id"
          :pagination="filterRuleGroupPagination">
        <template slot="filterRuleGroupContent" slot-scope="text">
          <div :data-var="value = getRuleNames(text)">
            <a-popover trigger="hover">
              <template slot="content">
                <p>{{ value }}</p>
              </template>
              <div v-if="value.length > 6">{{ value.substr(0, 5) }} ...</div>
              <div v-else>{{ value }}</div>
            </a-popover>
          </div>
        </template>
        <template slot="groupOperation" slot-scope="text, record">
          <a-button  :size="$globalSize"  type="primary"  @click="onOpenGroupEdit('upd',record)" style="margin-right: 6px">
            {{ $t('message.strategyManagement.BWMEditText1') }}
          </a-button>
          <a-popconfirm
              @confirm="delFilterRuleGroupById(record.id)"
              :title="$t('message.strategyManagement.BWMEditText3')" 
              :ok-text="$t('message.strategyManagement.BWMEditText4')" 
              :cancel-text="$t('message.strategyManagement.globalText3')"
          >
            <a-button  :size="$globalSize"  type="primary" >{{ $t('message.strategyManagement.BWMEditText2') }}</a-button>
          </a-popconfirm>
        </template>
      </a-table>
    </div>
    <!-- 创建/修改分组 -->
    <div>
      <a-modal
          :visible="visibleFilterRuleGroupEdit"
          :title="filterRuleGroupEditTitle"
          :width="600"
          :maskClosable="false"
          @cancel="onCloseGroupEdit"
          @ok="onSubmitGroupEdit">
        <a-form-model
            ref="groupEditFormRef"
            :model="groupEditForm"
            :rules="groupEditFormRules"
            :label-col="{ span: 5 }" :wrapper-col="{ span: 15 }">
          <a-form-model-item prop="groupName" :label="$t('message.strategyManagement.BWMAddGroup1')">
            <a-input :size="$globalSize" v-model="groupEditForm.groupName"/>
          </a-form-model-item>
          <a-form-model-item prop="groupRules" :label="$t('message.strategyManagement.filterAddText1')">
            <a-select :size="$globalSize"
                v-model="groupEditForm.groupRules"
                mode="multiple"
            >
              <a-select-option v-for="item in filterRules" :key="item.id"
                               :value="item.id">
                {{ item.filter_rule_name }}
              </a-select-option>
            </a-select>
          </a-form-model-item>
          <a-form-model-item prop="groupRemark" :label="$t('message.strategyManagement.filterCol3')">
            <a-textarea :size="$globalSize"
                v-model="groupEditForm.groupRemark"
                :auto-size="{ minRows: 2, maxRows: 5 }"
            />
          </a-form-model-item>
        </a-form-model>
      </a-modal>
    </div>
    <!-- 规则库 -->
    <div>
      <a-modal
          :visible="visibleFilterRule"
          :title="$t('message.strategyManagement.filterBtn1')"
          :width="800"
          :footer="null"
          :maskClosable="false"
          @cancel="onCloseFilterRule"
      >
        <div style="min-height: 500px">
          <a-row type="flex" justify="end">
            <a-col :span="4">
              <a-button  :size="$globalSize"  type="primary" @click="onOpenRuleEdit('add')">{{ $t('message.strategyManagement.filterBtn2') }}</a-button>
            </a-col>
          </a-row>
          <a-table
              :columns="filterRuleColumns"
              :data-source="filterRules"
              rowKey="id"
              :pagination="filterRulePagination">
            <template slot="ruleName" slot-scope="text">

              <a-popover trigger="hover">
                <template slot="content">
                  <p>{{ text }}</p>
                </template>
                <div v-if="text.length > 6">{{ text.substr(0, 5) }} ...</div>
                <div v-else>{{ text }}</div>
              </a-popover>
            </template>
            <template slot="isSysDefault" slot-scope="text">
              {{ text === 1 ? "系统" : "自建" }}
            </template>
            <template slot="ruleOperation" slot-scope="text, record">
              <a-button  :size="$globalSize"  type="primary"  @click="onOpenRuleEdit('upd',record)"
                        :disabled="notModifiableList.includes(record.filter_rule_value_id)" style="margin-right: 6px">
                        {{ $t('message.strategyManagement.BWMEditText1') }}
              </a-button>
              <a-popconfirm
                  :disabled="record.sys_default===1"
                  :title="$t('message.strategyManagement.deletePop')"
                  @confirm="delFilterRule(record.id)"
                  :ok-text="$t('message.strategyManagement.BWMEditText4')" 
                  :cancel-text="$t('message.strategyManagement.globalText3')"
              >
                <a-button  :size="$globalSize"  type="primary"  :disabled="record.sys_default===1">{{ $t('message.strategyManagement.BWMEditText2') }}</a-button>
              </a-popconfirm>
            </template>
          </a-table>
        </div>
      </a-modal>
      <!-- 创建/修改规则-->
      <a-modal
          :visible="visibleFilterRuleEdit"
          :title="filterRuleEditTitle"
          :width="800"
          :maskClosable="false"
          @cancel="onCloseRuleEdit"
          @ok="onSubmitRuleEdit"
          destroyOnClose
      >
        <a-form-model
            ref="ruleEditFormRef"
            :model="ruleEditForm"
            :rules="ruleEditFormRules"
            :label-col="{ span: 5 }"
            :wrapper-col="{ span: 15 }"
        >
          <a-form-model-item :label="$t('message.strategyManagement.filterCol1')" prop="filter_rule_name">
            <a-input :size="$globalSize" v-model="ruleEditForm.filter_rule_name" :disabled="ruleEditForm.sys_default===1"/>
          </a-form-model-item>
          <!--          <a-form-model-item label="规则key">-->
          <!--            <a-input :size="$globalSize" v-model="ruleEditForm.filter_rule_value_id" disabled/>-->
          <!--          </a-form-model-item>-->
          <a-form-model-item :label="$t('message.strategyManagement.filterCol3')" prop="remark">
            <a-textarea :size="$globalSize" v-model="ruleEditForm.remark" :auto-size="{ minRows: 2, maxRows: 5 }"/>
          </a-form-model-item>
          <a-form-model-item :label="$t('message.strategyManagement.filterRuleCol1')" prop="filter_rule_value" v-if="ruleEditForm.sys_default===1">
            <a-input-number :size="$globalSize" v-model="ruleEditForm.filter_rule_value"/>
          </a-form-model-item>
          <a-form-model-item :label="$t('message.strategyManagement.filterRuleCol2')" :prop="ruleEditForm.sys_default!==1?'filter_rule_type':''" v-else>
            <a-radio-group :size="$globalSize" :options="selectSourceList" v-model="ruleEditForm.filter_rule_type"/>
          </a-form-model-item>
          <a-form-model-item
              :prop="ruleEditForm.sys_default!==1 && ruleEditForm.filter_rule_type!==3?'controlScope':''"
              v-if="ruleEditForm.sys_default!==1 && ruleEditForm.filter_rule_type && ruleEditForm.filter_rule_type!==3"
              :label="$t('message.strategyManagement.filterRuleCol3')">
            <a-input-number :size="$globalSize" v-model="ruleEditForm.controlScope"/>
            {{ $t('message.strategyManagement.filterRuleText2') }}
          </a-form-model-item>
          <a-form-model-item
              :prop="ruleEditForm.sys_default!==1 && ruleEditForm.filter_rule_type===3?'filter_rule_value_id':''"
              v-if="ruleEditForm.sys_default!==1 && ruleEditForm.filter_rule_type && ruleEditForm.filter_rule_type===3"
              :label="$t('message.strategyManagement.filterRuleCol4')">
            <a-spin :spinning="ruleEditForm.spinning">
              <a-select :size="$globalSize"
                  v-model="ruleEditForm.filter_rule_value_id"
                  show-search
                  placeholder="请选择人群"
                  option-filter-prop="children">
                <a-select-option v-for="(item) in peoplesList" :key="item.value" :value="item.value"
                                 :title="item.value">
                  {{ item.label }}
                </a-select-option>
              </a-select>
            </a-spin>
          </a-form-model-item>
        </a-form-model>
      </a-modal>
    </div>
  </a-modal>

</template>
<script>
import Rule from "@/interface/pages/Rule/ruleService"
import userGroupListService from "@/interface/pages/UserGroup/userList";

export default {
  props: {
    visibleFilterMgt: {
      type: Boolean,
      default: false
    },
  },
  name: "FilterMgt",
  data() {
    return {
      // 规则组 列表
      filterRuleGroups: [],
      filterRuleGroupColumns: [
        {
          title: this.$t('message.strategyManagement.BWMTableCol1'),
          dataIndex: 'id',
          key: 'id',
          width: '10%',
          align: 'center',
        },
        {
          title: this.$t('message.strategyManagement.filterCol1'),
          dataIndex: 'filter_rule_group_name',
          key: 'filter_rule_group_name',
          width: '10%',
          align: 'center',
        },
        {
          title: this.$t('message.strategyManagement.filterCol2'),
          dataIndex: 'filter_rule_id_list',
          key: 'filter_rule_id_list',
          align: 'center',
          width: '20%',
          scopedSlots: {customRender: "filterRuleGroupContent"}
        },
        {
          title: this.$t('message.strategyManagement.filterCol3'),
          dataIndex: 'remark',
          key: 'remark',
          width: '10%',
          align: 'center'
        },
        {
          title: this.$t('message.strategyManagement.filterCol4'),
          dataIndex: 'create_time',
          key: 'create_time',
          width: '20%',
          align: 'center',
        },
        {
          title: this.$t('message.strategyManagement.filterCol5'),
          dataIndex: 'operator',
          key: 'operator',
          width: '10%',
          align: 'center',
        },
        {
          title: this.$t('message.strategyManagement.strategyTableTitle10'),
          align: 'center',
          width: '20%',
          scopedSlots: {customRender: 'groupOperation'}
        }
      ],
      filterRuleGroupPagination: {
        defaultPageSize: 5,
        showTotal: (total) => `${this.$t('message.commonUsage.total')} ${this.filterRuleGroups.length} ${this.$t('message.commonUsage.records')}`, //数据总量
        showSizeChanger: true, //显示当前页数据量改变
        pageSizeOptions: ["5", "10", "20", "30", "50"], //页容量显示
        onShowSizeChange: (current, pageSize) => (this.pageSize = pageSize),
        // onChange: (page, pageSize) => {
        //   this.currentPage = page , this.strategyPageSize = pageSize
        // },
        showQuickJumper: true //显示跳
      },
      // 规则组 编辑
      visibleFilterRuleGroupEdit: false,
      groupEditType: 'add',
      filterRuleGroupEditTitle: '',
      groupEditForm: {
        groupId: null,
        groupName: '',
        groupRules: [],
        groupRemark: '',
      },
      groupEditFormRules: {
        groupName: [
          {required: true, message: this.$t('message.strategyManagement.filterAddRules1'), trigger: 'blur'},
        ],
        groupRules: [
          {required: true, message: this.$t('message.strategyManagement.filterAddRules2'), trigger: 'blur'},
        ],
        groupRemark: [
          {required: true, message: this.$t('message.strategyManagement.filterAddRules3'), trigger: 'blur'},
        ]
      },
      // 规则库 列表
      filterRules: [],
      visibleFilterRule: false,
      filterRuleColumns: [
        {
          title: this.$t('message.strategyManagement.BWMTableCol1'),
          key: 'id',
          dataIndex: 'id',
          align: 'center',
          width: '15%',
        },
        {
          title:  this.$t('message.strategyManagement.filterRule8'),
          key: 'filter_rule_name',
          dataIndex: 'filter_rule_name',
          align: 'center',
          width: '20%',
          scopedSlots: {customRender: 'ruleName'}
        },
        {
          title: this.$t('message.strategyManagement.BWMAddText'),
          key: 'sys_default',
          dataIndex: 'sys_default',
          align: 'center',
          width: '15%',
          scopedSlots: {customRender: 'isSysDefault'}
        },
        {
          title: this.$t('message.strategyManagement.filterRule6'),
          key: 'remark',
          dataIndex: 'remark',
          align: 'center',
          width: '25%',
        },
        {
          title: this.$t('message.strategyManagement.strategyTableTitle10'),
          align: 'center',
          width: '25%',
          scopedSlots: {customRender: 'ruleOperation'}
        }
      ],
      filterRulePagination: {
        defaultPageSize: 5,
        showTotal: (total) => `${this.$t('message.commonUsage.total')} ${this.filterRuleGroups.length} ${this.$t('message.commonUsage.records')}`, //数据总量
        showSizeChanger: true, //显示当前页数据量改变
        pageSizeOptions: ["5", "10", "20", "30", "50"], //页容量显示
        onShowSizeChange: (current, pageSize) => (this.pageSize = pageSize),
        // onChange: (page, pageSize) => {
        //   this.currentPage = page , this.strategyPageSize = pageSize
        // },
        showQuickJumper: true //显示跳
      },
      // 规则库 编辑
      notModifiableList: ['dup_filter', 'epidemic_filter', 'single_contrl_filter', 'single_black_list', 'prechurn_R7', 'prechurn_control_R7'],
      visibleFilterRuleEdit: false,
      filterRuleEditTitle: '',
      ruleEditType: 'add',
      selectSourceList: [
        {
          label: this.$t('message.strategyManagement.filterResource1'),
          value: 1
        },
        {
          label: this.$t('message.strategyManagement.filterResource2'),
          value: 2
        },
        {
          label: this.$t('message.strategyManagement.filterResource3'),
          value: 3
        },
      ],
      ruleEditForm: {
        id: null,
        filter_rule_name: '',// 过滤规则 中文名称
        filter_rule_value_id: '',
        filter_rule_value: '',// 过滤规则值
        filter_rule_type: null,
        remark: '',
        sys_default: 0,
        controlScope: 5,
        spinning: true,
      },
      ruleEditFormRules: {
        filter_rule_name: [
          {required: true, message: this.$t('message.strategyManagement.filterRule1'), trigger: 'blur'},
        ],
        // filter_rule_value_id: [
        //   {required: true, message: '请输入规则 key!', trigger: 'blur'},
        // ],
        filter_rule_value: [
          {required: true, message: this.$t('message.strategyManagement.filterRule2'), trigger: 'blur'},
        ],
        filter_rule_type: [
          {required: true, message: this.$t('message.strategyManagement.filterRule3'), trigger: ['blur', 'change']},
        ],
        controlScope: [
          {required: true, message: this.$t('message.strategyManagement.filterRule4'), trigger: 'blur'},
        ],
        filter_rule_value_id: [
          {required: true, message: this.$t('message.strategyManagement.filterRule5'), trigger: ['blur', 'change']},
        ]
      },
      peoplesList: []

    }
  },
  mounted() {
    // this.getFilterRuleGroupList()
    // this.getFilterRuleList()
    this.getPeoplesList()
  },
  methods: {
    onCloseFilterMgt() {
      this.$emit('closeFilterMgt')
    },
    getRuleNames(str) {
      let ids = str.split(',').map(Number)
      let resultNames = ''
      this.filterRules.forEach(item => {
        if (ids.includes(item.id)) {
          resultNames += item.filter_rule_name + ","
        }
      })
      return resultNames
    },
    onOpenGroupEdit(type, record) {
      this.visibleFilterRuleGroupEdit = true
      if (type === 'add') {
        this.groupEditType = 'add'
        this.filterRuleGroupEditTitle = this.$t('message.strategyManagement.filterAddTitle1')
      } else {
        this.groupEditType = 'upd'
        this.filterRuleGroupEditTitle = this.$t('message.strategyManagement.filterAddTitle2')
        this.$nextTick(() => {
          this.groupEditForm.groupId = record.id
          this.groupEditForm.groupName = record.filter_rule_group_name
          this.groupEditForm.groupRules = record.filter_rule_id_list.split(',').map(Number)
          this.groupEditForm.groupRemark = record.remark
        })
      }
    },
    onCloseGroupEdit() {
      this.$refs.groupEditFormRef.resetFields()
      this.visibleFilterRuleGroupEdit = false
    },
    onSubmitGroupEdit() {
      this.$refs.groupEditFormRef.validate(valid => {
        if (valid) {
          let param = {
            data: {
              id: this.groupEditForm.groupId,
              filter_rule_group_name: this.groupEditForm.groupName,
              filter_rule_id_list: this.groupEditForm.groupRules.join(),
              remark: this.groupEditForm.groupRemark
            }
          }
          if (this.groupEditType === 'add') {
            this.addFilterRuleGroup(param)
          } else {
            this.updFilterRuleGroup(param)
          }
        } else {
          return false
        }
      })
    },
    addFilterRuleGroup(query) {
      Rule.addFilterRuleGroup(this, query).then(function (response) {
        let res = response.data
        if (res.code === '200') {
          this.$message.success(this.$t('message.txtManagement.txtMgtMsg5'))
          this.getFilterRuleGroupList()
        } else {
          this.$message.error(res.message)
        }
        this.onCloseGroupEdit()
      }.bind(this)).catch(response => {
        this.$message.error(response)
      })
    },
    updFilterRuleGroup(query) {
      Rule.updFilterRuleGroup(this, query).then(function (response) {
        let res = response.data
        if (res.code === '200') {
          this.$message.success(this.$t('message.systemManagement.sysMgtMsg4'))
          this.getFilterRuleGroupList()
        } else {
          this.$message.error(res.message)
        }
        this.onCloseGroupEdit()
      }.bind(this)).catch(response => {
        this.$message.error(response)
      })
    },
    delFilterRuleGroupById(id) {
      Rule.delFilterRuleGroupById(this, {params: {id: id}}).then(function (response) {
        let res = response.data
        if (res.code === '200') {
          this.$message.success(this.$t('message.txtManagement.txtMgtMsg3'))
          this.getFilterRuleGroupList()
        } else {
          this.$message.error(res.message)
        }
      }.bind(this)).catch(response => {
        this.$message.error(response)
      })
    },
    getFilterRuleGroupList() {
      Rule.getFilterRuleGroupList(this, {}).then(function (response) {
        let res = response.data
        if (res.code === '200') {
          this.filterRuleGroups = res.data
        } else {
          this.$message.error(res.message)
        }
      }.bind(this)).catch(response => {
        this.$message.error(response)
      })
    },
    onOpenFilterRule() {
      //this.getFilterRuleList()
      this.visibleFilterRule = true
    },
    onCloseFilterRule() {
      this.visibleFilterRule = false
    },
    getPeoplesList() {
      userGroupListService.userGroupListOption(this, {params: {}}).then((response) => {
        let res = response.data;
        if (res.code === '200') {
          this.peoplesList = res.data;
        } else {
          this.$message.error(res.message);
        }
        this.ruleEditForm.spinning=false
      }).catch((error) => {
        console.log("查询失败！" + error);
        this.ruleEditForm.spinning=false
      });
    },
    onOpenRuleEdit(type, record) {
      console.log("form:", this.ruleEditForm)
      this.visibleFilterRuleEdit = true
      if (type === 'add') {
        this.filterRuleEditTitle = this.$t('message.strategyManagement.filterRuleTitle1')
        this.ruleEditType = 'add'
        this.ruleEditForm.id = null
        this.ruleEditForm.filter_rule_name = ''
        this.ruleEditForm.filter_rule_value_id = ''
        this.ruleEditForm.filter_rule_value = ''
        this.ruleEditForm.controlScope = 5
        this.ruleEditForm.remark = ''
        this.ruleEditForm.sys_default = 0
        this.ruleEditForm.filter_rule_type = null
      } else {
        this.filterRuleEditTitle = this.$t('message.strategyManagement.filterRuleTitle2')
        this.ruleEditType = 'upd'
        this.$nextTick(() => {
          this.ruleEditForm.id = record.id
          this.ruleEditForm.filter_rule_name = record.filter_rule_name
          this.ruleEditForm.filter_rule_value_id = record.filter_rule_value_id
          this.ruleEditForm.filter_rule_value = record.filter_rule_value
          if (record.filter_rule_type === 1 || record.filter_rule_type === 2) {
            this.ruleEditForm.controlScope = record.filter_rule_value_id
          }
          this.ruleEditForm.remark = record.remark
          this.ruleEditForm.sys_default = record.sys_default
          this.ruleEditForm.filter_rule_type = record.filter_rule_type
        })
      }
    },
    onCloseRuleEdit() {
      this.$refs.ruleEditFormRef.resetFields()
      this.visibleFilterRuleEdit = false
    },
    onSubmitRuleEdit() {
      this.$refs.ruleEditFormRef.validate((valid) => {
        if (valid) {
          this.computeValue()
          let query = {
            data: {
              id: this.ruleEditForm.id,
              filter_rule_name: this.ruleEditForm.filter_rule_name,
              filter_rule_value_id: this.ruleEditForm.filter_rule_value_id,
              filter_rule_value: this.ruleEditForm.filter_rule_value,
              filter_rule_type: this.ruleEditForm.filter_rule_type,
              remark: this.ruleEditForm.remark,
              sys_default:this.ruleEditForm.sys_default
            }
          }
          if (this.ruleEditType === 'add') {
            this.addFilterRule(query)
          } else {
            this.updFilterRule(query)
          }
        } else {
          return false
        }
      })
    },
    computeValue() {
      if (this.ruleEditForm.sys_default === 1) return
      if (this.ruleEditForm.filter_rule_type === 1) {
        this.ruleEditForm.filter_rule_value = ` dt between subtractDays(now(),${this.ruleEditForm.controlScope+1}) and now()`
        this.ruleEditForm.filter_rule_value_id = this.ruleEditForm.controlScope
        return
      }
      if (this.ruleEditForm.filter_rule_type === 2) {
        this.ruleEditForm.filter_rule_value = ` touch_date between subtractDays(now(),${this.ruleEditForm.controlScope}) and now()`
        this.ruleEditForm.filter_rule_value_id = this.ruleEditForm.controlScope
        return
      }
      if (this.ruleEditForm.filter_rule_type === 3) {
        let peoples = this.peoplesList.find(value => value.value === this.ruleEditForm.filter_rule_value_id);
        this.ruleEditForm.filter_rule_value = peoples.filter_group
      }
    },
    addFilterRule(query) {
      Rule.addFilterRule(this, query).then(function (response) {
        let res = response.data
        if (res.code === '200') {
          this.$message.success(this.$t('message.txtManagement.txtMgtMsg5'))
          //this.getFilterRuleList()
        } else {
          this.$message.error(res.message)
        }
        this.onCloseRuleEdit()
      }.bind(this)).catch(response => {
        this.$message.error(response)
      })
    },
    updFilterRule(query) {
      Rule.updFilterRule(this, query).then(function (response) {
        let res = response.data
        if (res.code === '200') {
          this.$message.success(this.$t('message.systemManagement.sysMgtMsg4'))
          //this.getFilterRuleList()
        } else {
          this.$message.error(res.message)
        }
        this.onCloseRuleEdit()
      }.bind(this)).catch(response => {
        this.$message.error(response)
      })
    },
    delFilterRule(id) {
      Rule.delFilterRule(this, {params: {id: id}}).then(function (response) {
        let res = response.data
        if (res.code === '200') {
          this.$message.success(this.$t('message.txtManagement.txtMgtMsg3'))
          //this.getFilterRuleList()
        } else {
          this.$message.error(res.message)
        }
      }.bind(this)).catch(response => {
        this.$message.error(response)
      })
    },
    getFilterRuleList() {
      Rule.getFilterRuleList(this, {}).then(function (response) {
        let res = response.data
        if (res.code === '200') {
          this.filterRules = res.data
        } else {
          this.$message.error(res.message)
        }
      }.bind(this)).catch(response => {
        this.$message.error(response)
      })
    },
  },

}
</script>
