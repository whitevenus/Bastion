<template>
  <div>
    <a-page-header style="width: 105%; margin-left: -20px" title="">
      <template slot="tags">
        <a-breadcrumb>
          <a-breadcrumb-item href="">
            <a-icon type="message" />
            <span>{{ $t("message.strategyPushMgt.DelivStrat") }}</span>
          </a-breadcrumb-item>
          <a-breadcrumb-item href="">
            <a-icon type="upload" />
            <span>上传策略</span>
          </a-breadcrumb-item>
        </a-breadcrumb>
      </template>
    </a-page-header>
    <div class="page-title">上传策略</div>
    <a-spin :spinning="spinning">
      <a-card style="margin-top: 30px">
        <a-card style="margin-top: 20px">
          <a-form-model ref="ruleForm">
            <a-form-model-item>
              <a-upload-dragger
                accept=".xlsx,.xls"
                name="file"
                :multiple="false"
                :before-upload="beforeUpload"
                @change="handleChange"
                :remove="removeFile"
                :file-list="fileList"
                class="upload-dragger"
              >
                <p class="ant-upload-drag-icon">
                  <a-icon type="inbox" style="color: #d46910" />
                </p>
                <p class="ant-upload-text">
                  <span style="color: blue">点击或拖拽文件</span>到此区域上传
                </p>
                <p class="ant-upload-text">
                  <span style="color: orangered; font-size: 14px">支持 Excel 格式文件（.xlsx, .xls），文件大小不超过 10MB</span>
                </p>
              </a-upload-dragger>
            </a-form-model-item>
          </a-form-model>
          <div
            style="
              width: 100%;
              display: flex;
              justify-content: flex-end;
              grid-gap: 10px;
            "
          >
            <a-button :size="$globalSize" @click="goBack">
              {{ $t("message.commonUsage.back") }}
            </a-button>
            <a-button :size="$globalSize" @click="downloadTemplate">
              {{ $t("message.commonUsage.downloadTemplate") }}
            </a-button>
            <a-button
              :size="$globalSize"
              type="primary"
              :loading="uploadLoading"
              @click="uploadFile"
              style="
                float: right;
                min-width: 100px;
                margin-bottom: 20px;
              "
            >
              {{ $t("message.commonUsage.upload") }}
            </a-button>
          </div>
        </a-card>
      </a-card>
    </a-spin>
  </div>
</template>

<script>
import launchStrategyService from "@/interface/pages/Strategy/launchStrategyService";

export default {
  name: "UploadStrategy",
  data() {
    return {
      spinning: false,
      uploadLoading: false,
      fileList: [],
      uploadFile_: null,
    };
  },
  methods: {
    beforeUpload(file) {
      const isValidType = [
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        "application/vnd.ms-excel"
      ].includes(file.type) || file.name.endsWith(".xlsx") || file.name.endsWith(".xls");

      if (!isValidType) {
        this.$message.error("请上传 Excel 文件！");
        return false;
      }

      const isLt10M = file.size / 1024 / 1024 < 10;
      if (!isLt10M) {
        this.$message.error("文件大小不能超过 10MB！");
        return false;
      }

      this.uploadFile_ = file;
      return false;
    },
    handleChange(info) {
      let fileList = [...info.fileList];
      fileList = fileList.slice(-1);
      this.fileList = fileList;
    },
    removeFile() {
      this.fileList = [];
      this.uploadFile_ = null;
    },
    async uploadFile() {
      if (!this.uploadFile_) {
        this.$message.warning("请先选择文件");
        return;
      }

      this.uploadLoading = true;
      try {
        const { data: res } = await launchStrategyService.uploadStrategyList(this, {
          data: { file: this.uploadFile_ }
        });

        if (res.code == "200") {
          this.$message.success(res.message || "文件上传成功");
          this.fileList = [];
          this.uploadFile_ = null;
          // 延迟跳转回列表页
          setTimeout(() => {
            this.$router.push("/strategy/mgmt/mgmtStrategy");
          }, 1500);
        } else {
          this.$message.error(res.message || "文件上传失败");
        }
      } catch (error) {
        console.error("上传失败:", error);
        this.$message.error("文件上传失败，请重试");
      } finally {
        this.uploadLoading = false;
      }
    },
    async downloadTemplate() {
      try {
        const { data: res } = await launchStrategyService.downloadImportTemplate(this, {});
        
        // 创建下载链接
        const blob = new Blob([res], { 
          type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' 
        });
        const url = window.URL.createObjectURL(blob);
        const link = document.createElement('a');
        link.href = url;
        link.download = '策略导入模板.xlsx';
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
        window.URL.revokeObjectURL(url);
        
        this.$message.success("模板下载成功");
      } catch (error) {
        console.error("下载模板失败:", error);
        this.$message.error("模板下载失败，请重试");
      }
    },
    goBack() {
      this.$router.go(-1);
    },
  },
};
</script>

<style scoped lang="less">
.page-title {
  font-size: 20px;
  font-weight: bold;
  margin-bottom: 20px;
}

.black-color {
  color: #000;
  font-weight: 500;
}

.upload-dragger {
  /deep/ .ant-upload.ant-upload-drag {
    height: 250px;
    display: flex;
    align-items: center;
    justify-content: center;
  }
}
</style>
