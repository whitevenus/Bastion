<template>
    <div>
        <a-page-header style="width: 105%; margin-left: -20px" title="">
            <template slot="tags">
                <a-breadcrumb>
                    <a-breadcrumb-item href="">
                        <a-icon type="safety-certificate" />
                        <span>{{ $t("message.txtManagement.title1") }}</span>
                    </a-breadcrumb-item>
                    <a-breadcrumb-item href="">
                        <a-icon type="user-add" />
                        <span>{{ $t("message.wecomImageMgt.title1") }}</span>
                    </a-breadcrumb-item>
                </a-breadcrumb>
            </template>
        </a-page-header>
        <div class="page-title" style="margin-bottom: 20px">{{ $t("message.wecomImageMgt.title1") }}</div>


        <div class="search">
            <a-card>
                <a-row :gutter="32">
                    <a-col class="gutter-row" :span="6">
                        <a-input :size="$globalSize" :placeholder="$t('message.wecomImageMgt.title2')"
                            v-model="searchForm.fileId" allowClear>
                            <div slot="addonBefore">
                                {{ $t("message.wecomImageMgt.title2") }}：
                            </div>
                        </a-input>
                    </a-col>
                    <a-col class="gutter-row" :span="6" style="line-height: 32px">
                        <a-input :size="$globalSize" :placeholder="$t('message.wecomImageMgt.title3')"
                            v-model="searchForm.title" allowClear>
                            <div slot="addonBefore">
                                {{ $t("message.wecomImageMgt.title3") }}：
                            </div>
                        </a-input>
                    </a-col>
                    <a-col class="gutter-row" :span="6">

                    </a-col>
                    <a-col class="gutter-row" :span="6">
                        <a-button :size="$globalSize" style="float: right; width: 120px;" type="primary"
                            :loading="tableLoading" :disabled="tableLoading" @click="getWecomList">
                            {{ $t("message.userManagement.searchBtn1") }}
                        </a-button>
                    </a-col>
                </a-row>
            </a-card>
        </div>

        <div class="flex justify-content-end align-items-center grid-gap-16">
            <a-button :size="$globalSize" type="primary" @click="showUploadModal">
                {{ $t("message.wecomImageMgt.title5") }}
            </a-button>

        </div>

        <!-- table card   -->
        <div class="content">
            <a-card>
                <a-table class="components-table-demo-nested" :columns="tableColumns" style="margin-top: 35px"
                    rowKey="id" :data-source="tables" :pagination="false" :loading="tableLoading" :scroll="{ x: 1000 }"
                    :customHeaderCell="{ backgroundColor: '#fbbe00' }">
                    <template slot="content" slot-scope="text">
                        <my-button type="primary" style="width: 96px;" @click="showInfoDialog(text)">{{
                            $t('message.commonUsage.preview') }}
                            >
                        </my-button>
                    </template>


                    <template slot="action" slot-scope="text, record">
                        <a-button type="primary" class="delete-btn-icon" shape="circle" @click="deleteWecom(record)" />
                    </template>
                </a-table>
                <my-pagination ref="myPaginationRef" @change="getWecomList" :total="totalCount"></my-pagination>
            </a-card>
        </div>
        <a-modal :visible="isPreview" width="800px" :body-style="{ padding: '48px' }" :footer="null"
            @cancel="isPreview = false">
            <img :alt="previewUrl" style="width: 100%" :src="previewUrl" />
        </a-modal>
        <!-- 弹窗关闭后重置form-->
        <a-modal :visible="showUpload" width="800px" :title="$t('message.wecomImageMgt.title5')"
            :body-style="{ padding: '48px' }" @cancel="showUpload = false">
            <template slot="footer">
                <a-button :size="$globalSize" @click="showUpload = false">
                    {{ $t('message.commonUsage.cancel') }}
                </a-button>
                <my-button :size="$globalSize" type="primary" @click="saveImage" :loading="saveLoading">
                    {{ $t('message.commonUsage.save') }}
                </my-button>
            </template>
            <a-form-model :rules="rules" ref="ruleForm" :model="form" :label-col="labelCol" :wrapper-col="wrapperCol">
                <a-form-model-item :label="$t('message.wecomImageMgt.title3')" prop="title">
                    <a-input :size="$globalSize" v-model="form.title"
                        :placeholder="$t('message.wecomImageMgt.title3')" />
                </a-form-model-item>
                <a-form-model-item :label="$t('message.wecomImageMgt.imageType')" prop="url_type">
                    <a-select v-model="form.url_type" :size="$globalSize" :options="typeOptions"
                    ></a-select>
                </a-form-model-item>
                <a-form-model-item :label="$t('message.wecomImageMgt.title5')" prop="ossUrl">
                    <a-upload accept="" name="file" class="avatar-uploader" :multiple="false" :show-upload-list="false"
                        action="#" list-type="picture-card" :before-upload="beforeUpload" :disabled="uploading"
                        @change="handleChange">
                        <img v-if="form.ossUrl" :src="form.ossUrl" alt="avatar" width="400" height="400" />
                        <div v-else>
                            <a-icon :type="uploading ? 'loading' : 'plus'" />
                            <div class="ant-upload-text">
                                Upload
                            </div>
                        </div>
                    </a-upload>
                </a-form-model-item>
            </a-form-model>

        </a-modal>
    </div>
</template>
<script>
import MyPagination from "@/components/MyPagination";
import wecomListService from "@/interface/pages/Wecom/wecom.js";
import contentListService from "@/interface/pages/TxtManagement/contentListService";

import MyButton from "@/components/MyButton/index";
import utils from "@/utils";

export default {
    name: "WecomMgt",
    components: {
        MyPagination,
        MyButton
    },
    mounted() {
        utils.languageChange(this, { labelCol: 8, wrapperCol: 16 }, { labelCol: 6, wrapperCol: 16 })
    },
    computed: {
    },
    data() {
        return {
            tables: [],
            totalCount: 0,
            tableLoading: false,
            tableColumns: [
                {
                    dataIndex: "fileId",
                    key: "fileId",
                    title: () => this.$t("message.wecomImageMgt.title2"),
                    align: "center",
                    width: 350
                },
                {
                    dataIndex: "title",
                    key: "title",
                    title: () => this.$t("message.wecomImageMgt.title3"),
                    align: 'center',
                    width: 100
                },
                {
                    dataIndex: "ossUrl",
                    key: "ossUrl",
                    title: () => this.$t("message.wecomImageMgt.title4"),
                    align: 'center',
                    scopedSlots: { customRender: "content" },
                    width: 120
                },

                {
                    dataIndex: "action",
                    key: "action",
                    title: () => this.$t('message.txtManagement.tableTitle7'),
                    align: 'center',
                    width: 150,
                    fixed: 'right',
                    scopedSlots: { customRender: "action" }
                }
            ],
            searchForm: {},
            isPreview: false,
            previewUrl: {},
            showUpload: false,
            form: {
                title: '',
                ossUrl: '',
                fileId: '',
                file: ''
            },
            rules: {
                title: [{ required: true, message: this.$t('message.wecomImageMgt.title3'), trigger: 'blur' }],
                ossUrl: [{ required: true, message: this.$t('message.wecomImageMgt.title5'), trigger: 'blur' }],
                url_type: [{ required: true, message: this.$t('message.wecomImageMgt.imageType'), trigger: 'blur' }],
            },
            labelCol: {
                span: localStorage.getItem('i18n').startsWith('zh') ? 6 : 5
            },
            wrapperCol: {
                span: localStorage.getItem('i18n').startsWith('zh') ? 16 : 16
            },
            uploading: false,
            saveLoading: false,
            typeOptions: [
                {
                    value: '1',
                    label: '文案图片'
                },
                {
                    value: '2',
                    label: '链接图片'
                },
                {
                    value: '3',
                    label: '小程序图片'
                },
                {
                    value: '4',
                    label: '小程序头像'
                }
            ],
            maxSize: 9.9,
            allowImageTypes: ['image/jpeg', 'image/png', 'image/gif', 'image/jpg'] // 规范变量名
        }
    },
    methods: {
        async getWecomList() {
            try {
                this.tableLoading = true;
                const { data: res } = await wecomListService.getWecomMediaList(this, {
                    params: {
                        ...this.searchForm,
                        ...this.$refs.myPaginationRef.pagination
                    }
                })
                if (res.code == 200) {
                    this.tables = res.data;
                    this.totalCount = res.totalCount;
                } else {
                    this.$message.error(res.message)
                }
                this.tableLoading = false;
            } catch (err) {
                this.tableLoading = false;
            }
        },
        showInfoDialog(text) {
            this.previewUrl = text
            this.isPreview = true;
        },
        showUploadModal() {
            this.showUpload = true;
            this.form = {
                title: '',
                ossUrl: '',
                fileId: '',
                file: ''
            }
        },
        deleteWecom(record) {
            var that = this;
            this.$confirm({
                title: this.$t("message.commonUsage.delete"),
                okText: this.$t("message.commonUsage.delete"),
                okType: "primary",
                cancelText: this.$t("message.commonUsage.cancel"),
                onOk() {
                    return new Promise((resolve, reject) => {
                        let body = { id: record.fileId };
                        wecomListService
                            .deleteWecomMedia(that, { data: body })
                            .then((response) => {
                                let res = response.data;
                                if (res.code == 200) {
                                    that.$message.success(res.message);
                                    that.getWecomList();
                                    resolve();
                                } else {
                                    that.$message.error(res.message);
                                    reject();
                                }
                            })
                            .catch((error) => {
                                console.log("查询失败！" + error);
                                reject();
                            });
                    });
                },
                onCancel() {
                    that.$message.warning(that.$t("message.txtManagement.txtMgtMsg4"));
                },
            });

        },
        async handleChange(info) {
            if (info.file) {
                this.uploading = true;
                this.form.file = info.file
                await contentListService.updWecomMedia(this, {
                    data: {
                        file: info.file,
                        title: this.form.title
                    },
                }).then(res => {
                    if (res.data.code === "200") {
                        this.form.ossUrl = res.data.data.ossUrl;
                        this.form.fileId = res.data.data.fileId;

                    } else {
                        this.$message.error(res.data.msg);
                    }
                }).finally(() => {
                    this.uploading = false
                });
            } else {
                this.form.ossUrl = ''
            }
        },
        beforeUpload(file){
            return new Promise((resolve, reject) => {
                // 1. 格式校验（兼容部分浏览器非标 MIME 类型，补充后缀校验）
                const fileExt = file.name.slice(file.name.lastIndexOf('.') + 1).toLowerCase();
                const allowExts = ['jpg', 'jpeg', 'png', 'gif'];
                if (!this.allowImageTypes.includes(file.type) && !allowExts.includes(fileExt)) {
                this.$message.warning("仅支持 JPG/JPEG/PNG/GIF 格式的图片");
                reject(new Error("图片格式不支持")); // 拒绝上传，阻断流程
                return;
                }

                // 2. 大小校验（1MB = 1024*1024 = 1048576 字节）
                const fileSizeMB = file.size / 1024 / 1024;
                if (this.maxSize > 0 && fileSizeMB > this.maxSize) {
                this.$message.warning(`单张图片最大不超过 10MB（当前文件大小：${fileSizeMB.toFixed(2)}MB）`);
                reject(new Error(`文件大小超过10MB`)); // 拒绝上传，阻断流程
                return;
                }

                // 3. 所有校验通过，允许上传
                resolve(file);
            });
        },
        saveImage() {
            this.$refs.ruleForm.validate(async (valid) => {
                if (!valid) return false
                try {
                    let obj = {
                        ...this.form
                    }
                    delete obj.file
                    this.saveLoading = true
                    const { data: res } = await wecomListService.addWecomMedia(this, {
                        data: obj
                    })
                    if (res.code == '200') {
                        this.$message.success(res.message)
                        this.showUpload = false
                        this.getWecomList()
                    }
                    else {
                        this.$message.error(res.message)
                    }
                    this.saveLoading = false
                } catch (e) {
                    console.log(e)
                    this.saveLoading = false
                }
            })
        }
    }
}
</script>