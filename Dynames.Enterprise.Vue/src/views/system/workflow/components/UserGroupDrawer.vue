<template>
  <a-drawer
    :visible="visible"
    width="600px"
    destroyOnClose
    @close="handleCancel"
  >
    <template slot="title">
      <div>{{ $t('message.userGroupList.audience') }}</div>
    </template>
    <div>
      <a-form-model :model="form" :label-col="labelCol" :wrapper-col="wrapperCol" ref="formRef">
        <a-form-model-item
          prop="segment_id"
          :rules="{
            required: true,
            message: $t('message.strategyManagement.SelectTargetAudience'),
            trigger: 'change'
          }"
        >
          <span slot="label">{{ $t('message.strategyManagement.TargetAud') }}</span>
          <a-select
            :size="$globalSize"
            v-model="form.segment_id"
            show-search
            placeholder="Select a person"
            option-filter-prop="children"
            :filter-option="filterOption"
            @change="handleSegmentChange"
          >
            <a-select-option
              v-for="item in peoples"
              :key="item.value"
              :value="item.value"
              :title="item.value"
            >
              {{ item.label }} ({{ item.value }})
            </a-select-option>
          </a-select>
        </a-form-model-item>

        <a-form-model-item>
          <span slot="label" class="no-required-text">
            {{ $t('message.userAnalysis.numberOfPeople') }}
          </span>
          {{ form.user_total_count }}
        </a-form-model-item>
      </a-form-model>
    </div>

    <div class="drawer-footer">
      <a-button :size="$globalSize" @click="handleCancel">
        {{ $t('message.commonUsage.cancel') }}
      </a-button>
      <a-button
        :size="$globalSize"
        type="primary"
        style="margin-left: 8px;"
        @click="handleOk"
        :loading="loading"
      >
        {{ $t('message.commonUsage.save') }}
      </a-button>
    </div>
  </a-drawer>
</template>

<script>
import userGroupListService from '@/interface/pages/UserGroup/userList';

export default {
  name: 'UserGroupDrawer',
  data() {
    return {
      visible: false,
      loading: false,
      peoples: [],
      form: {
        segment_id: undefined,
        segment_name: '',
        user_total_count: 0,
      },
      labelCol: { span: 5 },
      wrapperCol: { span: 19 },
    };
  },
  mounted() {
    this.fetchUserGroups();
  },
  methods: {
    show(initialData = {}) {
      // initialData: { segment_id, segment_name, user_total_count }
      // 每次打开弹窗时重新获取人群列表，保证数据是最新的
      this.fetchUserGroups();
      this.form.segment_id = initialData.segment_id || undefined;
      this.form.segment_name = initialData.segment_name || '';
      this.form.user_total_count = initialData.user_total_count || 0;
      if (this.form.segment_id) {
        // 如果有初始人群，补一下人数（异步列表加载后会再次覆盖）
        const found = this.peoples.find(p => p.value === this.form.segment_id);
        if (found) {
          this.form.segment_name = found.label;
          this.form.user_total_count = found.user_count;
        }
      }
      this.visible = true;
    },
    handleCancel() {
      this.visible = false;
    },
    async fetchUserGroups() {
      try {
        const { data: res } = await userGroupListService.userGroupListOption(this, { params: {} });
        if (res.code == 200) {
          this.peoples = res.data || [];
          // 如果有已选人群，刷新一下展示数据
          if (this.form.segment_id) {
            this.handleSegmentChange(this.form.segment_id);
          }
        } else if (res.code !== '400') {
          this.$message.error(res.message || '获取人群列表失败');
        }
      } catch (e) {
        console.error('userGroupList error:', e);
      }
    },
    handleSegmentChange(value) {
      const selected = this.peoples.find(item => item.value === value);
      if (selected) {
        this.form.segment_id = selected.value;
        this.form.segment_name = selected.label;
        this.form.user_total_count = selected.user_count;
      }
    },
    handleOk() {
      this.$refs.formRef.validate((valid) => {
        if (!valid) return;
        this.loading = true;
        const payload = {
          segment_id: this.form.segment_id,
          segment_name: this.form.segment_name,
          user_total_count: this.form.user_total_count,
        };
        this.$emit('confirm', payload);
        this.loading = false;
        this.visible = false;
      });
    },
    filterOption(input, option) {
      const text = option.componentOptions.children[0].text || '';
      return text.toLowerCase().indexOf(String(input).toLowerCase()) >= 0;
    },
  },
};
</script>

<style scoped>
.drawer-footer {
  position: absolute;
  right: 0;
  bottom: 0;
  width: 100%;
  border-top: 1px solid #e9e9e9;
  padding: 10px 16px;
  background: #fff;
  text-align: right;
}

.no-required-text {
  padding-left: 11px;
}
</style>
