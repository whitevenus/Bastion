<template>
  <div>
    <!--  header-->
    <a-page-header style="width: 105%; margin-left: -20px" title="">
      <template slot="tags">
        <a-breadcrumb>
          <a-breadcrumb-item href="">
            <a-icon type="safety-certificate" />
            <span>{{ $t("message.txtManagement.title1") }}</span>
          </a-breadcrumb-item>
          <a-breadcrumb-item href="">
            <a-icon type="user-add" />
            <span>{{ $t("message.couponManagement.title1") }}</span>
          </a-breadcrumb-item>
        </a-breadcrumb>
      </template>
    </a-page-header>
    <div class="page-title" style="margin-bottom: 20px">{{ $t("message.couponManagement.title1") }}</div>


    <!-- <div class="search">
      <a-card>
        <a-row :gutter="32">
          <a-col class="gutter-row" :span="6">
            <a-input :size="$globalSize" :placeholder="$t('message.couponCenter.couponID')"
              v-model="searchForm.coupon_id" allowClear>
              <div slot="addonBefore">
                {{ $t("message.couponCenter.couponID") }}：
              </div>
            </a-input>
          </a-col>
          <a-col class="gutter-row" :span="6" style="line-height: 32px">
            <a-input :size="$globalSize" :placeholder="$t('message.couponCenter.couponType')"
              v-model="searchForm.coupon_name" allowClear>
              <div slot="addonBefore">
                {{ $t("message.couponCenter.couponType") }}：
              </div>
            </a-input>
          </a-col>
          <a-col class="gutter-row" :span="6">
            {{ $t("message.commonUsage.status") }}：
            <a-select :size="$globalSize" style="width:80%;" :placeholder="$t('message.commonUsage.status')"
              v-model="searchForm.coupon_type" allowClear>
              <a-select-option value="1">
                {{ $t("message.commonUsage.valid") }}
              </a-select-option>
              <a-select-option value="0">
                {{ $t("message.commonUsage.invalid") }}
              </a-select-option>
            </a-select>
          </a-col>
          <a-col class="gutter-row" :span="6">
            <a-button :size="$globalSize" style="float: right; width: 120px;" type="primary" :loading="searchLoading"
              :disabled="searchLoading" @click="getCouponList">
              {{ $t("message.userManagement.searchBtn1") }}
            </a-button>
          </a-col>
        </a-row>
      </a-card>
    </div> -->

    <div class="flex justify-content-end align-items-center grid-gap-16">
      <a-button :size="$globalSize" type="primary" @click="showEditSceneDialog">
        {{ $t("message.couponCenter.uploadCoupon") }}
      </a-button>

      <!-- <a-button :size="$globalSize" @click="downloadTemplate">
        {{ $t("message.blackAndWhiteList.downloadTemplate") }}
      </a-button> -->

    </div>

    <!-- table card   -->
    <div class="content">
      <a-card>
        <a-table :columns="fields" :data-source="couponList" rowKey="user_id" :loading="searchLoading"
          :pagination="false">
          <template align="center" slot="action" slot-scope="text, record, index">
            <div style="
                    display: flex;
                    justify-content: center;
                    grid-gap: 8px;
                    align-items: center;
                  ">
              <a-tooltip placement="top">
                <template slot="title">
                  <span>{{ $t("message.commonUsage.edit") }}</span>
                </template>
                <a-button type="primary" shape="circle" class="edit-btn-icon" @click="showEditSceneDialog(record)" />
              </a-tooltip>
                <a-switch
                  :checked="getSwitchStatus(record.status)"
                  :title="getStatusTitle(record.status)"
                  @change="handleStatusChange(record, index, $event)" />
            </div>

          </template>
          <template slot="startAndEndDate" slot-scope="text,record">
            {{ record.coupon_start_date + ' - ' +
              record.coupon_end_date }}
          </template>
        </a-table>
        <my-pagination ref="myPaginationRef" @change="getCouponList" :total="totalCount"
          style="padding-top: 20px"></my-pagination>
      </a-card>
      <a-modal :title="isEdit ? $t('message.coupon.editTitle') : $t('message.coupon.createTitle')" :visible="visible" :confirm-loading="modalLoading" :destroyOnClose="true" @ok="handleOk" @cancel="handleCancel">
        <a-form-model :label-col="labelCol" :wrapper-col="wrapperCol" :model="form" :rules="formRules" ref="form">
          <a-form-model-item :label="$t('message.coupon.id')" prop="coupon_id">
            <a-input v-model="form.coupon_id" :disabled="isEdit" />
          </a-form-model-item>
          <a-form-model-item :label="$t('message.coupon.name')" prop="coupon_name">
            <a-input v-model="form.coupon_name" />
          </a-form-model-item>
          <a-form-model-item :label="$t('message.coupon.type')" prop="coupon_type">
            <a-select v-model="form.coupon_type">
              <a-select-option value="Coupon">{{ $t('message.coupon.typeCoupon') }}</a-select-option>
            </a-select>
          </a-form-model-item>
          <a-form-model-item :label="$t('message.coupon.validity')" prop="coupon_date">
            <a-range-picker
              style="width: 100%"
              v-model="form.coupon_date"
              format="YYYY-MM-DD"
              value-format="YYYY-MM-DD"
            />
          </a-form-model-item>
        </a-form-model>
      </a-modal>
    </div>
  </div>
</template>
<script>
import MyPagination from "@/components/MyPagination";
import couponService from "@/interface/pages/Coupon/Coupon";
import utils from "@/utils";
export default {
  name: "UserMgt",
  components: {
    MyPagination,
  },
  mounted() {
    utils.languageChange(this, { labelCol: 9, wrapperCol: 14 }, { labelCol: 5, wrapperCol: 12 })

  },
  computed: {
  },
  data() {
    return {
      // 状态常量
      STATUS: {
        DISABLED: 0,
        ENABLED: 1
      },

      labelCol: {
        span: localStorage.getItem('i18n').startsWith('zh') ? 6 : 9
      },
      wrapperCol: {
        span: localStorage.getItem('i18n').startsWith('zh') ? 16 : 14
      },
      totalCount: 0,
      searchForm: {
        coupon_id: "",
        coupon_name: "",
        coupon_type: "",
      },
      couponList: [],
      searchLoading: false,
      modalLoading: false,
      fields: [
        {
          dataIndex: "coupon_id",
          title: () => this.$t("message.couponCenter.couponID"),
          align: "left",
        },
        {
          dataIndex: "coupon_name",
          title: () => this.$t("message.couponCenter.couponName"),
          align: "left",
        },
        {
          dataIndex: "coupon_type",
          title: () => this.$t("message.couponCenter.couponType"),
          align: "left",
          width: 120,
        },
        {
          dataIndex: "status",
          title: () => this.$t("message.commonUsage.status"),
          align: "left",
          width: 90,
          slotscopedSlots: { customRender: "status" },
          customRender: (text, record) => {
            return this.getStatusText(record.status);
          }
        },
        {
          title: () => this.$t("message.couponCenter.couponExpirationDate"),
          align: "left",
          scopedSlots: {
            customRender: 'startAndEndDate'
          }
        },
        {
          dataIndex: "created_at",
          title: () => this.$t("message.userManagement.tableTitle5"),
          align: "left",
        },
        {
          dataIndex: "updated_at",
          title: () => this.$t("message.userManagement.tableTitle7"),
          align: "left",
        },
        {
          dataIndex: "action",
          title: () => this.$t("message.userManagement.tableAction"),
          width: 100,
          align: "center",
          scopedSlots: { customRender: "action" },
        },
      ],

      visible: false,
      isEdit: false,
      currentRecord: {},
      form: {
        coupon_id: '',
        coupon_name: '',
        coupon_type: '',
        coupon_date: []
      },
      formRules: {
        coupon_id: [{ required: true, message: '请输入优惠券ID' }],
        coupon_name: [{ required: true, message: '请输入优惠券名称' }],
        coupon_type: [{ required: true, message: '请选择优惠券类型' }],
        coupon_date: [{ required: true, message: '请选择有效期' }]
      }
    };
  },
  methods: {
    showEditSceneDialog(record = {}) {
      this.isEdit = !!record.coupon_id;
      this.currentRecord = record;
      this.form = this.transformRecordToForm(record);
      this.visible = true;
    },
    getEmptyForm() {
      return {
        coupon_id: '',
        coupon_name: '',
        coupon_type: '',
        coupon_date: []
      };
    },

    // 数据转换方法
    transformRecordToForm(record) {
      return {
        coupon_id: record.coupon_id || '',
        coupon_name: record.coupon_name || '',
        coupon_type: record.coupon_type || '',
        coupon_date: (record.coupon_start_date && record.coupon_end_date)
          ? [record.coupon_start_date, record.coupon_end_date]
          : []
      };
    },
    async handleOk() {
      const valid = await this.$refs.form.validate();
      if (!valid) return;
      this.modalLoading = true;
      try {
        const [start, end] = Array.isArray(this.form.coupon_date) ? this.form.coupon_date : [];
        const params = {
          coupon_id: (this.form.coupon_id || '').trim(),
          coupon_name: (this.form.coupon_name || '').trim(),
          coupon_type: this.form.coupon_type,
          coupon_start_date: start || this.currentRecord.coupon_start_date || '',
          coupon_end_date: end || this.currentRecord.coupon_end_date || ''
        };

        if (this.isEdit) {
          await this.updateCoupon({ ...params, id: this.currentRecord.id });
        } else {
          await this.createCoupon(params);
        }
        this.visible = false;
        await this.getCouponList(); // 刷新列表
      } catch (error) {
        console.error('操作失败:', error);
        this.$message.error(this.isEdit ? '更新失败' : '创建失败');
      } finally {
        this.modalLoading = false;
      }
    },

    async createCoupon(data) {
      const { data: res } = await couponService.createCoupon(this, { data });
      if (res.code == 200) {
        this.$message.success('创建成功');
      } else {
        throw new Error(res.message || '创建失败');
      }
    },

    async updateCoupon(data) {
      const { data: res } = await couponService.updateCoupon(this, { data });
      if (res.code == 200) {
        this.$message.success('更新成功');
      } else {
        throw new Error(res.message || '更新失败');
      }
    },
    handleCancel() {
      this.visible = false;
      if (this.$refs.form) {
        this.$refs.form.resetFields();
      }
      // 重置为初始空表单，避免残留数据
      this.form = this.getEmptyForm();
      this.currentRecord = {};
      this.isEdit = false;
    },
    async getCouponList() {
      try {
        this.searchLoading = true;
        const params = this.buildListParams();
        const { data: res } = await couponService.getCouponList(this, { params });

        if (res.code == 200) {
          this.couponList = res.data;
          this.totalCount = res.totalCount || 0;
        } else {
          throw new Error(res.message || '获取数据失败');
        }
      } catch (error) {
        console.error('获取优惠券列表失败:', error);
        this.$message.error(error.message || '获取数据失败');
        this.couponList = [];
        this.totalCount = 0;
      } finally {
        this.searchLoading = false;
      }
    },

    buildListParams() {
      return {
        ...this.searchForm,
        ...this.$refs.myPaginationRef.pagination,
      };
    },
    // 数据转换和状态管理方法
    getSwitchStatus(status) {
      return status === this.STATUS.ENABLED;
    },

    getStatusTitle(status) {
      return status === this.STATUS.ENABLED
        ? this.$t('message.commonUsage.valid')
        : this.$t('message.commonUsage.invalid');
    },

    getStatusText(status) {
      return status === this.STATUS.ENABLED
        ? this.$t('message.commonUsage.valid')
        : this.$t('message.commonUsage.invalid');
    },

    async handleStatusChange(record, index, checked) {
      try {
        const newStatus = checked ? this.STATUS.ENABLED : this.STATUS.DISABLED;
        const data = {
          coupon_id: record.coupon_id,
          status: newStatus,
          // 从表格行数据拼接开始与结束时间，若不存在则置空字符串
          coupon_start_date: record.coupon_start_date || '',
          coupon_end_date: record.coupon_end_date || ''
        };
        // 调用状态更新API
        const { data: res } = await couponService.updateCouponStatus(this, { data });

        if (res.code == 200) {
          // 更新本地数据
          this.$set(this.couponList, index, { ...record, status: newStatus });
          this.$message.success(res.data || '更新成功');
        } else {
          throw new Error(res.message || '更新失败');
        }
      } catch (error) {
        console.error('状态更新失败:', error);
        this.$message.error('更新失败');
        // 恢复原状态
        this.$forceUpdate();
      } finally {
        await this.getCouponList(); // 刷新列表
      }
    },
    showTime(value, formate) {
      let type = formate || "yyyy-MM-dd";
      if (typeof value == "undefined" || value == null || value == "") {
        return "-";
      }

      return utils.formatDate(new Date(value), type);
    },
    downloadTemplate() {
      window.open('模板文件的oss地址', '_blank')
    }
  }

};
</script>
