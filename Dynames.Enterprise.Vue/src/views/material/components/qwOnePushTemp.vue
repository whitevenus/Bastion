<template>
  <div>
    <a-form-model
      :rules="rules"
      ref="ruleForm"
      :model="form"
      :label-col="labelCol"
      :wrapper-col="wrapperCol"
    >
      <a-form-model-item
        :label="$t('message.txtManagement.tableTitle2')"
        prop="content_name"
      >
        <a-input
          :size="$globalSize"
          v-model="form.content_name"
          :maxLength="20"
          :placeholder="$t('message.txtManagement.tableTitle2')"
        />
      </a-form-model-item>

      <a-form-model-item
        :label="$t('message.txtManagement.content')"
        prop="content"
      >
        <div style="position: relative">
          <a-textarea
            :size="$globalSize"
            v-model="form.content"
            :rows="6"
            style="resize: none"
          />
        </div>
      </a-form-model-item>
      <a-form-model-item
        :label="$t('message.wecomImageMgt.title1')"
        prop="fileId"
      >
        <a-select
          v-model="form.fileId"
          :size="$globalSize"
          :options="mediaOpt"
          :loading="mediaLoading"
        ></a-select>
      </a-form-model-item>
      <a-form-model-item :label="$t('message.wecomImageMgt.type')" prop="type">
        <a-select
          v-model="form.jumpType"
          allowClear
          @change="handleTypeChange"
          :size="$globalSize"
          :options="typeOptions"
        ></a-select>
      </a-form-model-item>
      <template v-if="form.jumpType === '1'">
        <a-form-model-item
          :label="$t('message.wecomImageMgt.link')"
          prop="link"
        >
          <a-input :size="$globalSize" v-model="form.link" />
        </a-form-model-item>
        <a-form-model-item
          :label="$t('message.wecomImageMgt.linkImage')"
          prop="linkImage"
        >
          <a-select
            v-model="form.linkImage"
            :size="$globalSize"
            :options="linkImageOptions"
          ></a-select>
        </a-form-model-item>
      </template>
      <template v-if="form.jumpType === '2'">
        <!-- 小程序链接、小程序头像和小程序图片 -->
        <a-form-model-item
          :label="$t('message.wecomImageMgt.miniLink')"
          prop="link"
        >
          <a-input v-model="form.link" :size="$globalSize"></a-input>
        </a-form-model-item>
        <a-form-model-item
          :label="$t('message.wecomImageMgt.miniAvatar')"
          prop="miniAvatar"
        >
          <a-select
            v-model="form.miniAvatar"
            :size="$globalSize"
            :options="miniAvatarOptions"
          ></a-select>
        </a-form-model-item>
        <a-form-model-item
          :label="$t('message.wecomImageMgt.miniImage')"
          prop="linkImage"
        >
          <a-select
            v-model="form.linkImage"
            :size="$globalSize"
            :options="miniImageOptions"
          ></a-select>
        </a-form-model-item>
      </template>
      <a-form-model-item
        :label="$t('message.wecomImageMgt.titleDesc')"
        prop="contentValue.decs"
        v-if="form.link && form.jumpType === '1'"
      >
        <a-textarea
          :rows="6"
          :size="$globalSize"
          style="resize: none"
          v-model="form.contentValue.decs"
        />
      </a-form-model-item>
    </a-form-model>
    <text-library-select-modal
      ref="selectTextModalRef"
      @changeCopyWrite="syncText"
    ></text-library-select-modal>
  </div>
</template>

<script>
import utils from "@/utils";
import textLibrarySelectModal from "@/views/material/components/textLibrarySelectModal";
import wecomListService from "@/interface/pages/Wecom/wecom";

export default {
  name: "SmsAndAppPushTemp",
  components: {
    textLibrarySelectModal,
  },
  inject: {
    parent: {
      from: "parent",
    },
    changePreviewItem: {
      from: "changePreviewItem",
      default: () => {},
    },
  },
  props: {
    channel: String,
  },
  data() {
    return {
      loading: false,
      labelCol: {
        span: localStorage.getItem("i18n").startsWith("zh") ? 6 : 5,
      },
      wrapperCol: {
        span: localStorage.getItem("i18n").startsWith("zh") ? 16 : 16,
      },
      form: {
        content_name: "",
        content: "",
        link: "",
        fileId: "",
        miniAvatar: "",
        linkImage: "",
        contentValue: { decs: "" },
      },
      channelKey: this.channel,
      rules: {
        content_name: [
          {
            required: true,
            message: this.$t("message.strategyStore.pleaseEnterName"),
            trigger: "blur",
          },
        ],
        content: [
          {
            required: true,
            message: this.$t("message.strategyStore.pleaseEnterContent"),
            trigger: "blur",
          },
        ],
        link: [
          {
            required: true,
            message: this.$t("message.strategyStore.pleaseEnterLink"),
            trigger: "blur",
          },
        ],
        linkImage: [
          {
            required: true,
            message: this.$t("message.strategyStore.pleaseEnterLinkImage"),
            trigger: "blur",
          },
        ],
        miniAvatar: [
          {
            required: true,
            message: this.$t("message.strategyStore.pleaseEnterMiniAvatar"),
            trigger: "blur",
          },
        ],
        miniImage: [
          {
            required: true,
            message: this.$t("message.strategyStore.pleaseEnterMiniImage"),
            trigger: "blur",
          },
        ],
        "contentValue.decs": [
          {
            required: true,
            message: this.$t("message.wecomImageMgt.descPl"),
            trigger: "blur",
          },
        ],
      },
      mediaOpt: [],
      typeOptions: [
        {
          value: "1",
          label: "链接+文案",
        },
        {
          value: "2",
          label: "小程序+文案",
        },
      ],
      linkImageOptions: [],
      miniAvatarOptions: [],
      miniImageOptions: [],
      mediaLoading: false,
    };
  },
  watch: {
    channel(v) {
      this.channelKey = v;
    },
    form: {
      handler(v) {
        const item = this.mediaOpt.find((item) => item.fileId === v.fileId);
        this.changePreviewItem &&
          this.changePreviewItem({
            type: this.channelKey,
            detail: v.content,
            ossUrl: item ? item.ossUrl : "",
            titleDesc: v.contentValue.decs || "",
          });
      },
      deep: true,
      immediate: true,
    },
  },
  methods: {
    async getWecomMediaOptions(type, optionsName) {
      try {
        this.mediaLoading = true;
        const { data: res } = await wecomListService.getWecomMediaOptions(
          this,
          { params: { jumpType: type } }
        );

        if (res.code == 200) {
          this[optionsName] = res.data.map((item) => {
            return {
              ...item,
              label: item.title,
              value: item.fileId,
            };
          });
        } else {
          this.$message.error(res.message);
        }
        this.mediaLoading = false;
      } catch (err) {
        console.log(err);
        this.mediaLoading = false;
      }
    },
    syncText(v) {
      this.form.content = v;
    },
    formValidate() {
      let data;
      return new Promise((resolve, reject) => {
        this.$refs.ruleForm.validate((valid) => {
          if (!valid) {
            reject(new Error("form  error "));
            return;
          }
          data = { ...this.form };
          resolve({ ...data });
        });
      });
    },
    handleTypeChange(v) {
      this.form.linkImage = "";
      this.form.miniAvatar = "";
      this.form.miniImage = "";
      this.form.link = "";
      this.form.contentValue.decs = "";
    },
  },
  created() {
    this.getWecomMediaOptions("1", "mediaOpt");
    this.getWecomMediaOptions("2", "linkImageOptions");
    this.getWecomMediaOptions("3", "miniImageOptions");
    this.getWecomMediaOptions("4", "miniAvatarOptions");
    this.$nextTick(() => {
      if (this.parent.currentItem) {
        this.form = {
          ...this.parent.currentItem,
          fileId: this.parent.currentItem.media_id,
          contentValue: this.parent.currentItem.content_value,
          jumpType: this.parent.currentItem.msg_type,
          miniAvatar: this.parent.currentItem.min_head_img_id,
          linkImage: this.parent.currentItem.link_img_url_id,
        };
      }
    });
  },
  mounted() {
    utils.languageChange(
      this,
      { labelCol: 8, wrapperCol: 16 },
      { labelCol: 6, wrapperCol: 16 }
    );
  },
  beforeDestroy() {
    this.$refs.ruleForm.resetFields();
  },
};
</script>

<style scoped></style>
