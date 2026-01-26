<template>
  <div>
    <a-spin :spinning="spinning">
      <a-form-model :rules="rules" ref="ruleForm" :model="form" :label-col="labelCol" :wrapper-col="wrapperCol">
        <a-form-model-item :label="$t('message.txtManagement.tableTitle2')" prop="content_name">
          <a-input :size="$globalSize" v-model="form.content_name"
            :placeholder="$t('message.txtManagement.tableTitle2')" />
        </a-form-model-item>
        <a-form-model-item :label="$t('message.commonUsage.template')" prop="template_id">
          <a-select :size="$globalSize" v-model="form.template_id" :placeholder="$t('message.commonUsage.template')"
            :options="templateOpt"></a-select>
        </a-form-model-item>
        <a-form-model-item v-for="item in curTemplate.kv_list" :label="item.label" :prop="'contentValue.'[item.key]"
          :key="item.key" :extra="getLimitDesc(item.key)">

          <!-- 如果 key 包含 time，显示单选框组 -->
          <template v-if="item.key.includes('time')">
            <a-radio-group v-model="timeTypeMap[item.key]" :size="$globalSize" @change="handleTimeTypeChange(item.key)">
              <a-radio value="fixed">固定日期</a-radio>
              <a-radio value="today">发送当日</a-radio>
              <a-radio value="specified">指定日期</a-radio>
            </a-radio-group>
            <!-- 指定日期类型使用数字输入框 -->
            <a-input-number
              v-if="timeTypeMap[item.key] === 'specified'"
              :min="-30"
              :max="30"
              :size="$globalSize"
              v-model="form.contentValue[item.key]"
              :placeholder="getTimePlaceholder(item.key)"
              style="margin-top: 8px; width: 100%;"
            />
            <!-- 其他类型使用普通输入框 -->
            <a-input
              v-else
              :maxLength="getLimitLength(item.key)"
              :size="$globalSize"
              v-model="form.contentValue[item.key]"
              :disabled="timeTypeMap[item.key] === 'today'"
              :placeholder="getTimePlaceholder(item.key)"
              style="margin-top: 8px;"
            />
          </template>

          <!-- 普通输入框 -->
          <a-input v-else :maxLength="getLimitLength(item.key)" :size="$globalSize" v-model="form.contentValue[item.key]" :placeholder="item.label" />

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
  name: "SsbMessagePushTemp",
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
        template_id: '',
        contentValue: {},
        link:''
      },
      templateOpt: [],
      channelKey: this.channel,
      timeTypeMap: {}, // 存储每个 time 字段的日期类型选择
      isEdit: false,
      isInitLoad: false,
      rules: {
        content_name: [{ required: true, message: this.$t('message.txtManagement.tableTitle2'), trigger: 'blur' }],
      },
      curTemplate: {
        kv_list: []
      },
      finallyContent: '',
      textLimitLengthList: [
        {
          type: 'thing',
          limit: 20,
          desc: '可汉字、数字、字母或符号组合'
        },
        {
          type: 'number',
          limit: 32,
          desc: '只能数字，可带小数'
        },
        {
          type: 'letter',
          limit: 32,
          desc: '只能字母'
        },
        {
          type: 'symbol',
          limit: 5,
          desc: '只能符号'
        },
        {
          type: 'character_string',
          limit: 32,
          desc: '可数字、字母或符号组合'
        },
        {
          type: 'phone_number',
          limit: 17,
          desc: '17位以内，数字、符号'
        },
        {
          type: 'car_number',
          limit: 8,
          desc: '8位以内，第一位与最后一位可为汉字，其余为字母或数字'
        },
        {
          type: 'name',
          limit: 20,
          desc: '10个以内纯汉字或20个以内纯字母或符号'
        },
        {
          type: 'phrase',
          limit: 5,
          desc: '5个以内汉字'
        }
      ]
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
              const label = this.curTemplate.kv_list.find(i => i.key === item).label
              detail[label] = this.form.contentValue[item]
            })
          }
          console.log(detail)
          this.changePreviewItem && this.changePreviewItem({
            type: this.channelKey,
            detail,
            title: this.templateOpt.find(item => item.priTmplId === this.form.template_id) ? this.templateOpt.find(item => item.priTmplId === this.form.template_id).title : ''
          })
        }
      },
      deep: true,
    },
    'form.template_id': {
      handler(v) {
        this.curTemplate = this.templateOpt.find(i => i.value === v) || {}
        if (this.isInitLoad) return
        if (this.curTemplate && this.curTemplate.kv_list) {
          this.form.contentValue = {}
          this.curTemplate.kv_list.forEach(item => {
            this.$set(this.form.contentValue, item.key, '')
          })
        }
      },
      deep: true,
    },
    curTemplate: {
      handler() {
        // 只有当 curTemplate 有 kv_list 时才初始化
        if (this.curTemplate && this.curTemplate.kv_list && this.curTemplate.kv_list.length > 0) {
          this.initTimeTypeMap()
        }
      },
      deep: true
    }
  },
  methods: {
    async getTemplateOpts() {
      try {
        this.spinning = true

        const { data: res } = await contentListService.getSsbTemplateOptions(this, { params: { tenantId: localStorage.getItem('tenantId') } })
        if (res.code === '200') {
          this.templateOpt = res.data.map(v => {
            return {
              label: v.title,
              value: v.priTmplId,
              ...v
            }
          })
          this.isEdit = !!this.parent.currentItem
          if (this.parent.currentItem) {
            this.curTemplate = res.data.find(v => v.priTmplId === this.parent.currentItem.media_id) || {}
            this.isInitLoad = true
            this.form = {
              ...this.parent.currentItem,
              // contentValue: this.parent.currentItem.content,
              contentValue: JSON.parse(this.parent.currentItem.content),
              template_id: this.curTemplate.priTmplId
            }
            this.$nextTick(() => {
              this.isInitLoad = false
            })
          }
          this.initTimeTypeMap()
        }
      } catch (e) {
        console.log(e)
      } finally {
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
          data = { ...this.form, ...this.curTemplate }
          resolve({ ...data })
        })
      })
    },
    getLimitLength(key) {
      let currentItem = this.textLimitLengthList.find(item => key.includes(item.type));
      return currentItem ? currentItem.limit : 1000;
    },
    getLimitDesc(key) {
      let currentItem = this.textLimitLengthList.find(item => key.includes(item.type));
      return currentItem ? `最大长度:${currentItem.limit},${currentItem.desc}` : '';
    },
    // 获取时间输入框的占位符
    getTimePlaceholder(key) {
      const timeType = this.timeTypeMap[key] || 'fixed';
      if (timeType === 'fixed') {
        return '输入固定日期';
      } else if (timeType === 'today') {
        return '时间默认为发送当日';
      } else if (timeType === 'specified') {
        return '实际日期为:发送当日+输入天数';
      }
      return '';
    },
    // 处理日期类型变化
    handleTimeTypeChange(key) {
      const timeType = this.timeTypeMap[key];
      if (timeType === 'today') {
        // 发送当日，默认为空值
        this.$set(this.form.contentValue, key, '');
      } else if (timeType === 'fixed') {
        // 固定日期，清空值
        this.$set(this.form.contentValue, key, '');
      } else if (timeType === 'specified') {
        // 指定日期，清空值（数字输入框使用 null）
        this.$set(this.form.contentValue, key, null);
      }
    },
    // 判断日期类型
    detectTimeType(key, value) {
      if (value === null || value === undefined || value === '') {
        // 空值，默认为固定日期
        return 'today';
      }
      // 先判断是否是数字（包括字符串数字和数字类型）
      const numValue = Number(value);
      if (!isNaN(numValue) && isFinite(numValue) && numValue % 1 === 0) {
        // 是整数，是指定日期
        return 'specified';
      }

      // 其他情况是发送当日
      return 'fixed';
    },
    // 初始化 timeTypeMap
    initTimeTypeMap() {
      if (this.curTemplate && this.curTemplate.kv_list) {
        this.curTemplate.kv_list.forEach(item => {
          if (item.key.includes('time')) {
            if (!this.isEdit) {
              this.$set(this.timeTypeMap, item.key, 'fixed')
              if (this.form.contentValue[item.key] === undefined) {
                this.$set(this.form.contentValue, item.key, '')
              }
              return
            }
            const currentValue = this.form.contentValue[item.key];
            //根据值判断类型
            const detectedType = this.detectTimeType(item.key, currentValue)
            // 如果是指定日期且值是字符串数字，转换为数字类型
            if (detectedType === 'specified' && typeof currentValue === 'string') {
              const numValue = Number(currentValue);
              if (!isNaN(numValue) && isFinite(numValue)) {
                this.$set(this.form.contentValue, item.key, numValue);
              }
            }

            this.$set(this.timeTypeMap, item.key, detectedType);
          }
        });
      }
    }
  },
  mounted() {
    this.getTemplateOpts()
    utils.languageChange(this, { labelCol: 8, wrapperCol: 16 }, { labelCol: 6, wrapperCol: 16 })

  },
  beforeDestroy() {
    this.$refs.ruleForm.resetFields()
  }
}
</script>

<style scoped></style>