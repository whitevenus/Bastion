<template>
  <div>
    <!--  header-->
    <a-page-header style="width: 105%; margin-left: -20px" title="">
      <template slot="tags">
        <a-breadcrumb>
          <a-breadcrumb-item href="">
            <a-icon type="database" />
            <span>{{ $t("message.DataSetTagManagement.title1") }}</span>
          </a-breadcrumb-item>
          <a-breadcrumb-item href="">
            <a-icon type="tag" />
            <span>{{ $t("message.DataSetTagManagement.title2") }}</span>
          </a-breadcrumb-item>
        </a-breadcrumb>
      </template>
    </a-page-header>
    <div class="page-title" style="margin-bottom: 20px">
      {{ $t("message.DataSetTagManagement.title2") }}
    </div>

    <!-- 按钮管理 search card   -->
    <div class="search">
      <a-card>
        <a-row :gutter="32">
          <a-col class="gutter-row" :span="7">
            <a-input
              :size="$globalSize"
              type="text"
              ref="tagIdInputValue"
              :placeholder="$t('message.DataSetTagManagement.rulesFieldIdRequired')"
              allowClear
            >
              <div slot="addonBefore">
                {{ $t("message.DataSetTagManagement.tagTabTitle1") }}：
              </div>
            </a-input>
          </a-col>
          <a-col class="gutter-row" :span="7">
            <a-input
              :size="$globalSize"
              type="text"
              ref="tagCNSearchInput"
              :placeholder="$t('message.DataSetTagManagement.rulesFieldNameCnRequired')"
              allowClear
            >
              <div slot="addonBefore">
                {{ $t("message.DataSetTagManagement.tagTabTitle2") }}：
              </div>
            </a-input>
          </a-col>
          <a-col class="gutter-row" :span="10">
            <a-button
              :size="$globalSize"
              style="width: 80px; float: right"
              type="primary"
              @click="tagSearch"
              >{{ $t("message.commonUsage.search") }}</a-button
            >
          </a-col>
        </a-row>
      </a-card>
    </div>

    <div class="content">
      <a-card>
        <div
          class="left"
          style="
            display: inline-block;
            width: 23%;
            vertical-align: top;
            overflow-x: auto;
          "
        >
          <p style="margin-top: 30px; font-weight: bold; color: #000">
            {{ $t("message.addUserGroup.TagDisplay") }}
          </p>
          <a-spin :spinning="spinningTreeMenu" style="min-height: 100px">
            <a-tree
              v-if="treeData.length"
              :tree-data="treeData"
              :defaultSelectedKeys="defaultSelectedKeys"
              :defaultExpandedKeys="defaultExpandedKeys"
              show-line
              @select="onSelect"
            >
            </a-tree>
          </a-spin>
        </div>
        <div
          class="right"
          style="display: inline-block; width: 77%; vertical-align: top"
        >
          <a-tabs :activeKey="tagAuthShowWhich" @change="changeTagAuthPage">
            <template slot="tabBarExtraContent">
              <a-button type="primary" :size="$globalSize" @click="openAddModal" style="margin-right: 16px;"
                >{{ $t('message.DataSetTagManagement.addLabel') }}</a-button
              >
              <a-button type="primary" :size="$globalSize" @click="openAddRuleTag" style="margin-right: 16px;"
                >{{ $t('message.DataSetTagManagement.addRuleLabel') }}</a-button
              >
              <a-dropdown :trigger="['hover']">
                <a-button :size="$globalSize" type="primary">
                  {{ $t("message.strategyPushMgt.fileOperations") }}
                  <a-icon type="down" />
                </a-button>
                <a-menu slot="overlay">
                  <a-menu-item key="import" @click="handleImport">
                    <a-icon type="upload" />
                    {{ $t("message.commonUsage.upload") }}
                  </a-menu-item>
                  <a-menu-item key="download" @click="handleDownloadTemplate">
                    <a-icon type="download" />
                    {{ $t("message.commonUsage.downloadTemplate") }}
                  </a-menu-item>
                </a-menu>
              </a-dropdown>
            </template>
            <a-tab-pane key="标签列表" :tab="$t('message.addUserGroup.TagList')">
              <a-table
                :columns="columns"
                row-key="id"
                :pagination="false"
                :data-source="tag_level_data"
                :loading="loading"
                :scroll="{ x: 1500 }"
              >
                <template slot="tag_value" slot-scope="text">
                  <a-tooltip placement="bottom">
                    <template slot="title">
                      <div v-if="text.toString().length >= 18">
                        {{ text.toString() }}
                      </div>
                    </template>
                    <div v-if="text.toString().length >= 18">
                      {{ text.toString().substr(0, 18) }}
                    </div>
                  </a-tooltip>
                  <div v-if="text.toString().length < 18">{{ text }}</div>
                </template>

                <template slot="tag_value" slot-scope="text, record">
                  <span>{{ showValue(record.tag_value) }}</span>
                </template>

                <template slot="create_time" slot-scope="text, record">
                  <span>{{
                    record.create_time
                  }}</span>
                </template>

                <template slot="update_time" slot-scope="text, record">
                  <span>{{
                    record.update_time
                  }}</span>
                </template>

                <template slot="use" slot-scope="text, record, index">
                  <a-tooltip placement="top">
                    <template slot="title">
                      <span>{{
                        record.status == 0
                          ? $t("message.userGroupList.enable")
                          : $t("message.userGroupList.disable")
                      }}</span>
                    </template>
                    <a-switch
                      checked-children=""
                      un-checked-children=""
                      :checked="record.status == 1"
                      @change="changEnable(record, index)"
                    />
                  </a-tooltip>
                </template>
                <template slot="actions" slot-scope="text, record">
                  <a-dropdown>
                    <a-menu slot="overlay" @click="(e) => handleActionMenuClick(e, record)">
                      <a-menu-item v-if="record.use_type == 'rule'" key="copy">
                        {{ $t('message.commonUsage.copy') }}
                      </a-menu-item>
                      <a-menu-item key="edit">
                        {{ $t('message.commonUsage.edit') }}
                      </a-menu-item>
                    </a-menu>
                    <a-button>
                      {{ $t('message.commonUsage.operation') }}
                      <a-icon type="down" />
                    </a-button>
                  </a-dropdown>
                </template>
              </a-table>
              <my-pagination
                ref="myPaginationRef"
                @change="searchData"
                :total="totalCount"
                :immediately="false"
                style="padding-top: 20px"
              ></my-pagination>
            </a-tab-pane>
            <a-tab-pane key="提交记录" :tab="$t('message.DataSetTagManagement.title3')">
              <a-spin :spinning="spinning">
                <a-table
                  :columns="tagAuthRecordColumns"
                  row-key="ID"
                  :data-source="tagAuthLogs"
                  :pagination="false"
                >
                  <template slot="SubmittedAt" slot-scope="text, record">
                    <span>{{
                      showTime(record.SubmittedAt)
                    }}</span>
                  </template>
                  <template slot="OperationDetails" slot-scope="text, record">
                    <span>{{ record.OperationDetails }}</span>
                  </template>
                </a-table>
                <my-pagination
                  ref="myPaginationResRef"
                  @change="getSubmitRecordList"
                  :total="resTotalCount"
                  :immediately="false"
                  style="padding-top: 20px"
                ></my-pagination>
              </a-spin>
            </a-tab-pane>
          </a-tabs>
        </div>
      </a-card>
    </div>
    <a-modal
      :visible="addEditVisible"
      :confirmLoading="confirmLoading"
      :title="isEdit ? $t('message.DataSetTagManagement.modalEditTitle') : $t('message.DataSetTagManagement.modalAddTitle')"
      @ok="submitTagForm"
      @cancel="closeAddEditModal"
    >
      <a-form-model
        ref="tagFormRef"
        :model="tagForm"
        :rules="tagRules"
        :label-col="{ span: 8 }"
        :wrapper-col="{ span: 16 }"
      >
        <a-form-model-item :label="$t('message.DataSetTagManagement.fieldLabelCode')" prop="fieldName">
          <a-input v-model="tagForm.fieldName" :maxLength="64" allowClear :placeholder="$t('message.commonUsage.pleaseEnter')" />
        </a-form-model-item>
        <a-form-model-item :label="$t('message.DataSetTagManagement.fieldLabelNameCn')" prop="nameCn">
          <a-input v-model="tagForm.nameCn" :maxLength="64" allowClear :placeholder="$t('message.commonUsage.pleaseEnter')" />
        </a-form-model-item>
        <a-form-model-item :label="$t('message.DataSetTagManagement.fieldLabelNameEn')" prop="nameEn">
          <a-input v-model="tagForm.nameEn" :maxLength="64" allowClear :placeholder="$t('message.commonUsage.pleaseEnter')" />
        </a-form-model-item>
        <a-form-model-item :label="$t('message.DataSetTagManagement.fieldLabelLevel')" prop="levelPath">
          <a-cascader
            v-model="tagForm.levelPath"
            :options="treeData"
            :fieldNames="{ label: 'title', value: 'key', children: 'children' }"
            :change-on-select="false"
            :show-search="true"
            :placeholder="$t('message.addUserGroup.SelectLabel')"
          />
        </a-form-model-item>
        <a-form-model-item :label="$t('message.DataSetTagManagement.fieldLabelType')" prop="tagType">
          <a-select
            v-model="tagForm.tagType"
            :placeholder="$t('message.commonUsage.pleaseEnter')"
            :getPopupContainer="(trigger) => trigger.parentNode"
          >
            <a-select-option
              v-for="t in tagTypeOptions"
              :key="t.value"
              :value="t.value"
              >{{ t.label }}</a-select-option
            >
          </a-select>
        </a-form-model-item>
        <a-form-model-item :label="$t('message.DataSetTagManagement.fieldLabelUseType')" prop="useType">
          <a-select
            v-model="tagForm.useType"
            :placeholder="$t('message.commonUsage.pleaseEnter')"
          >
            <a-select-option
              v-for="t in useTypeOptions"
              :key="t.value"
              :value="t.value"
            >
              <span>{{ t.label }}</span>
            </a-select-option>
          </a-select>
        </a-form-model-item>
      </a-form-model>
    </a-modal>
    <!-- 复制规则标签弹窗 -->
    <a-modal
      :visible="copyVisible"
      :title="$t('message.DataSetTagManagement.copyRuleLabelTitle')"
      :maskClosable="false"
      :confirmLoading="copyConfirmLoading"
      @ok="handleCopyRuleLabel"
      @cancel="handleCopyCancel"
      destroyOnClose
    >
      <a-form-model
        ref="copyRuleLabelRef"
        :model="copyForm"
        :rules="copyFormRules"
        :label-col="{ span: 8 }"
        :wrapper-col="{ span: 16 }"
      >
        <a-form-model-item :label="$t('message.DataSetTagManagement.copyRuleLabelNewName')" prop="rule_name">
          <a-input :size="$globalSize" v-model="copyForm.rule_name" :placeholder="$t('message.DataSetTagManagement.copyRuleLabelNewName')" />
        </a-form-model-item>
        <a-form-model-item :label="$t('message.DataSetTagManagement.fieldLabelNameEn')" prop="rule_name_en">
          <a-input :size="$globalSize" v-model="copyForm.rule_name_en" :placeholder="$t('message.commonUsage.pleaseEnter')" />
        </a-form-model-item>
        <a-form-model-item :label="$t('message.DataSetTagManagement.copyRuleLabelSourceName')">
          <span>{{ copyForm.source_rule_name }}</span>
        </a-form-model-item>
        <a-form-model-item :label="$t('message.DataSetTagManagement.copyRuleLabelSourceId')">
          <span>{{ copyForm.rule_label_id }}</span>
        </a-form-model-item>
      </a-form-model>
    </a-modal>
    <!-- 导入弹窗 -->
    <a-modal
      :visible="importVisible"
      :title="$t('message.commonUsage.upload')"
      :maskClosable="false"
      width="600px"
      @ok="handleImportSubmit"
      @cancel="handleImportCancel"
      :confirmLoading="importLoading"
    >
      <a-upload-dragger
        :before-upload="beforeUpload"
        :file-list="fileList"
        :remove="removeFile"
        accept=".xlsx,.xls,.csv"
      >
      <p class="ant-upload-drag-icon">
        <a-icon type="inbox" style="color: #d46910" />
      </p>
      <p class="ant-upload-text">
        <span style="color: blue">点击或拖拽文件</span>到此区域上传
      </p>
      <p class="ant-upload-text">
        <span style="color: orangered; font-size: 14px">支持 Excel 格式文件（.xlsx, .xls）和CSV，文件大小不超过 10MB</span>
      </p>
      </a-upload-dragger>
    </a-modal>
    <!-- </a-spin> -->
  </div>
</template>
<script>
import utils from "@/utils";
import tagAuthorityManagementService from "@/interface/pages/Authority/tagAuthorityManagement";
import tagManagementService from "@/interface/pages/Tag/tagManagement";
import ATextarea from "ant-design-vue/es/input/TextArea";
import MyPagination from "@/components/MyPagination";
export default {
  name: "TagMgt",
  components: { ATextarea, MyPagination },
  data() {
    return {
      treeData: [],
      selectedKey: null,
      defaultSelectedKeys: [],
      defaultExpandedKeys: [],
      spinningTreeMenu: false,
      //search
      tagCNSearchInput: "",
      tagIdInputValue: "",
      tagAuthShowWhich: "标签列表",
      spinningTag: false,
      tagAuthLogs: [],
      tagAuthRecordColumns: [
        { dataIndex: "ID", title: () => this.$t('message.DataSetTagManagement.recdColId') },
        { dataIndex: "LabelID", title: () => this.$t('message.DataSetTagManagement.recdColLabelId') },
        { dataIndex: "SubmittedUser", title: () => this.$t('message.DataSetTagManagement.recdColUser') },
        { dataIndex: "SubmittedAt", title: () => this.$t('message.DataSetTagManagement.recdColTime'), scopedSlots: { customRender: "SubmittedAt" } },
        { dataIndex: "OperationDetails", title: () => this.$t('message.DataSetTagManagement.recdColDetail'), scopedSlots: { customRender: "OperationDetails" } },
      ],
      search: "",
      tree_select: [],
      tree_input: "",
      // search_tree_option_data: [],

      columns: [
        {
          title: "ID",
          dataIndex: "id",
          sorter: (a, b) => a.id > b.id, //排序
          // width: 200,
          fixed: "left",
        },
        {
          title: () => this.$t("message.DataSetTagManagement.tagTabTitle1"),
          dataIndex: "dim_code",
          align: "left",
          width: 200,
          fixed: "left",
        },
        // {
        //   title: "标签分类",
        //   align: "left",
        //   dataIndex: "tag_group_type",
        //   width: 240,
        //   scopedSlots: { customRender: "tag_group_type" },
        // },
        {
          title: () => this.$t("message.DataSetTagManagement.tagTabTitle2"),
          align: "left",
          dataIndex: "dim_name_cn",
        },
        {
          title: () => this.$t("message.DataSetTagManagement.tagTabTitle3"),
          align: "left",
          dataIndex: "create_time",
          //sorter: (a, b) =>
          //  this.string2Date(a.create_time) - this.string2Date(b.create_time),
          scopedSlots: { customRender: "create_time" },
        },
        {
          title: () => this.$t("message.DataSetTagManagement.tagTabTitle4"),
          align: "left",
          dataIndex: "update_time",
          // width: 180,
          //sorter: (a, b) =>
          //  this.string2Date(a.update_time) - this.string2Date(b.update_time),
          scopedSlots: { customRender: "update_time" },
        },
        {
          title: () => this.$t("message.commonUsage.operation"),
          align: "center",
          fixed: "right",
          key: "actions",
          scopedSlots: { customRender: "actions" },
        },
        {
          title: () => this.$t("message.DataSetTagManagement.tagTabTitle6"),
          align: "center",
          dataIndex: "use",
          fixed: "right",
          // width: 100,
          scopedSlots: { customRender: "use" }, //格式化，需要注意的是a-table中插槽的绑定
        },
      ],
      tagAuthLogs_currentPage: 1,
      tagAuthLogs_pageSize: 10,
      submit_user_name: "",
      category: [],
      tag_level_data: [],
      tag_level_data1: [],
      spinning: false,
      loading: false,
      resTotalCount: 0,
      totalCount: 0,
      getDataType: "byLevel",
      // add/edit modal
      addEditVisible: false,
      isEdit: false,
      confirmLoading: false,
      tagForm: {
        id: undefined,
        fieldName: "",
        nameCn: "",
        nameEn: "",
        levelPath: [],
        tagType: undefined,
        useType: "",
      },
      // 复制规则标签弹窗
      copyVisible: false,
      copyConfirmLoading: false,
      copyForm: {
        rule_label_id: null,
        rule_name: "",
        rule_name_en: "",
        source_rule_name: "",
      },
      copyFormRules: {
        rule_name: [
          { required: true, message: () => this.$t('message.DataSetTagManagement.copyRuleLabelNameRequired'), trigger: 'blur' },
        ],
        rule_name_en: [
          { required: true, message: () => this.$t('message.DataSetTagManagement.rulesFieldNameEnRequired'), trigger: 'blur' },
        ],
      },
      tagRules: {
        fieldName: [
          { required: true, message: () => this.$t('message.DataSetTagManagement.rulesFieldIdRequired'), trigger: 'blur' },
        ],
        nameCn: [
          { required: true, message: () => this.$t('message.DataSetTagManagement.rulesFieldNameCnRequired'), trigger: 'blur' },
        ],
        nameEn: [
          { required: true, message: () => this.$t('message.DataSetTagManagement.rulesFieldNameEnRequired'), trigger: 'blur' },
        ],
        levelPath: [
          { required: true, message: () => this.$t('message.DataSetTagManagement.rulesLevelRequired'), trigger: 'change' },
        ],
        tagType: [
          { required: true, message: () => this.$t('message.DataSetTagManagement.rulesTypeRequired'), trigger: 'change' },
        ],
      },
      tagTypeOptions: [
        { label: "date", value: "date" },
        { label: "integer", value: "integer" },
        { label: "float", value: "float" },
        { label: "string", value: "string" },
      ],
      useTypeOptions: [
        { label: this.$t('message.DataSetTagManagement.useTypeRuleSearch'), value: "search" },
        { label: this.$t('message.DataSetTagManagement.useTypeRuleList'), value: "list" },
        { label: this.$t('message.DataSetTagManagement.useTypeRuleDate'), value: "date" },
        { label: this.$t('message.DataSetTagManagement.useTypeRuleValue'), value: "value" },
      ],
      // 导入相关
      importVisible: false,
      importLoading: false,
      fileList: [],
      uploadFile_: null,
    };
  },
  created() {},
  mounted() {
    this.getTagTreeMenu();
  },
  watch: {
    getDataType(val) {
      this.$refs.myPaginationRef.initCurrent();
    },
  },
  methods: {
    handleActionMenuClick(e, record) {
      switch (e.key) {
        case 'copy':
          this.openCopyModal(record);
          break;
        case 'edit':
          this.openEditModal(record);
          break;
      }
    },
    openCopyModal(record) {
      if (!record) return;
      // 后端要求参数为 rule_label_id 和 rule_name，这里优先取对应字段，不存在时退化为 id/dim_name_cn
      const ruleId = record.rule_label_id || record.id;
      const sourceName = record.rule_name || record.dim_name_cn || '';
      this.copyForm = {
        rule_label_id: ruleId,
        rule_name: '',
        rule_name_en: '',
        source_rule_name: sourceName,
      };
      this.copyVisible = true;
      this.$nextTick(() => {
        if (this.$refs.copyRuleLabelRef) this.$refs.copyRuleLabelRef.clearValidate();
      });
    },
    handleCopyCancel() {
      this.copyVisible = false;
      this.copyConfirmLoading = false;
    },
    async handleCopyRuleLabel() {
      this.$refs.copyRuleLabelRef.validate(async (valid) => {
        if (!valid) return;
        try {
          this.copyConfirmLoading = true;
          const payload = {
            rule_label_id: this.copyForm.rule_label_id,
            rule_name: this.copyForm.rule_name,
            rule_name_en: this.copyForm.rule_name_en,
          };
          const { data: res } = await tagManagementService.copyRuleLabel(this, { data: payload });
          if (res.code === '200' || res.code === 200) {
            this.$message.success(res.message || this.$t('message.DataSetTagManagement.copyRuleLabelSuccess'), 2);
            this.copyVisible = false;
            // 刷新列表
            this.getTagsByLevel(this.selectedKey);
            this.getSubmitRecordList();
          } else {
            this.$message.error(res.message || this.$t('message.DataSetTagManagement.copyRuleLabelFail'), 2);
          }
        } catch (e) {
          console.log(e);
          this.$message.error(this.$t('message.DataSetTagManagement.copyRuleLabelFail'), 2);
        } finally {
          this.copyConfirmLoading = false;
        }
      });
    },
    // 根据 dim_level_parent 在 treeData 中补全层级路径，返回 [rootKey, ..., parentKey]
    getLevelPathByParentKey(parentKey) {
      // 保持与 treeData 中 key 的原始类型一致（不要强转数字）
      const targetKey = parentKey;
      const path = [];
      const dfs = (nodes, trail) => {
        if (!Array.isArray(nodes)) return false;
        for (let i = 0; i < nodes.length; i++) {
          const node = nodes[i];
          const currentKey = node.key;
          const nextTrail = trail.concat([currentKey]);
          if (currentKey === targetKey || String(currentKey) === String(targetKey)) {
            path.splice(0, path.length, ...nextTrail);
            return true;
          }
          if (node.children && node.children.length) {
            if (dfs(node.children, nextTrail)) return true;
          }
        }
        return false;
      };
      dfs(this.treeData, []);
      return path.length ? path : (this.selectedKey ? [this.selectedKey] : []);
    },
    openAddModal() {
      this.isEdit = false;
      this.addEditVisible = true;
      const defaultPath = this.selectedKey ? this.getLevelPathByParentKey(this.selectedKey) : [];
      this.tagForm = {
        id: undefined,
        fieldName: "",
        nameCn: "",
        nameEn: "",
        levelPath: defaultPath,
        tagType: undefined,
        useType: "",
      };
      this.$nextTick(() => {
        if (this.$refs.tagFormRef) this.$refs.tagFormRef.clearValidate();
      });
    },
    openEditModal(record) {
      // 如果 dim_type 为 'rule'，跳转到 AddTag 页面
      if (record.dim_type === 'rule') {
        this.$router.push({
          name: "AddTag",
          params: record
        });
        return;
      }

      this.isEdit = true;
      this.addEditVisible = true;
      const parentKey = (typeof record.dim_level_parent !== 'undefined' && record.dim_level_parent !== null && record.dim_level_parent !== '')
        ? record.dim_level_parent
        : (this.selectedKey || undefined);
      const levelPath = parentKey ? this.getLevelPathByParentKey(parentKey) : [];
      this.tagForm = {
        id: record.id,
        fieldName: record.dim_code || "",
        nameCn: record.dim_name_cn || "",
        nameEn: record.dim_name_en || "",
        levelPath: levelPath,
        tagType: record.dim_type || undefined,
        useType: record.use_type || "",
      };
      this.$nextTick(() => {
        if (this.$refs.tagFormRef) this.$refs.tagFormRef.clearValidate();
      });
    },
    openAddRuleTag() {
      this.$router.push({
        name: "AddTag",
        params: {}
      });
    },
    closeAddEditModal() {
      this.addEditVisible = false;
      this.confirmLoading = false;
    },
    submitTagForm() {
      this.$refs.tagFormRef.validate(async (valid) => {
        if (!valid) return;
        try {
          this.confirmLoading = true;
          if (this.isEdit) {
            // 调用更新标签接口
            const payload = {
              Id: this.tagForm.id,
              LabelDimCode: this.tagForm.fieldName,
              LabelDimName: this.tagForm.nameCn,
              LabelDimType: this.tagForm.tagType,
              LabelDimNameEN: this.tagForm.nameEn,
              LabelDimParent: Array.isArray(this.tagForm.levelPath) && this.tagForm.levelPath.length
                ? parseInt(this.tagForm.levelPath[this.tagForm.levelPath.length - 1])
                : 0,
              UseType: this.tagForm.useType || '',
              UserName: localStorage.getItem("userName") || "",
            };
            const { data: res } = await tagManagementService.updateLabel(this, { data: payload });
            if (res.code === "200") {
              this.$message.success(this.$t('message.DataSetTagManagement.updateSuccess'), 2);
            } else {
              this.$message.error(res.message || this.$t('message.DataSetTagManagement.updateFail'), 2);
              return;
            }
          } else {
            // 调用新增标签接口
            const payload = {
              LabelDimCode: this.tagForm.fieldName,
              LabelDimName: this.tagForm.nameCn,
              LabelDimType: this.tagForm.tagType,
              LabelDimNameEN: this.tagForm.nameEn,
              LabelDimParent: Array.isArray(this.tagForm.levelPath) && this.tagForm.levelPath.length
                ? parseInt(this.tagForm.levelPath[this.tagForm.levelPath.length - 1])
                : 0,
              UseType: this.tagForm.useType || '',
              UserName: localStorage.getItem("userName") || "",
            };
            const { data: res } = await tagManagementService.createLabel(this, { data: payload });
            if (res.code === "200") {
              this.$message.success(this.$t('message.DataSetTagManagement.createSuccess'), 2);
            } else {
              this.$message.error(res.message || this.$t('message.DataSetTagManagement.createFail'), 2);
              return;
            }
          }
          this.addEditVisible = false;
          // 新增/编辑后刷新当前列表
          this.getTagsByLevel(this.selectedKey);
          this.getSubmitRecordList();
        } catch (e) {
          console.log(e);
          this.$message.error(this.$t('message.DataSetTagManagement.operateFail'), 2);
        } finally {
          this.confirmLoading = false;
        }
      });
    },
    searchData() {
      if (this.getDataType == "byLevel") {
        this.getTagsByLevel(this.selectedKey);
        this.getSubmitRecordList();
      } else {
        this.tagSearch();
      }
    },
    cannotBeSpaces(rule, value, callback) {
      if (value.trim().length == 0) {
        callback("输入内容不能全为空格！");
      } else {
        callback();
      }
    },
    getTagTreeMenu() {
      try {
        this.spinningTreeMenu = true;
        let body = {
          tenantId: localStorage.getItem("tenantId"),
        };
        tagManagementService
          .getFitlerMyTagTree(this, { params: body })
          .then(
            function (response) {
              let res = response.data;
              if (res.code == "200") {
                this.spinningTreeMenu = false;
                if (res.data.length) {
                  //res.data.forEach((item) => {
                  //  if (item.children) {
                  //    item.children.forEach((childItem) => {
                  //      if (childItem.children) {
                  //        childItem.children.forEach((leaf) => {
                  //          leaf.isLeaf = true;
                  //        });
                  //      }
                  //    });
                  //  }
                  //});
                  this.treeData = res.data || [];

                  let defaultKey = this.treeData[0].children[0].children[0].key;
                  //this.selectedKey = defaultKey;
                  //this.defaultSelectedKeys.push(defaultKey);
                  //this.defaultExpandedKeys.push(defaultKey);
                  this.getTagsByLevel(this.selectedKey);
                  this.getSubmitRecordList();
                }
              } else {
                if (res.code !== "400") {
                  this.$message.error(res.message);
                }
              }
            }.bind(this)
          )
          .catch((response) => {
            console.log(response);
          });
      } catch (error) {
        console.log(error);
        this.spinningTreeMenu = false;
      }
    },
    onSelect(selectedKeys, info) {
      // console.log(selectedKeys, info);
      let selectedKey = selectedKeys[0];
        this.selectedKey = selectedKey;
        // 如果当前打开的是提交记录，则刷新提交记录
        this.getTagsByLevel(selectedKey);
        this.getSubmitRecordList();
    },
    getTagsByNameList(body) {
      this.loading = true;
      // this.defaultSelectedKeys = []
      tagManagementService
        .getTagsByName(this, { params: body })
        .then(
          function (response) {
            let res = response.data;
            if (res.code == "200") {
              this.tag_level_data = res.data;
              this.loading = false;
              this.totalCount = res.totalCount;
            } else {
              this.tag_level_data = [];
              this.totalCount = 0;
              this.$message.error(res.message);
            }
          }.bind(this)
        )
        .catch((response) => {
          console.log(response);
        })
        .finally(() => {
          this.loading = false;
        });
    },
    getTagsByLevel(selectedKey) {
      try {
        this.getDataType = "byLevel";
        this.loading = true;
        let body = {
          levelid: selectedKey,
          ...this.$refs.myPaginationRef.pagination,
        };
        tagManagementService
          .getTagsByLevel(this, { params: body })
          .then(
            function (response) {
              let res = response.data;
              if (res.code == "200") {
                this.tag_level_data1 = res.data;
                this.tag_level_data = res.data;
                this.loading = false;
                this.totalCount = res.totalCount;
              } else {
                this.tag_level_data = [];
                this.totalCount = 0;
                this.$message.error(res.message);
              }
            }.bind(this)
          )
          .catch((response) => {
            console.log(response);
          });
      } catch (error) {
        console.log(error);
        this.loading = false;
      }
    },
    onTreeChange() {
      this.$forceUpdate();
    },
    getSubmitRecordList() {
      this.spinning = true;
      const pagination =
        this.$refs.myPaginationResRef &&
        this.$refs.myPaginationResRef.pagination
          ? this.$refs.myPaginationResRef.pagination
          : { current: 1, pageSize: 10 };
      var data = {
        tagId: this.selectedKey,
        ...pagination,
      };
      tagAuthorityManagementService
        .getSubmitRecordList(this, { params: data })
        .then(
          function (resp) {
            var res = resp.data;

            if (res.code == "200") {
              this.tagAuthLogs = res.data || [];
              this.resTotalCount = res.totalCount;
              setTimeout(() => {
                this.spinning = false;
              }, 700);
            } else {
              this.spinning = false;
            }
          }.bind(this)
        )
        .catch((reason) => {
          console.log(reason);
        });
    },
    changEnable(record, index) {
      var that = this;
      if (record.status == 1 ? true : false) {
        that.$confirm({
          title: this.$t("message.DataSetTagManagement.popupTitle4"),
          okText: this.$t("message.DataSetTagManagement.popupTitle6"),
          okType: "primary",
          cancelText: this.$t("message.commonUsage.cancel"),
          onOk() {
            return new Promise((resolve, reject) => {
              that.tag_level_data[index].status = 0;
              that.tag_level_data[index].use = false;
              that.updTag(record, 0, resolve);
            });
          },
          onCancel() {
            console.log("Cancel");
            //that.tag_level_data[index].status = 1;
          },
        });
      } else {
        that.$confirm({
          title: this.$t("message.DataSetTagManagement.popupTitle1"),
          okText: this.$t("message.DataSetTagManagement.popupTitle3"),
          okType: "primary",
          cancelText: this.$t("message.commonUsage.cancel"),
          onOk() {
            return new Promise((resolve, reject) => {
              that.tag_level_data[index].status = 1;
              that.tag_level_data[index].use = true;
              that.updTag(record, 1, resolve);
            });
          },
          onCancel() {
            console.log("Cancel");
            //that.tag_level_data[index].status = 0;
          },
        });
      }
    },
    // 禁用/启用按钮操作
    async updTag(record, status, resolve = () => {}) {
      this.spinning = true;
      var selectedTagIdList = [];
      let body = {
        tag_id: record.dim_code,
        status: status,
      };
      const { data: res } = await tagManagementService.updTag(this, {
        data: body,
      });
      if (res.code == "200") {
        var that = this;
        selectedTagIdList.push(parseInt(record.id));
        let params = {
          idList: selectedTagIdList,
          status: status,
        };
        let body2 = {
          audit_param: JSON.stringify(params),
        };

        that.$message.success(res.message, 3);
        that.getTagsByLevel(this.selectedKey);
        that.getSubmitRecordList();
        that.spinning = false;
        resolve();
      } else {
        this.$message.error(res.message, 3);
        this.spinning = false;
      }
    },
    tableSearchInput(value) {
      this.tree_input = value;
    },
    changeTableSearchFilter(value) {
      let selectArr = value;
      if (value.length > 0) {
        let arrList = [];
        selectArr.forEach((item) => {
          this.tag_level_data1.forEach((itemList) => {
            if (
              item.toString().toLowerCase() ==
              itemList.dim_code.toString().toLowerCase()
            ) {
              arrList.push(itemList);
            }
          });
        });
        this.tag_level_data = arrList;
      } else {
        this.tag_level_data = this.tag_level_data1;
      }
    },
    tableSearchFilter(tag_level) {
      if (this.tagIdInputValue == "") {
        return true;
      } else {
        return tag_level.dim_code
          .toString()
          .toLowerCase()
          .includes(this.tagIdInputValue.toLowerCase());
      }
    },
    tagNameSearchFilter(tag_level) {
      if (this.tagCNSearchInput == "") {
        return true;
      } else {
        return tag_level.dim_name_cn
          .toString()
          .toLowerCase()
          .includes(this.tagCNSearchInput.toLowerCase());
      }
    },
    string2Date(str) {
      return new Date(str);
    },
    showTime(value) {
      if (
        typeof value == "undefined" ||
        value == null ||
        value == "-" ||
        value == "" ||
        value.length < 1
      ) {
        return "-";
      }
      return utils.formatDate(new Date(value), "yyyy-MM-dd hh:mm:ss");
    },
    showValue(value) {
      if (
        typeof value == "undefined" ||
        value == null ||
        value == "-" ||
        value == "" ||
        value.length < 1
      ) {
        return "-";
      }
      return value;
    },
    changeTagAuthPage(key) {
      this.tagAuthShowWhich = key;
    },
    tagSearch() {
      this.getDataType = "byName";

      let body = {
        code: this.$refs.tagIdInputValue.$data.stateValue,
        name: this.$refs.tagCNSearchInput.$data.stateValue,
        ...this.$refs.myPaginationRef.pagination,
      };
      this.getTagsByNameList(body);
    },
    // 文件操作相关方法
    handleImport() {
      this.importVisible = true;
      this.fileList = [];
      this.uploadFile_ = null;
    },
    handleImportCancel() {
      this.importVisible = false;
      this.fileList = [];
      this.uploadFile_ = null;
    },
    beforeUpload(file) {
      const isValidType =
        file.type === 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' ||
        file.type === 'application/vnd.ms-excel' ||
        file.type === 'text/csv' ||
        file.name.endsWith('.xlsx') ||
        file.name.endsWith('.xls') ||
        file.name.endsWith('.csv');

      if (!isValidType) {
        this.$message.error(this.$t('message.commonUsage.uploadExcelOrCsvOnly'));
        return false;
      }

      const isLt10M = file.size / 1024 / 1024 < 10;
      if (!isLt10M) {
        this.$message.error(this.$t('message.commonUsage.fileSizeLimit'));
        return false;
      }

      this.uploadFile_ = file;
      this.fileList = [file];
      return false;
    },
    removeFile() {
      this.fileList = [];
      this.uploadFile_ = null;
    },
    async handleImportSubmit() {
      if (!this.uploadFile_) {
        this.$message.warning(this.$t('message.commonUsage.pleaseSelectFile'));
        return;
      }

      this.importLoading = true;
      try {
        const { data: res } = await tagManagementService.importLabels(this, {
          data: { file: this.uploadFile_ }
        });

        if (res.code === "200" || res.code === 200) {
          this.$message.success(res.message || this.$t('message.commonUsage.uploadSuccess'));
          this.importVisible = false;
          this.fileList = [];
          this.uploadFile_ = null;
          // 刷新列表
          this.getTagsByLevel(this.selectedKey);
          this.getSubmitRecordList();
        } else {
          this.$message.error(res.message || this.$t('message.commonUsage.uploadFail'));
        }
      } catch (error) {
        console.error("导入失败:", error);
        this.$message.error(this.$t('message.commonUsage.uploadFail'));
      } finally {
        this.importLoading = false;
      }
    },
    async handleDownloadTemplate() {
      try {
        const { data: res } = await tagManagementService.downloadImportTemplate(this, {});

        // 创建下载链接
        const blob = new Blob([res], {
          type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        });
        const url = window.URL.createObjectURL(blob);
        const link = document.createElement('a');
        link.href = url;
        link.download = this.$t('message.DataSetTagManagement.importTemplateFileName') || '标签导入模板.xlsx';
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
        window.URL.revokeObjectURL(url);

        this.$message.success(this.$t('message.commonUsage.downloadSuccess'));
      } catch (error) {
        console.error("下载模板失败:", error);
        this.$message.error(this.$t('message.commonUsage.downloadFail'));
      }
    },
  },
};
</script>
<style scoped lang="less">
.right ::v-deep .ant-table-tbody tr {
  height: 90px !important;
}
</style>
