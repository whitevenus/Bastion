<template>
  <div>
    <!--  header-->
    <a-page-header style="width: 105%; margin-left: -20px" title="">
      <template slot="tags">
        <a-breadcrumb>
          <a-breadcrumb-item href="">
            <a-icon type="setting" />
            <span>精准沟通</span>
          </a-breadcrumb-item>
          <a-breadcrumb-item href="">
            <a-icon type="book" />
            <span>策略配置</span>
          </a-breadcrumb-item>
          <a-breadcrumb-item href="">
            <a-icon type="book" />
            <span>策略分类管理</span>
          </a-breadcrumb-item>
        </a-breadcrumb>
      </template>
    </a-page-header>
    <div class="page-title">策略分类管理</div>

    <!-- 内容 -->
    <div>
      <a-card>
        <a-row :gutter="24">
          <a-col class="gutter-row" :span="8" style="overflow-x: auto">
            <p class="title">
              {{ $t("message.strategyManagement.classificationTitle1") }}
            </p>
            <a-spin :spinning="spinningTreeMenu" style="min-height: 200px">
              <a-tree
                v-if="treeData.length"
                :tree-data="treeData"
                :defaultSelectedKeys="defaultSelectedKeys"
                :defaultExpandedKeys="defaultExpandedKeys"
                show-line
                @select="onSelect"
              >
                <template slot="title" slot-scope="item">
                  <span>{{ item.label }}</span>
                </template>
                <template slot="key" slot-scope="item">
                  <span>{{ item.id }}</span>
                </template>
              </a-tree>
            </a-spin>
          </a-col>
          <a-col class="gutter-row" :span="16">
            <p class="title">
              {{ $t("message.strategyManagement.classificationTitle2") }}
              <a-button
                style="float: right"
                type="primary"
                @click="addNewType()"
                >{{
                  $t("message.strategyManagement.classificationBtn1")
                }}</a-button
              >
            </p>
            <a-table
              v-if="strategy_data.length > 0"
              bordered
              :columns="defaultTableColumns"
              row-key="id"
              :style="{ marginTop: '0px' }"
              :data-source="strategy_data"
              :loading="tableLoading"
              :pagination="pagination"
              @change="handleTableChange"

            >
              <template slot="operation" slot-scope="text, record">
                <a-tooltip placement="top">
                  <template slot="title">
                    <span>{{
                      $t("message.strategyManagement.BWMEditText1")
                    }}</span>
                  </template>
                  <a-button
                    type="primary"
                    shape="circle"
                    class="edit-btn-icon"
                    @click="editBehavior(record)"
                  />
                </a-tooltip>

                <a-tooltip>
                  <a-popconfirm
                    @confirm="deleteBehavior(record)"
                    :ok-text="$t('message.strategyManagement.BWMEditText4')"
                    :cancel-text="$t('message.strategyManagement.globalText3')"
                    placement="right"
                  >
                    <template slot="title">
                      <div>
                        {{ $t("message.strategyManagement.classfiDeleteTip") }}
                      </div>
                      <div>
                        {{ $t("message.strategyManagement.classfiDeleteok") }}?
                      </div>
                    </template>
                    <a-button
                      type="primary"
                      shape="circle"
                      class="delete-btn-icon"
                    ></a-button>
                  </a-popconfirm>
                </a-tooltip>
              </template>

            </a-table>
            <template v-else>
              <a-divider />
              <a-empty :image="simpleImage" />
            </template>
            <!-- <my-pagination ref="myPaginationRef" :total="total" :current="pageNum" :page-size-options="[10,20,50]" :page-size="pageSize" show-size-changer show-quick-jumper @change="getTableData"></my-pagination> -->

          </a-col>
        </a-row>
      </a-card>
    </div>

    <!-- 新增分类弹窗 -->
    <a-modal
      :title="modalTitle1"
      :visible="showTypeModal"
      :maskClosable="false"
      :centered="true"
      @ok="handleOk"
      @cancel="handleCancel"
      destroyOnClose
      :width="790"
      :okText="$t('message.strategyManagement.BWMEditText4')"
      :cancelText="$t('message.strategyManagement.globalText3')"
    >
      <a-form-model
        ref="addtype"
        :rules="addTypRules"
        :model="addTypeform"
        :label-col="{ span: 5 }"
        :wrapper-col="{ span: 12 }"
      >
        <a-form-model-item
          :label="$t('message.strategyManagement.classTablecol1')"
          name="pid"
        >
          <a-tree-select
            v-model="addTypeform.pid"
            :tree-data="filterTreeData"
            :placeholder="$t('message.strategyManagement.classTablecol2')"
            allow-clear
            style="width: 100%"
          >
          </a-tree-select>
          <!-- <a-select
            show-search
            :filter-option="pidFilterOption"
            :placeholder="$t('message.strategyManagement.classTablecol2')"
            @change="handleSelectPidChange"
            v-model="addTypeform.pid"
          >
            <a-select-option
              v-for="parentType in strategyParentType"
              :key="parentType"
            >
              {{ parentType.label }}
            </a-select-option>
          </a-select> -->
        </a-form-model-item>
        <a-form-model-item
          :label="$t('message.strategyManagement.classTablecol3')"
          prop="id"
        >
          <a-input v-model="addTypeform.tid" />
        </a-form-model-item>

        <a-form-model-item
          :label="$t('message.strategyManagement.classTablecol4')"
          prop="name"
        >
          <a-input v-model="addTypeform.name" />
        </a-form-model-item>
      </a-form-model>
    </a-modal>
  </div>
</template>

<script>
// import utils from "@/utils";
import { Empty } from "ant-design-vue";
import service from "@/interface/pages/Strategy/strategyMananement";
// import {check} from "../../utils/auth";
import MyPagination from "@/components/MyPagination";

let selectId = 1;
export default {
  name: "StrategySortManagement",
  data() {
    let checkId = (rule, value, callback) => {
      if (!value) {
        callback("不能为空");
        console.log("ID验证" + value);
        return;
      } else {
        callback();
        // var params = {
        //   type_id: value,
        // };
        // service
        //   .checkIdEvent(this, { params: params })
        //   .then(
        //     function (resp) {
        //       var res = resp.data;
        //       if ((res.code = "200")) {
        //         if (res.data) {
        //           callback();
        //         } else {
        //           callback("！id重复！");
        //           setTimeout(() => {
        //             // this.addTypeform.id = "";
        //           }, 1000);
        //           return Promise.reject("id重复");
        //         }
        //       }
        //     }.bind(this)
        //   )
        //   .catch((reason) => {
        //     console.log(reason);
        //   });
      }
    };
    let checkName = (rule, value, callback) => {
      if (!value) {
        console.log("名称验证" + value);
        callback("不能为空");
        return;
      } else {
        callback();
        // var params = {
        //   name: value,
        // };
        // service
        //   .checkNameEvent(this, { params: params })
        //   .then(
        //     function (resp) {
        //       var res = resp.data;
        //       if ((res.code = "200")) {
        //         if (res.data) {
        //           callback();
        //         } else {
        //           callback("name重复！");
        //           setTimeout(() => {
        //             this.addTypeform.name = "";
        //           }, 1000);
        //         }
        //       }
        //     }.bind(this)
        //   )
        //   .catch((reason) => {
        //     console.log(reason);
        //   });
      }
    };

    return {
      modalTitle: "新增分类",
      modalTitle1: "",
      showTypeModal: false,
      // addTypeform: this.$form.createForm(this, { name: 'coordinated' }),
      addTypeform: {
        pid: "",
        tid: "",
        name: "",
      },
      strategyParentType: [],
      spinningTreeMenu: false,
      defaultSelectedKeys: [],
      defaultExpandedKeys: [],
      addTypRules: {
        pid: [
          {
            required: true,
            message: () => this.$t("message.strategyManagement.classRules1"),
            trigger: "blur",
          },
          { validator: checkId, trigger: "change" },
        ],
        name: [
          {
            required: true,
            message: () => this.$t("message.strategyManagement.classRules2"),
            trigger: "blur",
          },
          { validator: checkName, trigger: "change" },
        ],
      },
      treeData: [],
      filterTreeData:[],
      treeLevel: 1,
      level2Colums: [
        {
          title: () => this.$t("message.strategyManagement.classfiTableCol1"),
          dataIndex: "TenantId",
        },
        {
          title: () => this.$t("message.strategyManagement.classfiTableCol2"),
          dataIndex: "label",
        },
        {
          title: () => this.$t("message.strategyManagement.classfiTableCol3"),
          dataIndex: "parent_id",
        },
        {
          title: () =>
            this.$t("message.strategyManagement.strategyTableTitle10"),
          dataIndex: "id",
          width: 120,
          scopedSlots: { customRender: "operation" },
        },
      ],
      level3Colums: [
        { title: "类型标识", dataIndex: "id" },
        { title: "类型名称", dataIndex: "label" },
        { title: "父级", dataIndex: "pid" },
        {
          title: "操作",
          dataIndex: "id",
          width: 120,
          scopedSlots: { customRender: "operation" },
        },
      ],
      level4Colums: [
        { title: "类型标识", dataIndex: "id" },
        { title: "类型名称", dataIndex: "label" },
        { title: "父级", dataIndex: "pid" },
        {
          title: "操作",
          dataIndex: "id",
          width: 120,
          scopedSlots: { customRender: "operation" },
        },
      ],
      strategy_data: [],
      tableLoading: false,
      currentCheckId:null,
      pagination: {
        current: 1,
        pageSize: 10,
        total: 100,
        showSizeChanger: true,
        showQuickJumper: true,
      },
    };
  },
  components:{
    MyPagination
  },
  beforeCreate() {
    this.simpleImage = Empty.PRESENTED_IMAGE_SIMPLE;
  },
  computed: {
    defaultTableColumns: function () {
      let tableC = null;
      // if (this.treeLevel === 1) {
      //   tableC = null;
      // } else if (this.treeLevel === 2) {
      tableC = this.level2Colums;
      // } else if (this.treeLevel === 3) {
      //   tableC = this.level3Colums;
      // } else if (this.treeLevel === 4) {
      //   tableC = this.level4Colums;
      // }
      return tableC;
    },
  },
  created() {
    this.getStrategyTreeMenu();
    this.gettreeDataEvent();
    this.getOptions();
  },
  methods: {
    gettreeDataEvent() {
      service
        .getTreeEvent(this, { param: {} })
        .then(
          function (resp) {
            var res = resp.data;
            if (res.code == "200") {
              this.treeData = res.data;
              // 转换数据格式以适配 a-tree-select 组件
              this.filterTreeData = this.transformTreeData(this.treeData);
            }
          }.bind(this)
        )
        .catch((reason) => {
          console.log(reason);
        });
    },

    // 转换树数据格式，确保每个节点都有正确的属性
    transformTreeData(data) {
      return data.map(item => {
        const node = {
          title: item.label || item.title,
          value: item.id,
          key: item.id,
          level: item.level,
          ...item // 保留原始数据的所有属性
        };
        
        if (item.children && item.children.length > 0) {
          node.children = this.transformTreeData(item.children);
        }
        
        return node;
      });
    },

    // 根据 value 值在树结构中查找对应的节点对象
    findNodeByValue(treeData, value) {
      for (let node of treeData) {
        if (node.value === value) {
          return node;
        }
        if (node.children && node.children.length > 0) {
          const found = this.findNodeByValue(node.children, value);
          if (found) {
            return found;
          }
        }
      }
      return null;
    },

    getOptions() {
      service
        .getParentOptionEvent(this, { param: {} })
        .then(
          function (resp) {
            var res = resp.data;
            if (res.code == "200") {
              this.strategyParentType = res.data;
            }
          }.bind(this)
        )
        .catch((reason) => {
          console.log(reason);
        });
    },

    addNewType() {
      this.modalTitle = "新增分类";
      this.modalTitle1 = this.$t("message.strategyManagement.classfiAddTitle");
      this.showTypeModal = true;
      this.addTypeform = {
        pid: "",
        tid: "",
        name: "",
      };
    },
    deleteBehavior(record) {
      var data = {
        id: record.id,
      };
      service
        .delTypeEvent(this, { data: data })
        .then(
          function (resp) {
            var res = resp.data;
            if (res.code == "200") {
              if (res.data) {
                this.$message.success(
                  this.$t(
                    "message.strategyManagement.CategoryDeletedSuccessfully"
                  ),
                  1
                );
              } else {
                this.$message.error(
                  this.$t(
                    "message.strategyManagement.CategoryDeletedException"
                  ),
                  1
                );
              }
              setTimeout(() => {
                this.getStrategyByLevel(data.tid);
              }, 1000);
              this.getStrategyTreeMenu();
              this.gettreeDataEvent();
            }
          }.bind(this)
        )
        .catch((reason) => {
          console.log(reason);
        });
    },
    editBehavior(record) {
      console.log(record);
      this.modalTitle = "编辑分类";
      this.modalTitle1 = this.$t("message.strategyManagement.classfiEditTitle");
   

      this.addTypeform = {
        tid: record.TenantId,
        pid: record.parent_id , // 使用父级ID作为选中值
        name: record.label,
        level: record.level,
        id: record.id,
      };
      this.showTypeModal = true;
    },
    handleSelectPidChange(value) {
      this.addTypeform.pid = value;
      console.log(value);
    },
    handleSelectIdChange(value) {
      console.log(value);
    },
    handleSelectNameChange(value) {
      console.log(value);
    },
    handleOk() {
      this.$refs.addtype.validate((valid) => {
        if (valid) {
          if (this.modalTitle == "新增分类") {
            // 根据选中的 value 找到对应的节点对象
            const selectedNode = this.findNodeByValue(this.filterTreeData, this.addTypeform.pid);
            console.log('选中的节点:', selectedNode);
            
            var data = {
              Level: selectedNode ? selectedNode.level : 1,
              ParentId: selectedNode ? selectedNode.id : null,
              TenantId: this.addTypeform.tid,
              LevelName: this.addTypeform.name,
            };
            service
              .addTypeEvent(this, { data: data })
              .then(
                function (resp) {
                  var res = resp.data;
                  if (res.code == "200") {
                    if (res.data) {
                      this.$message.success(
                        this.$t(
                          "message.strategyManagement.CategoryAddSuccessfully"
                        ),
                        1
                      );
                    } else {
                      this.$message.error(
                        this.$t(
                          "message.strategyManagement.CategoryAddException"
                        ),
                        1
                      );
                    }
                  }
                }.bind(this)
              )
              .catch((reason) => {
                console.log(reason);
              });
          } else {
            console.log(this.addTypeform,11)
            var data = {
              ParentId: this.addTypeform.pid,
              category_id: this.addTypeform.id,
              LevelName: this.addTypeform.name,
              Tenant: this.addTypeform.tid,
              level: this.addTypeform.level,
            };
            service
              .updateTypeEvent(this, { data: data })
              .then(
                function (resp) {
                  var res = resp.data;
                  if (res.code == "200") {
                    if (res.data) {
                      this.$message.success(
                        this.$t(
                          "message.strategyManagement.CategoryEditSuccessfully"
                        ),
                        1
                      );
                    } else {
                      this.$message.error(
                        this.$t(
                          "message.strategyManagement.CategoryEditException"
                        ),
                        1
                      );
                    }
                  }
                }.bind(this)
              )
              .catch((reason) => {
                console.log(reason);
              });
            setTimeout(() => {
              this.getStrategyByLevel(data.tid);
            }, 1000);
          }

          setTimeout(() => {
            this.getStrategyTreeMenu();
            this.gettreeDataEvent();
          }, 1000);

          this.showTypeModal = false;
        } else {
          console.log("##" + valid);
        }
      });
    },
    handleCancel() {
      this.$refs.addtype.resetFields();
      this.showTypeModal = false;
    },
    onSelect(selectedKeys, info) {
      this.pagination.current = 1;
      this.pagination.total = 0;
      // 选中树的级别
      this.treeLevel = info.node.$vnode.data.props.level;
      var id = info.node.$vnode.data.props.id;
      selectId = id;
      // console.log(this.addTypeform);
      console.log(this.treeLevel);
      //叶子节点才能点击
      // let isLeaf = info.node.isLeaf
      let seleKey = selectedKeys[0];
      // 选中
      if (info.selected) {
        this.seleKey = seleKey;
        // console.log(this.seleKey);
        if (
          this.seleKey == "personalized promo" ||
          this.seleKey == "nopersonalizedpromo"
        ) {
          // this.strategy_data = [];
          this.getStrategyByLevel(id);
        } else {
          this.getStrategyByLevel(id);
        }
      }
    },
    handleTableChange(pagination){
      this.pagination.current = pagination.current;
      this.pagination.pageSize = pagination.pageSize;
      this.getTableData();
    },
    getTableData() {
      var data = {
        parent_id: this.currentCheckId,
        page_size:this.pagination.pageSize,
        page:this.pagination.current,
      };
      service
        .getTypeDataByLevelEvent(this, { data: data })
        .then(
          function (resp) {
            var res = resp.data;
            if (res.code == "200") {
              if (
                res.data.data.length > 0
                // res.data.length > 0 &&
                // typeof res.data[0].type_id != "undefined"
              ) {
                this.strategy_data = res.data.data;
                this.pagination.pageSize = res.data.page_size;
                this.pagination.current = res.data.page;
                this.pagination.total = res.data.total
              } else {
                this.strategy_data = [];
              }
            }
          }.bind(this)
        )
        .catch((reason) => {
          console.log(reason);
        });
    },
    getStrategyByLevel(val) {
      if (val === 1) {
        this.strategy_data = [];
      } else {
        this.currentCheckId=val;
        this.getTableData();
      }
    },
    getStrategyTreeMenu() {
      this.spinningTreeMenu = true;
      // this.treeData = []

      setTimeout(() => {
        this.spinningTreeMenu = false;
      }, 2000);
    },
    pidFilterOption(input, option) {
      return (
        option.componentOptions.children[0].text
          .toLowerCase()
          .indexOf(input.toLowerCase()) >= 0
      );
    },
  },
};
</script>

<style scoped lang="less">
.card {
  border-radius: 4px;
  border: 1px solid #ebeef5;
  background-color: #fff;
  overflow: hidden;
  color: #303133;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
}

.card /deep/ .ant-card-body {
  padding-left: 0 !important;
  padding-top: 0 !important;
  padding-bottom: 0 !important;
}
.title {
  font-weight: bold;
  color: #000;
  margin-bottom: 20px;
}
</style>
