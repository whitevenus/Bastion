<template>
  <div class="container">
    <a-modal
      :title="$t('message.strategyPushMgt.copyStrategy')"
      :visible="modalVisible"
      width="700px"
      :maskClosable="false"
      @ok="handleCopyStrategy"
      @cancel="handleClosed"
      :confirmLoading="confirmLoading"
      destroyOnClose
    >
      <a-form-model
        ref="copyStrategyRef"
        :rules="copyStrategyRules"
        :model="formData"
        :label-col="labelCol"
        :wrapper-col="wrapperCol"
      >
        <a-form-model-item :label="$t('message.strategyManagement.strategyLabel2')" prop="strategy_name">
          <a-input
            :size="$globalSize"
            v-model="formData.strategy_name"
            :placeholder="$t('message.strategyManagement.strategyLabel2')"
          />
        </a-form-model-item>
        <a-form-model-item :label="handleConnectLang('strategyPushMgt.source', 'strategyManagement.strategyLabel2')">
          <span class="source-info">{{ formData.source_strategy_name }}</span>
        </a-form-model-item>
        <a-form-model-item :label="handleConnectLang('strategyPushMgt.source', 'strategyManagement.strategyLabel1')">
          <span class="source-info">{{ formData.strategy_id }}</span>
        </a-form-model-item>
      </a-form-model>
    </a-modal>
  </div>
</template>

<script>
/* eslint-disable vue/no-mutating-props */
import utils from '@/utils';
import launchStrategyService from '@/interface/pages/Strategy/launchStrategyService';

export default {
  name: 'CopyStrategy',
  components: {},
  props: {},
  data() {
    return {
      modalVisible: false,
      confirmLoading: false,
      formData: {
        strategy_name: '',
        source_strategy_name: '',
        strategy_id: '',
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
    copyStrategyRules() {
      return {
        strategy_name: [
          {
            required: true,
            message: () => this.handleConnectLang('commonUsage.pleaseEnter', 'strategyManagement.strategyLabel2'),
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
      this.formData.source_strategy_name = record.strategy_name || '';
      this.formData.strategy_id = record.strategy_id || '';
      this.modalVisible = true;
    },

    handleClosed() {
      this.modalVisible = false;
      this.$refs.copyStrategyRef.resetFields();
      this.confirmLoading = false;
    },

    // ---- copy confirm ---------------------------------------------------
    handleCopyStrategy() {
      this.$refs.copyStrategyRef.validate(async (valid) => {
        if(valid) {
          try {
            const params = {
              strategy_id: this.formData.strategy_id,
              strategy_name: this.formData.strategy_name,
              user_id: localStorage.getItem('userId'),
            }
            this.confirmLoading = true;
            const response = await launchStrategyService.copyStrategy(this, { data: params });
            this.confirmLoading = false;
            const res = response && response.data;
            if(res.code == '200') {
              this.$message.success(this.handleConnectLang('commonUsage.copy', 'userGroupList.Success'));
              this.handleClosed();
              this.$emit('refresh');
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
