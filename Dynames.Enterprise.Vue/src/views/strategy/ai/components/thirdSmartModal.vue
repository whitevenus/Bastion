<template>
  <a-modal
      title="3.0智能参数"
      :visible="visible"
      :confirm-loading="confirmLoading"
      :afterClose="afterClose"
      @cancel="visible = false"
      width="800px"
  >
    <template slot="footer">
      <a-button  :size="$globalSize"  key="back" type="primary" @click="goBack">
        {{ $t('message.commonUsage.previous') }}
      </a-button>
      <a-button  :size="$globalSize"  key="submit" type="primary" :loading="loading" @click="submit">
        {{ $t('message.commonUsage.save') }}
      </a-button>
    </template>
    <a-form-model :model="form" :label-col="labelCol" :wrapper-col="wrapperCol">
      <a-form-model-item label="执行方式">
        <a-select :size="$globalSize"
            v-model="form.coupon_type"
            :options="couponTypeList"
        />
      </a-form-model-item>
      <a-form-model-item label="沟通窗口">
        <a-radio-group :size="$globalSize"
            v-model="form.round_occupancy"
        >
          <a-radio :value="1"> {{ $t("message.pushStrategy.yes") }}</a-radio>
          <a-radio :value="0"> {{ $t("message.pushStrategy.no") }}</a-radio>
        </a-radio-group>
      </a-form-model-item>
      <a-form-model-item label="频次算法限制">
        <a-radio-group :size="$globalSize"
            v-model="form.restricted_by_freq"
        >
          <a-radio :value="1"> {{ $t("message.pushStrategy.yes") }}</a-radio>
          <a-radio :value="0"> {{ $t("message.pushStrategy.no") }}</a-radio>
        </a-radio-group>
      </a-form-model-item>
      <a-form-model-item label="处理顺序调整">
        <a-select :size="$globalSize"
            v-model="form.priority_adjustment"
            :options="priorityAdjustmentList"
            allow-clear
        />
      </a-form-model-item>
      <a-form-model-item label="主题ID">
        <a-input :size="$globalSize" v-model="form.content_id" placeholder="请输入"/>
      </a-form-model-item>
      <a-form-model-item label="可用渠道">
        <a-select :size="$globalSize"
            v-model="form.applicable_channel_list"
            :options="applicableChannelList"
            allow-clear
            mode="multiple"
        />
      </a-form-model-item>
      <a-form-model-item label="是否仅推人群包">
        <a-radio-group :size="$globalSize"
            v-model="form.only_push_group"
        >
          <a-radio :value="1"> {{ $t("message.pushStrategy.yes") }}</a-radio>
          <a-radio :value="0"> {{ $t("message.pushStrategy.no") }}</a-radio>
        </a-radio-group>
      </a-form-model-item>
      <a-form-model-item label="是否和其他策略去重">
        <a-radio-group :size="$globalSize"
            v-model="form.deduplicate_with_other_strategy"
        >
          <a-radio :value="1"> {{ $t("message.pushStrategy.yes") }}</a-radio>
          <a-radio :value="0"> {{ $t("message.pushStrategy.no") }}</a-radio>
        </a-radio-group>
      </a-form-model-item>
      <a-form-model-item label="是否受到每日短信限额限制">
        <a-radio-group :size="$globalSize"
            v-model="form.daily_sms_limit"
        >
          <a-radio :value="1"> {{ $t("message.pushStrategy.yes") }}</a-radio>
          <a-radio :value="0"> {{ $t("message.pushStrategy.no") }}</a-radio>
        </a-radio-group>
      </a-form-model-item>
      <a-form-model-item label="tracking_period">
        <a-input-number :size="$globalSize" v-model="form.tracking_period" :min="0" :precision="0" placeholder="请输入"/>
      </a-form-model-item>
      <a-form-model-item label="策略优先级">
        <a-input-number :size="$globalSize" v-model="form.priority_rank"  :precision="0" placeholder="请输入"/>
      </a-form-model-item>
    </a-form-model>
  </a-modal>
</template>
<script>
import utils from "@/utils";
const initForm = {
  content_id: '',
  coupon_type: '仅提醒',
  round_occupancy: 1,
  restricted_by_freq: 1,
  priority_adjustment: '调高',
  applicable_channel_list:[],
  only_push_group:0,
  deduplicate_with_other_strategy:0,
  daily_sms_limit:0,
  tracking_period:0,
  priority_rank:0
}
export default {
  name: "thirdSmartModal",
  components: {},
  props: {},

  data() {
    return {
      visible: false,
      confirmLoading: false,
      labelCol: {
        span: localStorage.getItem('i18n').startsWith('zh') ? 4 : 7
      },
      wrapperCol: {
        span: localStorage.getItem('i18n').startsWith('zh') ? 18 : 17
      },
      form: initForm,
      loading: false,
      couponTypeList: [
        {
          key: '仅提醒',
          title: '仅提醒'
        },
        {
          key: '提醒领券',
          title: '提醒领券'
        },
        {
          key: '直接塞券',
          title: '直接塞券'
        },
        {
          key: '无提醒&行为券',
          title: '无提醒&行为券'
        },
        {
          key: '二次券',
          title: '二次券'
        },
        {
          key: 'prechrn',
          title: 'prechrn'
        },
      ],
      priorityAdjustmentList: [
        {
          key: '调高',
          title: '调高'
        },
        {
          key: '调低',
          title: '调低'
        },
        {
          key: '无优先级',
          title: '无优先级'
        }
      ],
      applicableChannelList:[
        {
          key: 'Email',
          title: 'Email'
        },
        {
          key: 'SMS',
          title: 'SMS'
        }
      ]
    };
  },
  mounted() {
    utils.languageChange(this, {labelCol: 8, wrapperCol: 16}, {labelCol: 6, wrapperCol: 16})
  },
  computed: {},
  watch: {},
  beforeDestroy() {
    this.loading = false
  },
  methods: {
    showModal(data={}) {
      if(Object.keys(data).length){
        this.form={...data}
      }else{
        this.from = {...initForm}
      }
      this.visible = true;
    },
    hideModal() {
      this.cancelLoad()
      this.visible = false;
    },
    cancelLoad(){
      this.loading = false
    },
    async submit() {
      this.loading = true
      console.log(this.form)
      await this.$emit('save', this.form)
    },
    afterClose() {
    },

    goBack() {
      this.visible = false
      this.$emit('goBack')
    }
  },
};
</script>

<style scoped lang="less">

</style>
