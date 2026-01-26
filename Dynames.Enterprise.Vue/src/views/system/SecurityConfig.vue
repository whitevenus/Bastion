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
            <a-icon type="lock" />
            <span>{{ $t("message.securityConfig.title") }}</span>
          </a-breadcrumb-item>
        </a-breadcrumb>
      </template>
    </a-page-header>
    <div class="page-title" style="margin-bottom: 20px">
      {{ $t("message.securityConfig.pageTitle") }}
    </div>

    <!-- config card -->
    <div class="security-config">
      <a-card :title="$t('message.securityConfig.pageTitle')" :bordered="false">
        <a-spin :spinning="loading">
          <a-form-model :label-col="{ span: 6 }" :wrapper-col="{ span: 18 }">
            <!-- 密码策略 -->
            <a-divider orientation="left">
              {{ $t("message.securityConfig.passwordPolicy") }}
            </a-divider>
            <a-form-model-item :label="$t('message.securityConfig.minPasswordLength')">
              <a-input-number
                v-model="configForm.minPasswordLength"
                :min="6"
                :max="32"
                :size="$globalSize"
                style="width: 200px"
                :disabled="loading"
              />
              <span style="margin-left: 10px; color: #999">
                {{ $t("message.securityConfig.characters") }}
              </span>
            </a-form-model-item>
            <a-form-model-item :label="$t('message.securityConfig.requireUppercase')">
              <a-switch
                v-model="configForm.requireUppercase"
                :loading="updatingKey === 'requireUppercase'"
                :disabled="loading"
                @change="onToggle('requireUppercase', $event)"
              />
            </a-form-model-item>
            <a-form-model-item :label="$t('message.securityConfig.requireLowercase')">
              <a-switch
                v-model="configForm.requireLowercase"
                :loading="updatingKey === 'requireLowercase'"
                :disabled="loading"
                @change="onToggle('requireLowercase', $event)"
              />
            </a-form-model-item>
            <a-form-model-item :label="$t('message.securityConfig.requireNumber')">
              <a-switch
                v-model="configForm.requireNumber"
                :loading="updatingKey === 'requireNumber'"
                :disabled="loading"
                @change="onToggle('requireNumber', $event)"
              />
            </a-form-model-item>
            <a-form-model-item :label="$t('message.securityConfig.requireSpecialChar')">
              <a-switch
                v-model="configForm.requireSpecialChar"
                :loading="updatingKey === 'requireSpecialChar'"
                :disabled="loading"
                @change="onToggle('requireSpecialChar', $event)"
              />
            </a-form-model-item>
            <a-form-model-item :label="$t('message.securityConfig.passwordExpiryDays')">
              <a-input-number
                v-model="configForm.passwordExpiryDays"
                :min="0"
                :max="365"
                :size="$globalSize"
                style="width: 200px"
                :disabled="loading"
              />
              <span style="margin-left: 10px; color: #999">
                {{ $t("message.securityConfig.days") }}
              </span>
            </a-form-model-item>

            <!-- 登录策略 -->
            <a-divider orientation="left">
              {{ $t("message.securityConfig.loginPolicy") }}
            </a-divider>
            <a-form-model-item :label="$t('message.securityConfig.maxLoginAttempts')">
              <a-input-number
                v-model="configForm.maxLoginAttempts"
                :min="3"
                :max="10"
                :size="$globalSize"
                style="width: 200px"
                :disabled="loading"
              />
              <span style="margin-left: 10px; color: #999">
                {{ $t("message.securityConfig.times") }}
              </span>
            </a-form-model-item>
            <a-form-model-item :label="$t('message.securityConfig.lockoutDuration')">
              <a-input-number
                v-model="configForm.lockoutDuration"
                :min="5"
                :max="60"
                :size="$globalSize"
                style="width: 200px"
                :disabled="loading"
              />
              <span style="margin-left: 10px; color: #999">
                {{ $t("message.securityConfig.minutes") }}
              </span>
            </a-form-model-item>
            <a-form-model-item :label="$t('message.securityConfig.sessionTimeout')">
              <a-input-number
                v-model="configForm.sessionTimeout"
                :min="15"
                :max="480"
                :size="$globalSize"
                style="width: 200px"
                :disabled="loading"
              />
              <span style="margin-left: 10px; color: #999">
                {{ $t("message.securityConfig.minutes") }}
              </span>
            </a-form-model-item>
            <a-form-model-item :label="$t('message.securityConfig.enableTwoFactorAuth')">
              <a-switch
                v-model="configForm.enableTwoFactorAuth"
                :loading="updatingKey === 'enableTwoFactorAuth'"
                :disabled="loading"
                @change="onToggle('enableTwoFactorAuth', $event)"
              />
            </a-form-model-item>

            <!-- 数据加密 -->
            <a-divider orientation="left">
              {{ $t("message.securityConfig.dataEncryption") }}
            </a-divider>
            <a-form-model-item :label="$t('message.securityConfig.enableDataEncryption')">
              <a-switch
                v-model="configForm.enableDataEncryption"
                :loading="updatingKey === 'enableDataEncryption'"
                :disabled="loading"
                @change="onToggle('enableDataEncryption', $event)"
              />
            </a-form-model-item>

            <!-- 操作按钮 -->
            <a-form-model-item :wrapper-col="{ span: 18, offset: 6 }">
              <a-button
                type="primary"
                :size="$globalSize"
                :loading="saving"
                @click="handleSave"
              >
                {{ $t("message.commonUsage.save") }}
              </a-button>
              <a-button
                :size="$globalSize"
                style="margin-left: 10px"
                :disabled="loading || saving"
                @click="handleReset"
              >
                {{ $t("message.commonUsage.reset") }}
              </a-button>
            </a-form-model-item>
          </a-form-model>
        </a-spin>
      </a-card>
    </div>
  </div>
</template>

<script>
import { message, Modal } from "ant-design-vue";
// import securityConfigService from "@/interface/pages/System/securityConfig";

export default {
  name: "SecurityConfig",
  data() {
    return {
      loading: false,
      saving: false,
      updatingKey: "",
      configForm: {
        // 密码策略
        minPasswordLength: 8,
        requireUppercase: true,
        requireLowercase: true,
        requireNumber: true,
        requireSpecialChar: true,
        passwordExpiryDays: 90,
        // 登录策略
        maxLoginAttempts: 5,
        lockoutDuration: 30,
        sessionTimeout: 120,
        enableTwoFactorAuth: false,
        // 数据加密
        enableDataEncryption: true,
      },
    };
  },
  mounted() {
    this.fetchConfig();
  },
  methods: {
    async fetchConfig() {
      try {
        this.loading = true;
        // TODO: 调用后端API获取配置
        // const { data: res } = await securityConfigService.getSecurityConfig(this, {
        //   params: {
        //     tenantId: localStorage.getItem("tenantId"),
        //   },
        // });
        // if (res && res.code === "200" && res.data) {
        //   this.configForm = { ...this.configForm, ...res.data };
        // }
      } catch (error) {
        console.error("获取安全配置失败", error);
        message.error(this.$t("message.securityConfig.fetchError"));
      } finally {
        this.loading = false;
      }
    },
    async onToggle(key, checked) {
      try {
        this.updatingKey = key;
        // TODO: 调用后端API更新单个配置项
        // const { data: res } = await securityConfigService.updateSecurityConfig(this, {
        //   data: {
        //     [key]: checked,
        //     tenantId: localStorage.getItem("tenantId"),
        //   },
        // });
        // if (res && (res.code === "200" || res.code === 200)) {
        //   message.success(this.$t("message.commonUsage.updateSuccess"));
        // } else {
        //   throw new Error("更新失败");
        // }
      } catch (error) {
        console.error("更新配置失败", error);
        message.error(this.$t("message.commonUsage.updateFailed"));
        // 失败后恢复原值
        await this.fetchConfig();
      } finally {
        this.updatingKey = "";
      }
    },
    async handleSave() {
      try {
        this.saving = true;
        // TODO: 调用后端API保存所有配置
        // const { data: res } = await securityConfigService.updateSecurityConfig(this, {
        //   data: {
        //     ...this.configForm,
        //     tenantId: localStorage.getItem("tenantId"),
        //   },
        // });
        // if (res && (res.code === "200" || res.code === 200)) {
        //   message.success(this.$t("message.commonUsage.saveSuccess"));
        // } else {
        //   throw new Error("保存失败");
        // }
        message.success(this.$t("message.commonUsage.saveSuccess"));
      } catch (error) {
        console.error("保存配置失败", error);
        message.error(this.$t("message.commonUsage.saveFailed"));
      } finally {
        this.saving = false;
      }
    },
    handleReset() {
      Modal.confirm({
        title: this.$t("message.commonUsage.confirm"),
        content: this.$t("message.securityConfig.resetConfirm"),
        okText: this.$t("message.commonUsage.confirm"),
        cancelText: this.$t("message.commonUsage.cancel"),
        onOk: async () => {
          await this.fetchConfig();
        },
      });
    },
  },
};
</script>

<style scoped>
.security-config {
  padding: 16px;
}
</style>

