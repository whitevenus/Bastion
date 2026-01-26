<template>
  <a-modal :title="$t('message.txtManagement.createPush')" :visible="visible" :confirm-loading="confirmLoading"
    @cancel="visible = false" :afterClose="afterClose" :footer="null" width="1000px">
    <div class="modal-body">
      <div class="modal-body-left">
        <a-tabs v-model="tabKey" style="overflow:unset" :animated="false">
          <a-tab-pane :key="contentChannel.getValueByLabel('提醒')" :tab="$t('message.txtManagement.sms')">
            <sms-and-app-push-temp channel="提醒" ref="smsAndAppPushTempRef" v-if="visible"></sms-and-app-push-temp>
          </a-tab-pane>
          <a-tab-pane :key="contentChannel.getValueByLabel('邮件')" :tab="$t('message.txtManagement.email')">
            <email-push-temp channel="邮件" ref="emailPushTempRef" v-if="visible"></email-push-temp>
          </a-tab-pane>
          <a-tab-pane :key="contentChannel.getValueByLabel('塞券')" :tab="$t('message.txtManagement.miniProgram')">
            <mini-program-push-temp channel="塞券" ref="miniProgramPushTempRef" v-if="visible"></mini-program-push-temp>
          </a-tab-pane>
          <a-tab-pane :key="contentChannel.getValueByLabel('企业微信1v1')" :tab="$t('message.txtManagement.qwOne')">
            <qw-one-push-temp channel="企业微信1v1" ref="qwOnePushTempRef" v-if="visible"></qw-one-push-temp>
          </a-tab-pane>
          <a-tab-pane :key="contentChannel.getValueByLabel('订阅号消息')"
            :tab="$t('message.txtManagement.subscriptionMessages')">
            <ssb-message-push-temp channel="订阅号消息" ref="ssbMessagePushTempRef" v-if="visible"></ssb-message-push-temp>
          </a-tab-pane>
          <a-tab-pane :key="contentChannel.getValueByLabel('公众号消息')" :tab="$t('message.txtManagement.officialAccountMessages')">
            <official-account-message-push-temp channel="公众号消息" ref="officialAccountMessagePushTempRef" v-if="visible"></official-account-message-push-temp>
          </a-tab-pane>
        </a-tabs>
      </div>
      <div class="modal-body-right">
        <a-divider type="vertical" style="float: left;height: 100%;margin-top:15px" />
        <div style="width: 100%;height:852px;position: relative">
          <preview-box :previewItem="previewItem" :hasMask="false"></preview-box>
        </div>
      </div>
    </div>
    <a-divider></a-divider>
    <div class="modal-footer">
      <a-button :size="$globalSize" @click="submit()" :loading="loading">{{ $t('message.commonUsage.save')
        }}</a-button>
      <!-- <a-button  :size="$globalSize"  type="primary" @click="submit(1)" v-if="tabKey === '2'">保存并审核</a-button> -->
    </div>
  </a-modal>
</template>
<script>
import utils from "@/utils";
import SmsAndAppPushTemp from "@/views/material/components/SmsAndAppPushTemp";
import SsbMessagePushTemp from "@/views/material/components/SsbMessagePushTemp";
import OfficialAccountMessagePushTemp from "@/views/material/components/OfficialAccountMessagePushTemp";
import QwImagePushTemp from "@/views/material/components/qwImagePushTemp";
import QwOnePushTemp from "@/views/material/components/qwOnePushTemp";
import EmailPushTemp from "@/views/material/components/EmailPushTemp";
import MiniProgramPushTemp from "@/views/material/components/MiniProgramPushTemp";
import contentListService from "@/interface/pages/TxtManagement/contentListService";
import previewBox from "@/views/material/components/previewBox";
import EnterpriseWechatPushTemp from "@/views/material/components/EnterpriseWechatPushTemp";
import { contentChannel } from "../../../utils/constant";
import { convertToCamelCase } from "@/utils/formatUtils";
export default {
  name: "createPush",
  components: {
    SmsAndAppPushTemp,
    EmailPushTemp,
    EnterpriseWechatPushTemp,
    previewBox,
    QwImagePushTemp,
    QwOnePushTemp,
    MiniProgramPushTemp,
    SsbMessagePushTemp,
    OfficialAccountMessagePushTemp
  },
  props: {},
  provide() {
    return {
      changePreviewItem: this.changePreviewItem
    }
  },
  data() {
    return {
      contentChannel,
      visible: false,
      confirmLoading: false,
      labelCol: {
        span: localStorage.getItem('i18n').startsWith('zh') ? 4 : 7
      },
      wrapperCol: {
        span: localStorage.getItem('i18n').startsWith('zh') ? 18 : 17
      },
      tabKey: '2',
      previewItem: {},
      loading: false
    };
  },
  mounted() {
    utils.languageChange(this, { labelCol: 8, wrapperCol: 16 }, { labelCol: 6, wrapperCol: 16 })
  },
  computed: {},
  watch: {},
  methods: {
    changePreviewItem(obj) {
      this.previewItem = { ...obj }
    },
    showModal() {
      this.tabKey = contentChannel.getValueByLabel('提醒')
      this.visible = true;
    },

    async submit() {
      this.loading = true
      let ref = this.$refs.smsAndAppPushTempRef
      switch (this.tabKey) {
        case contentChannel.getValueByLabel('提醒'):
          ref = this.$refs.smsAndAppPushTempRef
          break;
        case contentChannel.getValueByLabel('邮件'):
          ref = this.$refs.emailPushTempRef
          break;
        case contentChannel.getValueByLabel('塞券'):
          ref = this.$refs.miniProgramPushTempRef
          break;
        case contentChannel.getValueByLabel('企业微信1v1'):
          ref = this.$refs.qwOnePushTempRef
          break;
        case contentChannel.getValueByLabel('订阅号消息'):
          ref = this.$refs.ssbMessagePushTempRef
          break;
        case contentChannel.getValueByLabel('公众号消息'):
          ref = this.$refs.officialAccountMessagePushTempRef
          break;
        default:
          break;
      }
      let formData = {}
      try {
        formData = await ref.formValidate();
        if (!formData) {
          this.loading = false;
          return;
        }
        // ...
      } catch (error) {
        console.error('表单验证出错:', error);
        this.loading = false;
        return;
      }
      let data = {}
      for (const key in formData) {
        const camelCaseKey = convertToCamelCase(key);
        data[camelCaseKey] = formData[key];
      }
      data.loginId = localStorage.getItem('userId')
      data.channelId = this.tabKey
      const { data: res } = await contentListService.addContent(this, { data })
      try {
        if (res.code === '200') {
          this.$message.success(res.message)
          this.$emit('refresh')
          this.visible = false
        } else {
          this.$message.error(res.message)
        }
        this.loading = false
      } catch (e) {
        console.log(e)
        this.loading = false
      }
    },
    afterClose() {
    },
  },
};
</script>

<style scoped lang="less">
.modal-body {
  display: flex;
  width: 100%;

  .modal-body-left {
    max-width: 530px;
    flex: 1;
  }

  .modal-body-right {
    width: 450px;
    flex-shrink: 0;
    margin-top: 39px;
    border-top: 1px solid #e8e8e8;
  }

  /deep/ .ant-tabs-nav .ant-tabs-tab {
    padding: 10px;
  }
}

.modal-footer {
  display: flex;
  justify-content: flex-end;
  grid-gap: 10px;
}
</style>
