<template>
  <div>
    <a-page-header style="width: 105%; margin-left: -20px" title="">
      <template slot="tags">
        <a-breadcrumb>
          <a-breadcrumb-item href="">
            <a-icon type="rocket"/>
            <span>{{ $t('message.txtManagement.title1') }}</span>
          </a-breadcrumb-item>
          <a-breadcrumb-item href="">
            <a-icon type="book"/>
            <span>{{ $t("message.blackAndWhiteList.blackAndWhiteList") }}</span>
          </a-breadcrumb-item>
          <a-breadcrumb-item href="">
            <a-icon type="book"/>
            <span>{{
                pageType == 'import' ? $t("message.blackAndWhiteList.importList") : $t("message.blackAndWhiteList.deleteList")
              }}</span>
          </a-breadcrumb-item>
        </a-breadcrumb>
      </template>
    </a-page-header>
    <a-card style="min-height: calc(100vh - 141px);">
      <a-row>
        <a-col :md="{ span: 24 }" :lg="{ span: 8 }" :xl="{ span: 8 }" :xxl="{ span: 8 }">
          <a-form-model
              ref="addFormRef" :model="form" :labelCol="labelCol"
              :wrapperCol="wrapperCol" :rules="rules"
          >

            <a-form-model-item :label="$t('message.commonUsage.uploadFile')" prop="file">
              <div class="flex justify-space-between align-items-center w100">
                <a-upload
                    name="file"
                    :multiple="true"
                    action=""
                    :before-upload="beforeUpload"
                    @change="handleChange"
                >
                  <a-button  :size="$globalSize" >
                    <a-icon type="upload"/>
                    {{ $t("message.commonUsage.clickToUpload") }}
                  </a-button>
                </a-upload>
                <a-button  :size="$globalSize"  type="link" @click="downloadTemplate" :loading="downloadTemplateLoading">
                  {{ $t("message.blackAndWhiteList.downloadTemplate") }}
                </a-button>
              </div>
              <div v-if="fileTotal">{{ $t("message.blackAndWhiteList.title10") }}: {{ fileTotal }}</div>
            </a-form-model-item>
            </a-form-model>

        </a-col>
      </a-row>
      <a-divider></a-divider>
      <a-row>
        <a-col :md="{ span: 24 }" :lg="{ span: 8 }" :xl="{ span: 8 }" :xxl="{ span: 8 }">
          <div class="flex grid-gap-16 " v-if="!onlyView">
            <a-button  :size="$globalSize"  class="form-submit-btn"  :loading="confirmLoading" @click="submit">{{
                $t('message.commonUsage.save')
              }}
            </a-button>
            <a-button  :size="$globalSize"  class="form-cancel-btn"  @click="$emit('close')">{{
                $t('message.commonUsage.cancel')
              }}
            </a-button>
          </div>

          <div class="flex grid-gap-16 " v-if="onlyView">
            <a-button  :size="$globalSize"  class="form-cancel-btn"  @click="$emit('close')">{{
                $t('message.commonUsage.back')
              }}
            </a-button>
          </div>
        </a-col>
      </a-row>
    </a-card>
    <a-modal
        :title="$t('message.blackAndWhiteList.title12')"
        :visible="visible"
        :closable="false"
        :keyboard="false"
        :maskClosable="false"
        @cancel="handleCancel"
        :footer="null"
        centered
        :bodyStyle="{'padding-left':'24px'}"
    >
      <div v-if="result" class="confirm-modal-body w100 flex flex-direction-column grid-gap-16 justify-content-center align-items-center">
        <div>{{ $t('message.blackAndWhiteList.title14') }}:
          <span>{{ resultData.all_count }}</span>
        </div>
        <div>{{ $t('message.blackAndWhiteList.title15') }}:
          <span>{{ resultData.success_count }}</span>
        </div>
        <div>{{ $t('message.blackAndWhiteList.title16') }}:
          <span>{{ resultData.failed_count }}</span>
        </div>
      </div>
      <div v-else class="confirm-modal-body w100 flex justify-content-center grid-gap-16 flex-direction-column mt24">
        <div>{{ $t('message.blackAndWhiteList.title13') }}</div>
        <div>{{ $t('message.blackAndWhiteList.title8') }}:
          <span>{{ resultMsg }}</span>
        </div>
      </div>
      <div class="w100 flex justify-content-center grid-gap-16 mt24">
        <a-button  :size="$globalSize"  v-if="result" class="form-submit-btn"  @click="downloadErrorExcel" :loading="downloadErrorLoading">{{
            $t('message.blackAndWhiteList.title11')
          }}
        </a-button>
        <a-button  :size="$globalSize"  v-else class="form-submit-btn"  @click="visible = false">{{
            $t('message.commonUsage.edit')
          }}
        </a-button>
        <a-button  :size="$globalSize"  class="form-cancel-btn"  @click="$emit('close')">{{
            $t('message.commonUsage.back')
          }}
        </a-button>
      </div>
    </a-modal>

  </div>
</template>

<script>
import {formatDate} from "@/utils/formatUtils";
import MyPagination from "@/components/MyPagination";
import blackWhiteService from "@/interface/pages/blackWhiteList";
import moment from "moment";
import * as XLSX from 'xlsx';
import {saveFile} from "@/utils/common";

export default {
  name: "importList",
  components: {
    MyPagination
  },
  props: {
    pageType: {
      type: String,
      default: 'add'
    },
    curItem: {
      type: Object,
      default: () => {
      }
    }
  },
  computed: {
    onlyView() {
      return this.pageType === 'view'
    }
  },
  mounted() {

    utils.languageChange(this, {labelCol: 4, wrapperCol: 18}, {labelCol: 6, wrapperCol: 16})
},
  data() {
    let validateFile = (rule, value, callback) => {
      if (this.form.file) {
        callback()
      } else {
        callback(new Error(this.$t('message.commonUsage.uploadFile')))
      }
    }
    return {
      fileTotal: 0,
      result: true,
      resultData: {},
      resultMsg: '',
      visible: false,
      confirmLoading: false,
      loading: false,
      downloadTemplateLoading: false,
      downloadErrorLoading: false,
      form: {
        file: '',
      },
      strategyList: [],
      rules: {
        file: [
          {required: true, message: this.$t('message.commonUsage.uploadFile'), trigger: 'change', validator: validateFile},
        ],
      },
      totalCount: 0,
      spinning: false,
      groupList: [],
      labelCol: {
        span: localStorage.getItem('i18n').startsWith('zh') ? 4 : 8
      },
      wrapperCol: {
        span: localStorage.getItem('i18n').startsWith('zh') ? 18 : 16
      },
    }
  },
  methods: {
    formatDate,
    submit() {
      this.$refs.addFormRef.validate(valid => {
        if (!valid) return false
        if (this.pageType == 'import') {
          this.addList()
        } else {
          this.deleteList()
        }
      })
    },
    handleCancel(e) {
      this.visible = false;
    },
    async deleteList() {
      this.confirmLoading = true
      const data = {
        ...this.form,
        userId:localStorage.getItem('userId'),
      }
      delete data.date
      const {data: res} = await blackWhiteService.deleteByExcel(this, {data})
      if (res.code == 200) {
        this.result = true
        this.resultData = res.data
      } else {
        this.resultMsg = res.msg
        this.result = false
      }
      this.visible = true
      this.confirmLoading = false
    },
    async addList() {
      this.confirmLoading = true
      const data = {
        ...this.form,
        userId:localStorage.getItem('userId'),
      }
      delete data.date
      const {data: res} = await blackWhiteService.addByExcel(this, {data})
      if (res.code == 200) {
        this.result = true
        this.resultData = res.data
      } else {
        this.resultMsg = res.msg
        this.result = false
      }
      this.visible = true
      this.confirmLoading = false
    },
    async handleChange(info) {
      if(info.file){
        this.loading = true;
        this.form.file = info.file
        await blackWhiteService.uploadFile(this, {
          data: {
            file: info.file,
          },
        }).then(res => {
          if (res.data.code === "200") {
            this.fileTotal = res.data.data;
          } else {
            // this.$message.error(res.data.msg);
          }
        }).finally(() => {
          this.loading = false
        });
      }else{
        this.fileTotal = 0
      }
    },
    beforeUpload(file) {
      return false;
    },
    exportToXLSX () {
      const apiData = {
        header: ["手机号", "提醒", "邮件", "塞券", "企微", "订阅号", "媒体投放"],
        rows: [
          ["12689345453", 0, 0, 0, 0, 0, 0],
          ["12689345452", 1, 1, 1, 1, 1, 1]
        ]
      }
      // ① 创建工作簿（Workbook）
      const wb = XLSX.utils.book_new();

      // ② 将“表头+数据”合并为完整表格数据（表头占第一行，数据行紧随其后）
      const fullData = [apiData.header, ...apiData.rows];

      // ③ 创建工作表（Worksheet）：从二维数组生成表格
      const ws = XLSX.utils.aoa_to_sheet(fullData);

      // ④ 将工作表添加到工作簿，并命名工作表（如“用户配置”）
      XLSX.utils.book_append_sheet(wb, ws, "模板文件");

      // ⑤ 生成Excel文件并下载（文件名自定义，如“用户通知配置.xlsx”）
      XLSX.writeFile(wb, "模板文件.xlsx");
    },
    downloadTemplate() {
      this.exportToXLSX()
      //this.downloadTemplateLoading = true
      //blackWhiteService.downloadTemplateExcel(this, {}).then(res=>{
      //  saveFile(res,"模板文件.xlsx")
      //}).catch((err)=>{
      //  this.$message.error(err);
      //}).finally(()=>{
      //  this.downloadTemplateLoading = false
      //})
    },
     downloadErrorExcel() {
      this.downloadErrorLoading = true
      blackWhiteService.downloadErrorExcel(this, {data:{
        failedValueList:this.resultData.failed_value_list,
        }}).then(res=>{
        saveFile(res,"错误报告.xlsx")
      }).catch((err)=>{
        this.$message.error(err);
      }).finally(()=>{
        this.downloadErrorLoading = false
      })
    }
  }
}
</script>

<style scoped lang="less">
.confirm-modal-body {
  font-family: Source Han Sans;
  font-size: 14px;
  font-weight: 500;
  line-height: 24px;
  text-align: center;
  letter-spacing: 0em;
  color: rgba(0, 0, 0, 0.9);
}

.add-member-title {
  font-family: PingFang SC;
  font-size: 16px;
  font-weight: 500;
  line-height: 24px;
  letter-spacing: 0em;
  color: rgba(0, 0, 0, 0.9);
}

.form-sub-title {
  font-family: PingFang SC;
  font-size: 14px;
  font-weight: 500;
  line-height: 24px;
  letter-spacing: 0em;
  color: rgba(0, 0, 0, 0.6);
}


::v-deep .ant-modal-title {
  text-align: left;
}

</style>