<template>
  <div class="ai-config">
    <a-card :title="$t('message.weChatConfig.title')" :bordered="false">
      <a-spin :spinning="loading">
        <a-form-model :label-col="{ span: 8 }" :wrapper-col="{ span: 16 }">
          <a-form-model-item :label="$t('message.weChatConfig.switchSubscription')">
            <a-switch
              :checked="useWechatSubscribeTemplateApi"
              :loading="updatingKey === 'useWechatSubscribeTemplateApi'"
              @change="onToggle('useWechatSubscribeTemplateApi', $event)"
            />
          </a-form-model-item>

          <a-form-model-item :label="$t('message.weChatConfig.switchOfficial')">
            <a-switch
              :checked="useWechatOfficialTemplateApi"
              :loading="updatingKey === 'useWechatOfficialTemplateApi'"
              @change="onToggle('useWechatOfficialTemplateApi', $event)"
            />
          </a-form-model-item>
        </a-form-model>
      </a-spin>
    </a-card>
  </div>
</template>

<script>
import { message } from 'ant-design-vue'
import messageChannelApi from '@/interface/pages/Setting/messageChannel'

export default {
  name: 'AiConfig',
  data() {
    return {
      loading: false,
      updatingKey: '',
      useWechatSubscribeTemplateApi: false,
      useWechatOfficialTemplateApi: false,
    }
  },
  methods: {
    async fetchSwitches() {
      try {
        this.loading = true
        let body = {
          tenantId: localStorage.getItem("tenantId"),
        };
        const { data: res } = await messageChannelApi.getWechatMessageSwitches(this, { params: body })
        if (res && res.code === '200' && res.data) {
          this.useWechatSubscribeTemplateApi = !!res.data.IsWechatAPISubscription
          this.useWechatOfficialTemplateApi = !!res.data.IsWechatAPIOfficial
        }
      } catch (e) {
        message.error('获取开关状态失败')
      } finally {
        this.loading = false
      }
    },
    async onToggle(key, checked) {
      try {
        this.updatingKey = key
        let res
        if (key === 'useWechatSubscribeTemplateApi') {
          ({ data: res } = await messageChannelApi.updateWechatSubscription(this, { data: { is_enabled: !!checked } }))
        } else {
          ({ data: res } = await messageChannelApi.updateWechatOfficial(this, { data: { is_enabled: !!checked } }))
        }
        if (res && (res.code === '200' || res.code === 200)) {
          message.success('更新成功')
          await this.fetchSwitches()
        } else {
          throw new Error('更新失败')
        }
      } catch (e) {
        message.error('更新失败')
        // 失败后回显为后端实际状态
        await this.fetchSwitches()
      } finally {
        this.updatingKey = ''
      }
    },
  },
  mounted() {
    this.fetchSwitches()
  },
}
</script>

<style scoped>
.ai-config {
  padding: 16px;
}
</style>


