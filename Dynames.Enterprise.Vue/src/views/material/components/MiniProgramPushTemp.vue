<template>
    <div>
        <a-spin :spinning="spinning">
            <a-form-model :rules="rules" ref="ruleForm" :model="form" :label-col="labelCol" :wrapper-col="wrapperCol">
                <a-form-model-item :label="$t('message.txtManagement.tableTitle1')" prop="content_id">
                    <a-input :size="$globalSize" v-model="form.content_id"
                        :placeholder="$t('message.txtManagement.tableTitle1')" />
                </a-form-model-item>
                <a-form-model-item :label="$t('message.txtManagement.tableTitle2')" prop="content_name">
                    <a-input :size="$globalSize" v-model="form.content_name"
                        :placeholder="$t('message.txtManagement.tableTitle2')" />
                </a-form-model-item>
                <a-form-model-item :label="$t('message.txtManagement.content')" prop="content">
                    <div style="position: relative">
                     
                        <a-textarea :size="$globalSize" v-model="form.content" :rows="6" style="resize: none" />
                    </div>
                </a-form-model-item>
                <a-form-model-item :label="$t('message.txtManagement.tableTitle9')" prop="type">
                    <a-select :size="$globalSize" v-model="form.type" 
                        :placeholder="$t('message.txtManagement.tableTitle9')" :options="templateOpt"></a-select>
                </a-form-model-item>
            </a-form-model>
        </a-spin>
    </div>
</template>

<script>
import utils from "@/utils";
import contentListService from "@/interface/pages/TxtManagement/contentListService";

export default {
    name: "MiniProgramPushTemp",
    components: {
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
                contentValue: {},
                type: [],
            },
            templateOpt: [],
            channelKey: this.channel,
            rules: {
                content_name: [{ required: true, message: this.$t('message.txtManagement.tableTitle2'), trigger: 'blur' }],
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

                    this.changePreviewItem && this.changePreviewItem({
                        type: this.channelKey,
                        detail: this.form.contentValue,
                        title: this.templateOpt.find(item => this.form.type.includes(item.coupon_id))
                    })
                }
            },
            deep: true,
        },
    },
    methods: {
        async getCouponOptions() {
            this.spinning = true
            const { data: res } = await contentListService.getCouponOptionTypes(this, { params: { tenantId: localStorage.getItem('tenantId') } })
            if (res.code === '200') {
                this.templateOpt = res.data.map(v => {
                    return {
                        label: v.coupon_name,
                        value: v.coupon_id,
                        ...v
                    }
                })
                if (this.parent.currentItem) {
                    this.curTemplate = res.data.find(v => v.coupon_id === this.parent.currentItem.coupon_id) || {}
                    this.form = { ...this.parent.currentItem, contentValue: this.parent.currentItem.content_value }
                }
            }
            this.spinning = false
        },
        formValidate() {
            let data
            return new Promise((resolve, reject) => {
                this.$refs.ruleForm.validate(valid => {
                    if (!valid) {
                        reject(new Error('form  error '))
                        return
                    }
                    data = { ...this.form }
                    resolve({ ...data })
                })
            })
        }
    },
    mounted() {
        this.getCouponOptions()
        utils.languageChange(this, { labelCol: 8, wrapperCol: 16 }, { labelCol: 6, wrapperCol: 16 })
    },
    beforeDestroy() {
        this.$refs.ruleForm.resetFields()
    }
}
</script>

<style scoped></style>