<template>
    <div>
        <a-form-model :rules="rules" ref="ruleForm" :model="form" :label-col="labelCol" :wrapper-col="wrapperCol">
            <a-form-model-item :label="$t('message.txtManagement.tableTitle2')" prop="content_name">
                <a-input :size="$globalSize" v-model="form.content_name"
                    :placeholder="$t('message.txtManagement.tableTitle2')" />
            </a-form-model-item>

            <a-form-model-item :label="$t('message.txtManagement.content')" prop="content">
                <a-upload accept="" name="file" class="avatar-uploader" :multiple="false" :show-upload-list="false"
                    action="#" list-type="picture-card" :before-upload="beforeUpload" :disabled="loading" @change="handleChange">
                    <img v-if="form.imageUrl" :src="form.imageUrl" alt="avatar" />
                    <div v-else>
                        <a-icon :type="loading ? 'loading' : 'plus'" />
                        <div class="ant-upload-text">
                            Upload
                        </div>
                    </div>
                </a-upload>
            </a-form-model-item>

        </a-form-model>
    </div>
</template>

<script>
import utils from "@/utils";
import contentListService from "@/interface/pages/TxtManagement/contentListService";

export default {
    name: "QwImagePushTemp",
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
            loading: false,
            labelCol: {
                span: localStorage.getItem('i18n').startsWith('zh') ? 6 : 5
            },
            wrapperCol: {
                span: localStorage.getItem('i18n').startsWith('zh') ? 16 : 16
            },
            form: {
                content_name: '',
                file:'',
                imageUrl: ''
            },
            channelKey: this.channel,
            rules: {
                content_name: [{ required: true, message: this.$t('message.strategyStore.pleaseEnterName'), trigger: 'blur' }],
                content: [{ required: true, message: this.$t('message.strategyStore.pleaseEnterContent'), trigger: 'blur' }],
            }
        }
    },
    watch: {
        channel(v) {
            this.channelKey = v
        },
        form: {
            handler(v) {
                this.changePreviewItem && this.changePreviewItem({ type: this.channelKey, detail: v.imageUrl })
            },
            deep: true,
            immediate: true
        }
    },
    methods: {
        async handleChange(info) {
            if (info.file) {
                this.loading = true;
                this.form.file = info.file
                await contentListService.updWecomMedia(this, {
                    data: {
                        file: info.file,
                    },
                }).then(res => {
                    if (res.data.code === "200") {
                        this.form.imageUrl = res.data.data;
                    } else {
                        this.$message.error(res.data.msg);
                    }
                }).finally(() => {
                    this.loading = false
                });
            } else {
                this.form.imageUrl = ''
            }
        },
        beforeUpload(file) {
            return false;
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
                    data = { ...this.form }
                    resolve({ ...data })
                })
            })
        }
    },
    mounted() {
        utils.languageChange(this, { labelCol: 8, wrapperCol: 16 }, { labelCol: 6, wrapperCol: 16 })
        if (this.parent.currentItem) {
            this.form = { ...this.parent.currentItem }
            console.log(this.form)
        }
    },
    beforeDestroy() {
        this.$refs.ruleForm.resetFields()
    }
}
</script>

<style scoped>
.avatar-uploader>.ant-upload {
    width: 128px;
    height: 128px;
}

.ant-upload-select-picture-card i {
    font-size: 32px;
    color: #999;
}

.ant-upload-select-picture-card .ant-upload-text {
    margin-top: 8px;
    color: #666;
}
</style>