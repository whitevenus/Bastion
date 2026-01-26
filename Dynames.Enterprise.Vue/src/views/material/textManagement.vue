<template>
  <div>
    <a-page-header style="width: 105%;margin-left: -20px" title="">
      <template slot="tags">
        <a-breadcrumb>
          <a-breadcrumb-item href="">
            <a-icon type="rocket" />
            <span>{{ $t('message.txtManagement.title1') }}</span>
          </a-breadcrumb-item>
          <a-breadcrumb-item href="">
            <a-icon type="book" />
            <span>{{ $t('message.txtManagement.title2') }}</span>
          </a-breadcrumb-item>
        </a-breadcrumb>
      </template>
    </a-page-header>
    <div class="page-title" style="margin-bottom: 20px;">{{ $t('message.txtManagement.title2') }}</div>
    <a-card>

      <div style="display: flex;justify-content: space-between">
        <a-form-model layout="inline" :model="searchForm">
          <a-form-model-item :label="$t('message.txtManagement.tableTitle2')">
            <a-input :size="$globalSize" :placeholder="$t('message.txtManagement.tableTitle2')"
              v-model="searchForm.contentName" />
          </a-form-model-item>

          <a-form-model-item>
            <a-button :size="$globalSize" type="primary" :disabled="tableLoading" @click="getContentList">{{
              $t('message.commonUsage.search')
              }}</a-button>
          </a-form-model-item>
        </a-form-model>
      </div>

    </a-card>
    <div>
      <a-divider type="horizontal" style="width: 20px" />
    </div>
    <div class="table">
      <a-card>
        <a-tabs v-model="searchForm.channelId" @change="getContentList" :animated="false">
          <a-tab-pane v-for="item in contentChannel.filterContentChannel(['9'], 'exclude')" :key="item.value"
            :tab="item.label"></a-tab-pane>
          <a-button slot="tabBarExtraContent" :size="$globalSize" type="primary" icon="plus-circle" @click="newContent">
            {{ $t('message.txtManagement.createPush') }}
          </a-button>
        </a-tabs>
        <a-table class="components-table-demo-nested" :columns="tableColumns" style="margin-top: 35px" rowKey="id"
          :data-source="tables" :pagination="false" :loading="tableLoading" :scroll="{ x: 1500 }"
          :customHeaderCell="{ backgroundColor: '#fbbe00' }">
          <template slot="content" slot-scope="text, record, index">
            <my-button type="primary" style="width: 96px;" @click="showInfoDialog(text, record, index)">{{
              $t('message.commonUsage.preview') }}
              >
            </my-button>
          </template>
          <template slot="created_at" slot-scope="text, record">
            <span>{{ convertToDefaultTimezone(showTime(record.created_at)) }}</span>
          </template>

          <template slot="template_status" slot-scope="text, record">
            <span v-if="record.template_status === 0">{{ $t('message.txtManagement.pendingApproval') }}</span>
            <span v-else-if="record.template_status === 1">{{ $t('message.txtManagement.underApproval') }}</span>
            <span v-else-if="record.template_status === 2">{{ $t('message.txtManagement.approvalSuccess') }}</span>
            <span v-else>-</span>
          </template>

          <template slot="action" slot-scope="text, record">
            <my-button type="primary" shape="circle" class="edit-btn-icon" style="margin-right: 10px;"
              @click="upContentChange(record)" />
            <a-button type="primary" class="delete-btn-icon" shape="circle" @click="deleteContent(text, record)" />
          </template>
        </a-table>
        <my-pagination ref="maPaginationRef" @change="getContentList" :total="totalCount"></my-pagination>
      </a-card>
    </div>

    <preview-box v-if="previewVisible" @cancel="previewVisible = false" :previewItem="previewItem"></preview-box>
    <a-modal :visible="showReason" title="审核详情" centered :width="800" @ok="showReason = false" :closeIcon="null"
      :maskClosable="true" @cancel="showReason = false" class="reason_box">
      <a-table :columns="auditDetailCol" :data-source="auditDetailData">
        <template slot="refuse_reason" slot-scope="text">
          {{ (!text || text === 'null') ? '-' : text }}
        </template>
        <template slot="review_status" slot-scope="text">
          <a-tag color="green" v-if="text === 1">
            <a-icon type="check-circle" />
            成功
          </a-tag>
          <a-tag color="red" v-else>
            <a-icon type="close-circle" />
            失败
          </a-tag>
        </template>
        <template slot="cover_url" slot-scope="text,record">
          <div style="display:flex;justify-content: space-around;align-items: center">
            <div style="width: 20px;height: 20px;display:flex;justify-content: space-around;align-items: center">
              <img :src="text" alt="" style="max-width: 100%;max-height: 100%;">
            </div>
            <div>{{ record.sms_name }}</div>
          </div>
        </template>
      </a-table>
    </a-modal>
    <!-- 文案标签 -->
    <a-modal :visible="copyLabelVisible" :title="$t('message.txtManagement.lableTitle')" :width="1180" :footer="null"
      :maskClosable="false" @cancel="copyLabelVisible = false" :destroyOnClose="true">
      <copy-label />
    </a-modal>
    <!--    编辑-->
    <a-modal :visible="editVisible" :title="$t('message.txtManagement.AddFormTitle17')" :width="800"
      @cancel="cancelEdit" @ok="updateTmp" :confirmLoading="confirmLoading">
      <sms-and-app-push-temp :channel="currentChannel" ref="smsAndAppPushTempRef"
        v-if="currentChannel === '提醒'"></sms-and-app-push-temp>
      <wechatoa-push-temp ref="wechatOAPushTempRef" :channel="currentChannel"
        v-if="currentChannel === 'WechatOA'"></wechatoa-push-temp>
      <email-push-temp ref="emailPushTempRef" :channel="currentChannel"
        v-if="currentChannel === '邮件'"></email-push-temp>
      <enterprise-wechat-push-temp :channel="currentChannel" ref="enterpriseWechatPushTempRef"
        v-if="currentChannel === '企业微信'"></enterprise-wechat-push-temp>
      <mini-program-push-temp :channel="currentChannel" v-if="currentChannel === '塞券'"
        ref="miniProgramPushTempRef"></mini-program-push-temp>
      <qw-one-push-temp :channel="currentChannel" v-if="currentChannel === '企业微信1v1'"
        ref="qwOnePushTempRef"></qw-one-push-temp>
      <ssb-message-push-temp :channel="currentChannel" v-if="currentChannel === '订阅号消息'"
        ref="ssbMessagePushTempRef"></ssb-message-push-temp>
      <official-account-message-push-temp :channel="currentChannel" v-if="currentChannel === '公众号消息'"
        ref="officialAccountMessagePushTempRef"></official-account-message-push-temp>
    </a-modal>

    <!--    审核-->
    <a-modal :visible="auditVisible" title="文案审核" @cancel="auditVisible = false" @ok="auditTmp">
      <a-form-model :model="auditForm" :label-col="labelCol" :wrapper-col="wrapperCol">
        <a-form-model-item label="文案选择">
          <a-select :size="$globalSize" mode="multiple" placeholder="请选择" v-model="auditForm.ids" allowClear
            :maxTagCount="5">
            <a-select-option v-for="i in textList" :key="i.id">
              {{ i.content_name }}
            </a-select-option>
          </a-select>
        </a-form-model-item>
        <a-form-model-item label="供应商选择">
          <a-select :size="$globalSize" mode="multiple" placeholder="请选择" v-model="auditForm.sms_ids" allowClear
            :maxTagCount="5">
            <a-select-option v-for="i in supplierList" :key="i.sms_id">
              {{ i.sms_name }}
            </a-select-option>
          </a-select>
        </a-form-model-item>
      </a-form-model>
    </a-modal>
    <create-push ref="createPushRef" @refresh="getContentList"></create-push>
  </div>

</template>

<script>
import copyLabel from './components/copyLabel.vue'
import textLibrarySelectModal from "@/views/material/components/textLibrarySelectModal";
import contentListService from "@/interface/pages/TxtManagement/contentListService";
import MyPagination from "@/components/MyPagination";
import MyButton from "@/components/MyButton/index";
import ContentLabel from "@/interface/pages/TxtManagement/contentLabel";
import createPush from "@/views/material/components/createPush";
import WechatoaPushTemp from "@/views/material/components/WechatoaPushTemp";
import previewBox from "@/views/material/components/previewBox";
import utils from "@/utils.js";
import EnterpriseWechatPushTemp from "@/views/material/components/EnterpriseWechatPushTemp";
import moment from "moment";
import { showTime } from '../../utils/common';
import { contentChannel } from '../../utils/constant';
import SmsAndAppPushTemp from "@/views/material/components/SmsAndAppPushTemp";
import SsbMessagePushTemp from "@/views/material/components/SsbMessagePushTemp";
import OfficialAccountMessagePushTemp from "@/views/material/components/OfficialAccountMessagePushTemp";
import QwImagePushTemp from "@/views/material/components/qwImagePushTemp";
import QwOnePushTemp from "@/views/material/components/qwOnePushTemp";
import EmailPushTemp from "@/views/material/components/EmailPushTemp";
import MiniProgramPushTemp from "@/views/material/components/MiniProgramPushTemp";
import { convertToCamelCase } from "@/utils/formatUtils";
export default {
  name: 'textManagement',
  props: {},
  components: {
    copyLabel,
    textLibrarySelectModal,
    MyPagination,
    MyButton,
    createPush,
    SmsAndAppPushTemp,
    WechatoaPushTemp,
    EnterpriseWechatPushTemp,
    previewBox,
    EmailPushTemp,
    SsbMessagePushTemp,
    QwImagePushTemp,
    QwOnePushTemp,
    MiniProgramPushTemp,
    OfficialAccountMessagePushTemp,
  },
  data() {
    return {
      labelCol: {
        span: localStorage.getItem('i18n').startsWith('zh') ? 6 : 7
      },
      wrapperCol: {
        span: localStorage.getItem('i18n').startsWith('zh') ? 18 : 17
      },
      tableLoading: false,
      search_value: '',
      searchForm: {
        contentName: undefined,
        channelId: contentChannel.getValueByLabel('提醒'),
      },
      auditForm: {},
      supplierList: [],
      textList: [],
      copyLabelVisible: false,
      showReason: false,
      previewVisible: false,
      editVisible: false,
      auditVisible: false,
      currentChannel: '',
      auditDetailCol: [
        {
          dataIndex: "cover_url",
          key: "cover_url",
          title: '供应商',
          align: "center",
          width: 100,
          scopedSlots: { customRender: "cover_url" }
        },
        {
          dataIndex: "sign_name",
          key: "sign_name",
          title: '签名',
          align: "center",
        },
        {
          dataIndex: "review_status",
          key: "review_status",
          title: '状态',
          align: "center",
          scopedSlots: { customRender: "review_status" }
        },
        {
          dataIndex: "refuse_reason",
          key: "refuse_reason",
          title: '原因',
          align: "center",
          scopedSlots: { customRender: "refuse_reason" }

        },
        {
          dataIndex: "update_time",
          key: "update_time",
          title: '状态更新时间',
          align: "center"
        },
      ],
      auditDetailData: [],
      tables: [],
      totalCount: 0,
      currentItem: null,
      previewItem: {},
      contentChannel,
      confirmLoading: false,
    }
  },
  mounted() {
    utils.languageChange(this, { labelCol: 8, wrapperCol: 16 }, { labelCol: 6, wrapperCol: 16 })
  },
  provide() {
    return {
      parent: this,
    }
  },
  methods: {
    showTime,
    onSearch() {
    },

    cancelEdit() {
      this.resetForm()
      this.editVisible = false
    },
    resetForm() {
      this.$refs.smsAndAppPushTempRef && this.$refs.smsAndAppPushTempRef.$refs.ruleForm.resetFields()
      this.$refs.wechatOAPushTempRef && this.$refs.wechatOAPushTempRef.$refs.ruleForm.resetFields()
      this.$refs.miniProgramPushTempRef && this.$refs.miniProgramPushTempRef.$refs.ruleForm.resetFields()
      this.$refs.qwOnePushTempRef && this.$refs.qwOnePushTempRef.$refs.ruleForm.resetFields()
      this.$refs.ssbMessagePushTempRef && this.$refs.ssbMessagePushTempRef.$refs.ruleForm.resetFields()
      this.$refs.officialAccountMessagePushTempRef && this.$refs.officialAccountMessagePushTempRef.$refs.ruleForm.resetFields()
      this.currentItem = null
      this.currentChannel = null
    },
    newContent() {
      // this.content_tag_ids = []
      this.$refs.createPushRef.showModal()
    },
    async showInfoDialog(text, record, index) {
      const { data: res } = await contentListService.getContentById(this, { params: { contentId: record.content_id, channelId: this.searchForm.channelId } })
      if (res.code === '200') {
        const arr = []

        // if (res.data.channel_id === '企业微信') {
        //   res.data.attachments.forEach((i, index) => {
        //     arr.push({ ...i, showDelete: false, id: moment().valueOf() + index })
        //   })
        // }
        console.log(res.data)
        const obj = {
          type: this.contentChannel.getLabelByValue(this.searchForm.channelId),
          // type:'SMS',
          detail: res.data.content,
          app_push_title: record.app_push_title,
          attachments: [...arr],
        }
        if (this.contentChannel.getLabelByValue(this.searchForm.channelId) === '企业微信1v1') {
          obj.ossUrl = res.data.imgurl
        }
        if (this.contentChannel.getLabelByValue(this.searchForm.channelId) === '公众号消息') {
          obj.detail = res.data.content_value
        }
        this.previewItem = obj
        this.$nextTick(() => {
          this.previewVisible = true
        })
      } else {
        this.$message.error(res.message)
      }
    },
    showFailure(record) {
      this.failureReason = record.refuse_reason
      this.auditDetailData = record.review_detail
      this.showReason = true
    },
    async upContentChange(record) {
      const { data: res } = await contentListService.getContentById(this, { params: { contentId: record.content_id, channelId: this.searchForm.channelId } });
      if (res.code === '200') {
        this.currentItem = res.data
        this.currentChannel = this.contentChannel.getLabelByValue(this.searchForm.channelId)
        // this.currentChannel = 'SMS'
        this.editVisible = true
      } else {
        this.$message.error(res.message)
      }

    },
    async auditTmp() {
      const data = {
        ...this.auditForm,
        ids: this.auditForm.ids.map(String)
      }
      const { data: res } = await contentListService.submitReviews(this, { data })
      try {
        if (res.code === '200') {
          this.$message.success('已提交审核')
          this.getContentList()
          this.auditVisible = false
        } else {
          this.$message.error(res.message)
        }
      } catch (e) {
        console.log(e)
      }
    },
    async updateTmp() {
      this.confirmLoading = true
      let ref
      let content_channel_id = this.searchForm.channelId
      switch (this.currentChannel) {
        case '提醒':
          ref = this.$refs.smsAndAppPushTempRef
          break;
        case '邮件':
          ref = this.$refs.emailPushTempRef
          break;
        case '塞券':
          ref = this.$refs.miniProgramPushTempRef
          break;
        case '企业微信1v1':
          ref = this.$refs.qwOnePushTempRef
          break;
        case '订阅号消息':
          ref = this.$refs.ssbMessagePushTempRef
          break;
        case '公众号消息':
          ref = this.$refs.officialAccountMessagePushTempRef
          break;
        default:
          ref = this.$refs.smsAndAppPushTempRef
          break;
      }
      let formData = {};
      try {
        formData = await ref.formValidate();
        if (!formData) {
          this.confirmLoading = false;
          return;
        }
        // ...
      } catch (error) {
        console.error('表单验证出错:', error);
        this.confirmLoading = false;
        return;
      }
      let data = {
        contentId: this.currentItem.content_id,

      }
      for (const key in formData) {
        const camelCaseKey = convertToCamelCase(key);
        data[camelCaseKey] = formData[key];
      }
      data.loginId = localStorage.getItem('userId')
      data.channelId = contentChannel.getValueByLabel(this.currentChannel)
      let func = contentListService.updateContent
      const { data: res } = await func(this, { data })
      try {
        if (res.code === '200') {
          this.$message.success(res.message)
          this.getContentList()
          this.resetForm()
          this.editVisible = false
        } else {
          this.$message.error(res.message)
        }
        this.confirmLoading = false
      } catch (e) {
        console.log(e)
        this.confirmLoading = false

      }
    },
    deleteContent(text, record) {
      var id = record.content_id;
      var that = this;
      this.$confirm({
        title: this.$t('message.txtManagement.txtMgtMsg1'),
        content: this.$t('message.txtManagement.txtMgtMsg2'),
        okText: this.$t('message.txtManagement.lableTitle4'),
        okType: "primary",
        cancelText: this.$t('message.userManagement.addUserTitle1'),
        onOk() {
          return new Promise((resolve, reject) => {
            let body = {
              contentId: id,
              loginId: localStorage.getItem('userId'),
              channelId: that.searchForm.channelId
            };
            contentListService.delContent(that, { data: body })
              .then((response) => {
                let res = response.data;
                if (res.code == "200") {
                  that.getContentList();
                  resolve();
                  that.$message.success(that.$t('message.txtManagement.txtMgtMsg3'));
                } else {
                  that.$message.error(res.message);
                  reject();
                }
              })
              .catch((error) => {
                console.log(error, "删除失败！");
              }).finally(() => {
              });
          })

        },
        onCancel() {
          that.$message.warning(that.$t('message.txtManagement.txtMgtMsg4'));
        }
      });


    },
    syncText() {
    },
    async getContentList() {
      this.tableLoading = true
      const params = {
        ...this.searchForm,
        ...this.$refs.maPaginationRef.pagination
      }
      const { data: res } = await contentListService.getContentList(this, { params })
      try {
        if (res.code === '200') {
          this.tables = res.data || [];
          this.totalCount = res.totalCount || 0;
        } else {
          this.tables = [];
          this.totalCount = 0;
          if (res.code !== '400') {
            this.$message.error(res.message)
          }
        }
      } catch (e) {
        console.log(e)
      }
      this.tableLoading = false
    },
    getAllContentList() {
      this.textList = [];
      let name = { channel: 2 };
      console.log(name,'name2')
      contentListService
        .getAllContentList(this, { params: name })
        .then(
          function (response) {
            var res = response.data;
            if (res.code == "200") {
              this.textList = res.data;
            } else {
              this.$message.error(res.message);
            }
          }.bind(this)
        )
        .catch((reponse) => {
          console.log(reponse);
        });
    },
    async showAuditModal() {
      await this.getAllContentList()
      this.auditVisible = true
    }
  },
  watch: {
    'searchForm.channelId': {
      handler(newVal, oldVal) {
        // 当 channelId 发生变化时执行的操作
        console.log('channelId 发生变化:', oldVal, '->', newVal);
        // 可以在这里添加你需要的逻辑，比如重新获取数据
        this.getContentList();
      },
      immediate: false
    }
  },
  computed: {
    tableColumns() {
      const baseColumns = [
        {
          dataIndex: "content_id",
          key: "content_id",
          title: () => this.$t('message.txtManagement.tableTitle1'),
          align: "center"
        },
        {
          dataIndex: "content_name",
          key: "content_name",
          title: () => this.$t('message.txtManagement.tableTitle2'),
          align: 'center',
          width: 350
        },
        // {
        //   dataIndex: "channel_name",
        //   key: "channel_name",
        //   title: () => this.$t('message.txtManagement.tableTitle3'),
        //   align: 'center',
        // },
        {
          dataIndex: "content_detail",
          key: "content_detail",
          title: () => this.$t('message.txtManagement.tableTitle4'),
          align: 'center',
          scopedSlots: { customRender: "content" }
        },
        {
          dataIndex: "created_user_name",
          key: "created_user_name",
          title: () => this.$t('message.txtManagement.tableTitle5'),
          align: 'center',
        },
        {
          dataIndex: "created_at",
          key: "created_at",
          title: () => this.$t('message.txtManagement.tableTitle6'),
          align: 'center',
          scopedSlots: { customRender: "created_at" }
        }
      ];

      // 如果是"提醒"渠道，添加短信渠道相关列
      if (this.searchForm.channelId === this.contentChannel.getValueByLabel('提醒')) {
        baseColumns.push(
          {
            dataIndex: "template_code",
            key: "template_code",
            title: () => this.$t('message.txtManagement.smsChannelApprovalCode'),
            align: 'center',
            width: 150
          },
          {
            dataIndex: "template_status",
            key: "template_status",
            title: () => this.$t('message.txtManagement.smsChannelApprovalStatus'),
            align: 'center',
            width: 150,
            scopedSlots: { customRender: "template_status" }
          }
        );
      }

      // 添加操作列
      baseColumns.push({
        dataIndex: "action",
        key: "action",
        title: () => this.$t('message.txtManagement.tableTitle7'),
        align: 'center',
        width: 150,
        fixed: 'right',
        scopedSlots: { customRender: "action" }
      });

      return baseColumns;
    }
  }
}
</script>

<style scoped lang="less">
.statusBtn {
  background-color: #fff !important;
  width: 96px;
  height: 24px;
  line-height: 24px;
  display: flex;
  justify-content: center;
  align-items: center;
}

.commit_img {
  width: 16px;
  height: 16px;
  margin-right: 4px;
}
</style>