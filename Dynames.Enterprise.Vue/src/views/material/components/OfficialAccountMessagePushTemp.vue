<template>
  <div>
    <a-spin :spinning="spinning">
      <a-form-model :rules="rules" ref="ruleForm" :model="form" :label-col="labelCol" :wrapper-col="wrapperCol">
        <a-form-model-item :label="$t('message.txtManagement.tableTitle2')" prop="content_name">
          <a-input :size="$globalSize" v-model="form.content_name"
            :placeholder="$t('message.txtManagement.tableTitle2')" />
        </a-form-model-item>
        <a-form-model-item :label="$t('message.commonUsage.template')" prop="templateId">
          <a-select :size="$globalSize" v-model="form.templateId" @change="handleTemplateChange" :placeholder="$t('message.commonUsage.template')"
            :options="templateOpt"></a-select>
        </a-form-model-item>

        <a-form-model-item v-for="value,key in curTemplate.kv_list" :label="key" required :prop="'contentValue.'[key]"
          :key="key" >
          <a-input :size="$globalSize" v-model="form.contentValue[key]" :placeholder="key"  />
        </a-form-model-item>

        <a-form-model-item label="跳转链接" prop="link">
          <a-input :size="$globalSize" v-model="form.link" placeholder="请输入链接"/>
        </a-form-model-item>
      </a-form-model>
    </a-spin>
    <text-library-select-modal ref="selectTextModalRef" @changeCopyWrite="syncText"></text-library-select-modal>
  </div>
</template>

<script>
import utils from "@/utils";
import textLibrarySelectModal from "@/views/material/components/textLibrarySelectModal";
import contentListService from "@/interface/pages/TxtManagement/contentListService";

export default {
  name: "OfficialAccountMessagePushTemp",
  components: {
    textLibrarySelectModal
  },
  inject: {
    parent: {
      from: 'parent'
    },
    changePreviewItem: {
      from: 'changePreviewItem',
      default: () => { }
    }
  },
  props: {
    channel: String
  },
  data() {
    return {
      spinning: false,
      labelCol: {
        span: localStorage.getItem('i18n').startsWith('zh') ? 10 : 10
      },
      wrapperCol: {
        span: localStorage.getItem('i18n').startsWith('zh') ? 14 : 14
      },
      form: {
        content_name: '',
        templateId: '',
        contentValue: {},
        link: '',
      },
      templateOpt: [],
      channelKey: this.channel,
      rules: {
        content_name: [{ required: true, message: this.$t('message.txtManagement.tableTitle2'), trigger: 'blur' }],
        templateId: [{ required: true, message: this.$t('message.commonUsage.template'), trigger: 'blur' }],
      },
      curTemplate: {
        kv_list: []
      },
      finallyContent: ''
    }
  },
  watch: {
    channel(v) {
      this.channelKey = v
    },
    form: {
      handler(v) {
        if (v) {
          const detail = {}
          if (Object.keys(this.form.contentValue).length) {
            Object.keys(this.form.contentValue).forEach(item => {
              detail[item] = this.form.contentValue[item]
            })
          }

          this.changePreviewItem && this.changePreviewItem({
            type: this.channelKey,
            detail,
            title: this.templateOpt.find(item => item.template_id === this.form.templateId) ? this.templateOpt.find(item => item.template_id === this.form.templateId).title : ''
          })
        }
      },
      deep: true,
    },
  },
  methods: {

    /**
     * 将 content 中的 { {key.DATA} } 解析成 { key.DATA: "" } 结构
     * @param {string} content 模板content字段
     */
    parseWeChatTemplate(content) {
      const result = {};
      // 修改正则表达式，捕获完整的 key.DATA
      const placeholderRE = /\{\s*\{\s*([A-Za-z0-9_]+\.DATA)\s*\}\s*\}/g;

      // 直接匹配所有占位符，提取 key
      let match;
      while ((match = placeholderRE.exec(content)) !== null) {
        const key = match[1]; // key 包含 .DATA
        if (!result[key]) {
          result[key] = ''; // 只保留 key，value 设为空字符串
        }
      }

      return result;
    },

    handleTemplateChange(value) {
      const option = this.templateOpt.find(v => v.value === value);
      const { content } = option;
      const parsed = this.parseWeChatTemplate(content);
      this.curTemplate.kv_list = parsed;
      this.form.contentValue = parsed;
      this.form.content = option.content;

    },

    async getTemplateOpts() {
      try {
        this.spinning = true
        const { data: res } = await contentListService.getOfficialAccountTemplateOptions(this, { params: { tenantId: localStorage.getItem('tenantId') } })
        if (res.code === '200') {
          this.templateOpt = res.data.map(v => {
            return {
              label: v.title,
              value: v.template_id,
              ...v
            }
          })
          if (this.parent && this.parent.currentItem) {
            this.form = {
              ...this.parent.currentItem,
              contentValue: this.parent.currentItem.content_value,
              content: this.parent.currentItem.content,
              templateId: this.parent.currentItem.media_id
            }
            this.curTemplate.kv_list = this.parent.currentItem.content_value
          }
        }
      } catch (e) {
        console.log(e)
      } finally {
        //this.templateOpt = [
        //  {
        //    template_id: "iPk5sOIt5X_flOVKn5GrTFpncEYTojx6ddbt8WYoV5s",
        //    title: "领取奖金提醒",
        //    primary_industry: "IT科技",
        //    deputy_industry: "互联网|电子商务",
        //    content: "{ {result.DATA} }\n\n领奖金额:{ {withdrawMoney.DATA} }\n领奖  时间:    { {withdrawTime.DATA} }\n银行信息:{ {cardInfo.DATA} }\n到账时间:  { {arrivedTime.DATA} }}",
        //    example: "您已提交领奖申请\n\n领奖金额：￥100\n领奖时间：2013-10-10 12:22:22\n银行信息：xx银行(尾号xxxx)\n到账时间：预计xxxxxxx"
        //  }
        //]

        this.spinning = false
      }
    },
    syncText(v) {
      this.form.content = v
    },
    formValidate() {
      let data
      return new Promise((resolve, reject) => {
        this.$refs.ruleForm.validate(valid => {
          if (!valid) {
            reject(new Error('form  error '))
            return
          }
          data = { ...this.form, ...this.curTemplate.kv_list }
          resolve({ ...data })
        })
      })
    }
  },
  mounted() {
    this.getTemplateOpts()
    utils.languageChange(this, { labelCol: 8, wrapperCol: 16 }, { labelCol: 6, wrapperCol: 16 })
  },
  beforeDestroy() {
    this.$refs.ruleForm && this.$refs.ruleForm.resetFields()
  }
}
</script>

<style scoped></style>


