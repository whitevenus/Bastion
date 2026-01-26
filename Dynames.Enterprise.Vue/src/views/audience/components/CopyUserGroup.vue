<template>
  <div class="container">
    <a-modal
      :title="$t('message.userGroupList.copyUserGroup')"
      :visible="modalVisible"
      width="700px"
      :maskClosable="false"
      @ok="handleCopyAudience"
      @cancel="handleClosed"
      :confirmLoading="confirmLoading"
      destroyOnClose
    >
      <a-form-model
        ref="copyAudienceRef"
        :rules="copyAudienceRules"
        :model="formData"
        :label-col="labelCol"
        :wrapper-col="wrapperCol"
      >
        <a-form-model-item :label="$t('message.userGroupList.audienceName')" prop="segment_name">
          <a-input
            :size="$globalSize"
            v-model="formData.segment_name"
            :placeholder="$t('message.userGroupList.audienceName')"
          />
        </a-form-model-item>
        <a-form-model-item :label="handleConnectLang('strategyPushMgt.source', 'userGroupList.audienceName')">
          <span class="source-info">{{ formData.source_segment_name }}</span>
        </a-form-model-item>
        <a-form-model-item :label="handleConnectLang('strategyPushMgt.source', 'userGroupList.audienceID')">
          <span class="source-info">{{ formData.segment_id }}</span>
        </a-form-model-item>
      </a-form-model>
    </a-modal>
  </div>
</template>

<script>
/* eslint-disable vue/no-mutating-props */
import utils from '@/utils';
import userGroupListService from '@/interface/pages/UserGroup/userList';

export default {
  name: 'CopyAudience',
  components: {},
  props: {},
  data() {
    return {
      modalVisible: false,
      confirmLoading: false,
      formData: {
        segment_name: '',
        source_segment_name: '',
        segment_id: '',
      }
    };
  },
  computed: {
    isZh() {
      try {
        return (localStorage.getItem('i18n') || '').startsWith('zh');
      } catch (e) {
        return true;
      }
    },
    labelCol() {
      // Keep the same behavior but compute instead of mutating at runtime
      return { span: this.isZh ? 4 : 8 };
    },
    wrapperCol() {
      return { span: this.isZh ? 20 : 16 };
    },
    copyAudienceRules() {
      return {
        segment_name: [
          {
            required: true,
            message: () => this.handleConnectLang('commonUsage.pleaseEnter', 'userGroupList.audienceName'),
            trigger: 'blur'
          }
        ]
      };
    }
  },
  mounted() {
    // labelCol and wrapperCol are computed properties, they will automatically update based on isZh
    // No need to call languageChange as it tries to assign to computed properties
  },
  methods: {
    // ---- Prompt ------------------------------------------------------
    handleConnectLang(preKey, nextkey) {
      return `${this.$t(`message.${preKey}`)}${this.isZh ? "" : " "}${this.$t(`message.${nextkey}`)}`;
    },

    // ---- modal show/hide ---------------------------------------------------
    show(record) {
      if(!record) return;
      this.formData.source_segment_name = record.group_name || '';
      this.formData.segment_id = record.group_id || '';
      this.modalVisible = true;
    },

    handleClosed() {
      this.modalVisible = false;
      this.$refs.copyAudienceRef.resetFields();
      this.confirmLoading = false;
    },

    // ---- copy confirm ---------------------------------------------------
    handleCopyAudience() {
      this.$refs.copyAudienceRef.validate(async (valid) => {
        if(valid) {
          try {
            const params = {
              segment_id: this.formData.segment_id,
              segment_name: this.formData.segment_name,
            }
            this.confirmLoading = true;
            const response = await userGroupListService.copyAudience(this, { data: params });
            this.confirmLoading = false;
            const res = response && response.data;
            if(res.code == '200') {
              this.$emit('refresh');
              this.$message.success(this.handleConnectLang('commonUsage.copy', 'userGroupList.Success'));
              this.handleClosed();
            }
          } catch (e) {
            this.confirmLoading = false;
          }
        }
      })
    },
  }
};
</script>

<style scoped>
.source-info {
  font-size: 16px;
}
</style>
