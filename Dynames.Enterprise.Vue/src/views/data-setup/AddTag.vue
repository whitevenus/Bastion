<template>
  <div>
    <a-page-header style="width: 105%;margin-left: -20px" title="">
      <template slot="tags">
        <a-breadcrumb>
          <a-breadcrumb-item href="">
            <a-icon type="database" />
            <span>{{ $t("message.DataSetTagManagement.title1") }}</span>
          </a-breadcrumb-item>
          <a-breadcrumb-item href="">
            <a-icon type="tag" />
            <span>{{ isEditMode ? $t('message.DataSetTagManagement.editRuleLabel') : $t('message.DataSetTagManagement.addRuleLabel') }}</span>
          </a-breadcrumb-item>
        </a-breadcrumb>
      </template>
    </a-page-header>
    <div class="page-title">{{ isEditMode ? $t('message.DataSetTagManagement.editRuleLabel') : $t('message.DataSetTagManagement.addRuleLabel') }}</div>

    <!--  Save Modal  -->
    <a-modal v-model="saveModal" :maskClosable="false" :title="$t('message.DataSetTagManagement.saveLabel')">
      <template slot="footer">
        <a-button :size="$globalSize" key="back" @click="closeSaveModal">
          {{ $t('message.commonUsage.cancel') }}
        </a-button>
        <a-button :size="$globalSize" key="submit" type="primary" :loading="loadingSpin" :disabled="spinningBtn"
          @click="saveBtn">
          {{ $t('message.commonUsage.save') }}
        </a-button>
      </template>
      <a-spin :spinning="spinningBtn">
        <a-form-model ref="saveForm" :rules="saveFormRules" :model="saveForm" :label-col="labelCol"
          :wrapper-col="wrapperCol">
          <a-form-model-item :label="$t('message.customGroup.UserCount')">
            <span :loading="loadingSpin" style="font-weight: bold">{{ showThousandNum(popNum) }}</span>
            <!--          <a style="margin-left:80px" @click="loadPopulation()">预览用户数</a>-->
          </a-form-model-item>
          <a-form-model-item :label="$t('message.DataSetTagManagement.fieldLabelCalcMode')" prop="CalcMode">
            <a-radio-group :size="$globalSize" v-model="saveForm.CalcMode" :disabled="reload">
              <a-radio value="offline">{{ $t('message.DataSetTagManagement.calcModeOffline') }}</a-radio>
              <a-radio value="realtime">{{ $t('message.DataSetTagManagement.calcModeRealtime') }}</a-radio>
            </a-radio-group>
          </a-form-model-item>
          <a-form-model-item :label="$t('message.DataSetTagManagement.fieldLabelNameCn')" prop="RuleName">
            <a-input :size="$globalSize" v-model.trim="saveForm.RuleName" :maxLength="64" :disabled="reload" :placeholder="$t('message.commonUsage.pleaseEnter')" />
          </a-form-model-item>
          <a-form-model-item :label="$t('message.DataSetTagManagement.fieldLabelNameEn')" prop="RuleNameEN">
            <a-input :size="$globalSize" v-model.trim="saveForm.RuleNameEN" :maxLength="64" :disabled="reload" :placeholder="$t('message.commonUsage.pleaseEnter')" />
          </a-form-model-item>
          <a-form-model-item :label="$t('message.DataSetTagManagement.fieldLabelCode')" prop="LabelDimCode">
            <a-input :size="$globalSize" v-model.trim="saveForm.LabelDimCode" :maxLength="64" :disabled="reload" :placeholder="$t('message.commonUsage.pleaseEnter')" />
          </a-form-model-item>
          <a-form-model-item :label="$t('message.DataSetTagManagement.fieldLabelLevel')" prop="LabelDimParent">
            <a-cascader
              v-model="saveForm.LabelDimParent"
              :options="treeData"
              :fieldNames="{ label: 'title', value: 'key', children: 'children' }"
              :change-on-select="false"
              :show-search="true"
              :placeholder="$t('message.addUserGroup.SelectLabel')"
              :disabled="reload"
            />
          </a-form-model-item>
          <a-form-model-item :label="$t('message.DataSetTagManagement.fieldLabelDescription')" prop="Description">
            <a-textarea :size="$globalSize" v-model.trim="saveForm.Description" :maxLength="200" :rows="3" :disabled="reload" :placeholder="$t('message.commonUsage.pleaseEnter')" />
          </a-form-model-item>
          <a-form-model-item :label="$t('message.DataSetTagManagement.fieldLabelStatus')" prop="Status">
            <a-radio-group :size="$globalSize" v-model="saveForm.Status" :disabled="reload">
              <a-radio :value="1">{{ $t('message.DataSetTagManagement.statusEnabled') }}</a-radio>
              <a-radio :value="0">{{ $t('message.DataSetTagManagement.statusDisabled') }}</a-radio>
            </a-radio-group>
          </a-form-model-item>
          <!-- <a-form-model-item >
           <a-button  :size="$globalSize" >预览用户数</a-button>
          </a-form-model-item> -->
        </a-form-model>
      </a-spin>
    </a-modal>

    <a-spin :spinning="reload">
      <a-card class="header-title">
        <div v-if="unionForm.domains.length">
          <a-form-model ref="unionForm" :model="unionForm" v-bind="formItemLayoutWithOutLabel" id="unionForm">
            <div v-for="(domain, index) in unionForm.domains" :style="{ marginTop: index != 0 ? '20px' : '30px' }"
              :key="index">
              <a-tabs type="card" class="tab-gradient tab-and-or"
                :activeKey="typeof domain[0] != 'undefined' && typeof domain[0].apposition != 'undefined' ? domain[0].apposition : '且'"
                v-if="index != 0" @change="tabUnionChange">
                <a-tab-pane key="且">
                  <div slot="tab" style="font-family: PingFangSC;height: 32px;line-height: 32px">AND</div>
                </a-tab-pane>
                <a-tab-pane key="或" style="margin-left:20px;">
                  <div slot="tab" style="font-family: PingFangSC;height: 32px;line-height: 32px;">OR</div>
                </a-tab-pane>
              </a-tabs>
              <a-card :style="{ marginTop: index != 0 ? '0px' : '0px' }" class="unionFormCard">
                <div class="close-total-filter">
                  <a-icon type="close" @click="removeUnionDomain(index)" />
                </div>
                <a-row :gutter="16" v-for="(child, childIndex) in domain" :key="child.key">
                  <a-col :md="{ span: 2 }" :xxl="{ span: 1 }" v-if="childIndex != 0">
                    <a-form-model-item v-bind="{ wrapperCol: { span: 24 } }">
                      <span style="font-size: 14px;font-weight: 500;float: right">{{
              child.apposition == '且' ? 'AND:' : 'OR:'
            }}</span>
                    </a-form-model-item>
                  </a-col>
                  <a-col :md="{ span: 6 }" :xxl="{ span: 6 }">
                    <a-form-model-item v-bind="{ wrapperCol: { span: 24 } }"
                      :prop="'domains.' + index + '.' + childIndex + '.tag_name'" :rules="{
              required: true,
              message: $t('message.addUserGroup.SelectLabel'),
              trigger: ['blur', 'change'],
            }">
                      <a-spin :spinning="loadingLabel">
                        <a-cascader :size="$globalSize" class="cascader-container" style="width: 100%"
                          :getPopupContainer="(triggerNode) => { return triggerNode.parentNode }" v-model="child.tag_name"
                          :options="tagAll.options"
                          :fieldNames="{ label: 'label', value: 'value', children: 'children' }"
                          :show-search="{ filter }"
                          :placeholder="$t('message.addUserGroup.SelectLabel')"
                          @change="handleUnionChildTagChange(index, childIndex, child)" />
                        <!-- <a-tree-select :size="$globalSize"
                            v-model="child.tag_id"
                            show-search
                            :getPopupContainer="(triggerNode)=>{ return triggerNode.parentNode }"
                            style="width: 100%"
                            :dropdown-style="{ maxHeight: '400px', overflow: 'auto' }"
                            placeholder="请选择标签"
                            allow-clear
                            treeNodeFilterProp="title"
                            :tree-data="tagAll.options"
                            @change="handleUnionChildTagChange(index, childIndex,child)"
                        >
                        </a-tree-select> -->
                      </a-spin>
                    </a-form-model-item>
                  </a-col>
                  <a-col :md="{ span: 3 }" :xxl="{ span: 3 }"
                    v-show="typeof child.tag_id != 'undefined' && child.tag_id.length > 0">
                    <a-form-model-item v-bind="{ wrapperCol: { span: 24 } }"
                      :prop="'domains.' + index + '.' + childIndex + '.calc'" :rules="{
              required: true,
              message: $t('message.addUserGroup.SelectCalculationRule'),
              trigger: ['blur', 'change'],
            }">
                      <a-select :size="$globalSize" :default-value="child.calc" v-model="child.calc" style="width: 100%"
                        :getPopupContainer="(triggerNode) => { return triggerNode.parentNode }"
                        :placeholder="$t('message.addUserGroup.SelectCalculationRule')">
                        <a-select-option v-for="calc in child.calcOptions" :key="calc.value">
                          {{ calc.label }}
                        </a-select-option>
                      </a-select>
                    </a-form-model-item>
                  </a-col>
                  <a-col :md="{ span: 12 }" :xxl="{ span: 10 }"
                    v-show="typeof child.tag_id != 'undefined' && child.tag_id.length > 0">
                    <div style="margin-right:4px;line-height:40px;display:inline-block"
                      v-if="child.valueOptionsType == 'time'">
                      <a-checkbox v-model="child.dynamic_time"
                        @change="dynamic_time => onChangeDynamicTime(dynamic_time, child)">
                        <span style="font-size:12px;">{{ $t('message.addUserGroup.DynamicTime') }}</span>
                      </a-checkbox>
                    </div>
                    <a-form-model-item style="display:inline-block"
                      v-if="child.valueOptionsType == 'time' && !child.dynamic_time"
                      v-bind="{ wrapperCol: { span: 24 } }" :prop="'domains.' + index + '.' + childIndex + '.value'"
                      :rules="{
              required: true,
              message: $t('message.addUserGroup.SelectDate'),
              trigger: ['blur', 'change'],
            }">
                      <a-date-picker :size="$globalSize" :show-time="{ format: 'HH:mm:ss' }"
                        :disabledDate="disabledDateRange" format="YYYY-MM-DD HH:mm:ss" style="width:60%"
                        v-if="child.calc == '等于'" v-model="child.value[0]" />
                      <a-range-picker :size="$globalSize" v-else :show-time="{
              hideDisabledOptions: true
            }" :disabled-date="disabledRangeTime" format="YYYY-MM-DD HH:mm:ss"
                        v-model="child.value" :ranges="{
              最近一周: [moment().subtract(7, 'days'), moment()],
              最近两周: [moment().subtract(14, 'days'), moment()],
              最近一月: [moment().subtract(1, 'months'), moment()],
              最近三月: [moment().subtract(3, 'months'), moment()],
              最近半年: [moment().subtract(6, 'months'), moment()],
              最近一年: [moment().subtract(1, 'years'), moment()]
            }" style="width: 73%;margin-left:-1%" />
                      <!-- <a-checkbox v-model="child.checked" style="margin-left:1%">
                            <span style="font-size:12px;">过滤空值</span>
                      </a-checkbox> -->
                    </a-form-model-item>
                    <a-form-model-item style="display:inline-block"
                      v-else-if="child.valueOptionsType == 'time' && child.dynamic_time"
                      v-bind="{ wrapperCol: { span: 24 } }">
                      <a-input-number :size="$globalSize" style="width:22%" :min="-100" v-model="child.value[0]" />
                      <a-input-number :size="$globalSize" style="margin-left:4px;width:22%;" :min="-100"
                        v-model="child.value[1]" />
                      <!-- <a-checkbox v-model="child.checked" style="margin-left:1%">
                          <span style="font-size:12px;">过滤空值</span>
                      </a-checkbox> -->
                    </a-form-model-item>
                    <a-form-model-item v-else-if="child.valueOptionsType == 'date'"
                      v-bind="{ wrapperCol: { span: 24 } }" :prop="'domains.' + index + '.' + childIndex + '.value'"
                      :rules="{
              required: true,
              message: $t('message.addUserGroup.SelectDate'),
              trigger: ['blur', 'change'],
            }">
                      <a-date-picker :size="$globalSize" :disabledDate="disabledDateRange" format="YYYY-MM-DD"
                        style="width: 71%" v-if="child.calc == '等于'" v-model="child.value[0]" />
                      <a-range-picker :size="$globalSize" v-else :disabled-date="disabledDateRange" format="YYYY-MM-DD"
                        v-model="child.value" :ranges="{
              最近一周: [moment().subtract(7, 'days'), moment()],
              最近两周: [moment().subtract(14, 'days'), moment()],
              最近一月: [moment().subtract(1, 'months'), moment()],
              最近三月: [moment().subtract(3, 'months'), moment()],
              最近半年: [moment().subtract(6, 'months'), moment()],
              最近一年: [moment().subtract(1, 'years'), moment()]
            }" style="width: 71%" />
                      <!-- <a-checkbox v-model="child.checked" style="width: 25%;margin-left:3%">
                            过滤空值
                      </a-checkbox> -->
                    </a-form-model-item>
                    <a-form-model-item v-else-if="child.valueOptionsType == 'list'"
                      v-bind="{ wrapperCol: { span: 24 } }" :prop="'domains.' + index + '.' + childIndex + '.value'"
                      :rules="{
              required: true,
              message: $t('message.addUserGroup.SelectTagValue'),
              trigger: ['blur', 'change'],
            }">
                      <a-select :size="$globalSize" :mode="child.calc.includes('包含') ? 'default' : 'multiple'"
                        :default-value="child.value" v-model="child.value" :maxTagCount="maxNumInner"
                        optionFilterProp="title" style="width: 71%"
                        :getPopupContainer="(triggerNode) => { return triggerNode.parentNode }"
                        :placeholder="$t('message.addUserGroup.SelectMultipleAllowed')" @change="changeSelect">
                        <a-select-option v-for="item in child.valueOptions" :key="item.tag_val" :title="item.label">
                          {{ item.label }}
                        </a-select-option>
                      </a-select>
                      <!-- <a-checkbox v-model="child.checked" style="width: 25%;margin-left:3%">
                            过滤空值
                      </a-checkbox> -->
                    </a-form-model-item>
                    <a-form-model-item v-else-if="child.valueOptionsType == 'value'"
                      v-bind="{ wrapperCol: { span: 24 } }" :prop="'domains.' + index + '.' + childIndex + '.value'"
                      :rules="{
              required: true,
              message: $t('message.addUserGroup.CompletetheForm'),
              trigger: ['blur', 'change'],
            }">
                      <a-input-number :size="$globalSize" class="input-number-no-icon" v-model="child.value"
                        style="width: 71%" />
                      <!-- <a-checkbox v-model="child.checked" style="width: 25%;margin-left:3%">
                            过滤空值
                      </a-checkbox> -->
                    </a-form-model-item>
                    <a-form-model-item v-else-if="child.valueOptionsType == 'search'"
                      v-bind="{ wrapperCol: { span: 24 } }" :prop="'domains.' + index + '.' + childIndex + '.value'"
                      :rules="{
              required: true,
              message: $t('message.addUserGroup.SearchTags'),
              trigger: ['blur', 'change'],
            }">
                      <a-select :size="$globalSize" show-search v-model="child.value" mode="multiple"
                        :placeholder="$t('message.addUserGroup.EnterSearchKeywords')" style="width: 71%"
                        :default-active-first-option="false" :show-arrow="false" :filter-option="false"
                        :not-found-content="fetching ? undefined : null"
                        @search="(value) => { fetchData(value, child.tag_id) }">
                        <a-spin v-if="fetching" slot="notFoundContent" />
                        <a-select-option v-for="item in tagValueList" :key="item.tag_val" :title="item.label">
                          {{ item.label }}
                        </a-select-option>
                      </a-select>
                      <!-- <a-checkbox v-model="child.checked" style="width: 25%;margin-left:3%">
                          过滤空值
                    </a-checkbox> -->
                    </a-form-model-item>
                    <a-form-model-item v-else v-bind="{ wrapperCol: { span: 24 } }"
                      :prop="'domains.' + index + '.' + childIndex + '.value'" :rules="{
              required: true,
              message: $t('message.addUserGroup.CompletetheForm'),
              trigger: ['blur', 'change'],
            }">
                      <a-input :size="$globalSize" placeholder='select' v-model="child.value" style="width: 71%" />
                      <!-- <a-checkbox v-model="child.checked" style="width: 25%;margin-left:3%">
                            过滤空值
                      </a-checkbox> -->
                    </a-form-model-item>
                  </a-col>
                  <a-col :md="{ span: 1 }" :xxl="{ span: 2 }">
                    <a-form-model-item v-bind="{ wrapperCol: { span: 24 } }">
                      <a-icon class="dynamic-delete-button" type="minus-circle-o"
                        @click="removeUnionDomainChild(index, childIndex)" />
                    </a-form-model-item>
                  </a-col>
                </a-row>
                <div class="inner-add-filter">
                  <a-button :size="$globalSize"
                    v-show="typeof domain[1] == 'undefined' || (typeof domain[1] != 'undefined' && domain[1].apposition == '且')"
                    @click="addUnionDomainChild(index, 'and')">
                    {{ $t('message.addUserGroup.AndCnd') }}
                  </a-button>
                  <a-button :size="$globalSize"
                    v-show="typeof domain[1] == 'undefined' || (typeof domain[1] != 'undefined' && domain[1].apposition == '或')"
                    @click="addUnionDomainChild(index, 'or')">
                    {{ $t('message.addUserGroup.OrCnd') }}
                  </a-button>
                </div>
              </a-card>
            </div>
          </a-form-model>
        </div>
        <a-card class="filter-card-different" v-if="differentForm.domains.length > 0">
          <div class="different-title">
            <a-icon type="minus-circle" @click="removeDifferent" />
            <span style="margin-left: 20px">排除以下人群</span>
          </div>
          <a-form-model ref="differentForm" :model="differentForm" v-bind="formItemLayoutWithOutLabel"
            id="differentForm">
            <div v-for="(domain, index) in differentForm.domains" :style="{ marginTop: index != 0 ? '20px' : '30px' }">
              <a-tabs class="tab-gradient" :activeKey="domain[0].apposition" v-if="index != 0"
                @change="tabDifferentChange">
                <a-tab-pane key="且" tab="AND"></a-tab-pane>
                <a-tab-pane key="或" tab="OR"></a-tab-pane>
              </a-tabs>
              <a-card :style="{ marginTop: index != 0 ? '-17px' : '0px' }">
                <div class="close-total-filter">
                  <a-icon type="close" @click="removeDifferentDomain(index)" />
                </div>
                <a-row :gutter="16" v-for="(child, childIndex) in domain" :key="child.key">
                  <a-col :md="{ span: 2 }" :xxl="{ span: 1 }" v-if="childIndex != 0">
                    <a-form-model-item v-bind="{ wrapperCol: { span: 24 } }">
                      <span style="font-size: 14px;font-weight: 500;float: right">{{
              child.apposition == '且' ? 'AND:' : 'OR:'
            }}</span>
                    </a-form-model-item>
                  </a-col>
                  <a-col :md="{ span: 7 }" :xxl="{ span: 6 }">
                    <a-form-model-item class="filter-tag-container" v-bind="{ wrapperCol: { span: 24 } }"
                      :prop="'domains.' + index + '.' + childIndex + '.tag_id'" :rules="{
              required: true,
              message: '请选择标签',
              trigger: ['blur', 'change'],
            }">
                      <a-tree-select :size="$globalSize" v-model="child.tag_id" show-search style="width: 100%"
                        :dropdown-style="{ maxHeight: '400px', overflow: 'auto' }" placeholder="请选择标签" allow-clear
                        treeNodeFilterProp="title" :tree-data="tagAll.options"
                        @change="handleDifferentChildTagChange(index, childIndex)">
                      </a-tree-select>
                    </a-form-model-item>
                  </a-col>
                  <a-col :md="{ span: 4 }" :xxl="{ span: 3 }"
                    v-show="typeof child.tag_id != 'undefined' && child.tag_id.length > 0">
                    <a-form-model-item v-bind="{ wrapperCol: { span: 24 } }"
                      :prop="'domains.' + index + '.' + childIndex + '.calc'" :rules="{
              required: true,
              message: '请选择计算规则',
              trigger: ['blur', 'change'],
            }">
                      <a-select :size="$globalSize" :default-value="child.calc" v-model="child.calc" style="width: 100%"
                        placeholder="请选择计算规则">
                        <a-select-option v-for="calc in child.calcOptions" :key="calc.value">
                          {{ calc.label }}
                        </a-select-option>
                      </a-select>
                    </a-form-model-item>
                  </a-col>
                  <a-col :md="{ span: 9 }" :xxl="{ span: 10 }"
                    v-show="typeof child.tag_id != 'undefined' && child.tag_id.length > 0">

                    <a-form-model-item v-if="child.valueOptionsType == 'time'" v-bind="{ wrapperCol: { span: 24 } }"
                      :prop="'domains.' + index + '.' + childIndex + '.value'" :rules="{
              required: true,
              message: '请选择日期',
              trigger: ['blur', 'change'],
            }">
                      <a-date-picker :size="$globalSize" :show-time="{ format: 'HH:mm:ss' }"
                        :disabledDate="disabledDateRange" format="YYYY-MM-DD HH:mm:ss" style="width: 100%"
                        v-if="child.calc == '等于'" v-model="child.value[0]" />
                      <a-range-picker :size="$globalSize" v-else :show-time="{
              hideDisabledOptions: true
            }" :disabled-date="disabledRangeTime" format="YYYY-MM-DD HH:mm:ss"
                        v-model="child.value" :ranges="{
              最近一周: [moment().subtract(7, 'days'), moment()],
              最近两周: [moment().subtract(14, 'days'), moment()],
              最近一月: [moment().subtract(1, 'months'), moment()],
              最近三月: [moment().subtract(3, 'months'), moment()],
              最近半年: [moment().subtract(6, 'months'), moment()],
              最近一年: [moment().subtract(1, 'years'), moment()]
            }" style="width: 100%" />
                    </a-form-model-item>
                    <a-form-model-item v-else-if="child.valueOptionsType == 'date'"
                      v-bind="{ wrapperCol: { span: 24 } }" :prop="'domains.' + index + '.' + childIndex + '.value'"
                      :rules="{
              required: true,
              message: '请选择日期',
              trigger: ['blur', 'change'],
            }">
                      <a-date-picker :size="$globalSize" :disabledDate="disabledDateRange" format="YYYY-MM-DD"
                        style="width: 100%" v-if="child.calc == '等于'" v-model="child.value[0]" />
                      <a-range-picker :size="$globalSize" v-else :disabled-date="disabledDateRange" format="YYYY-MM-DD"
                        v-model="child.value" :ranges="{
              最近一周: [moment().subtract(7, 'days'), moment()],
              最近两周: [moment().subtract(14, 'days'), moment()],
              最近一月: [moment().subtract(1, 'months'), moment()],
              最近三月: [moment().subtract(3, 'months'), moment()],
              最近半年: [moment().subtract(6, 'months'), moment()],
              最近一年: [moment().subtract(1, 'years'), moment()]
            }" style="width: 100%" />
                    </a-form-model-item>
                    <a-form-model-item v-else-if="child.valueOptionsType == 'list'"
                      v-bind="{ wrapperCol: { span: 24 } }" :prop="'domains.' + index + '.' + childIndex + '.value'"
                      :rules="{
              required: true,
              message: '请选择标签值',
              trigger: ['blur', 'change'],
            }">
                      <a-select :size="$globalSize" :mode="child.calc.includes('包含') ? 'default' : 'multiple'"
                        :default-value="child.value" v-model="child.value" :maxTagCount="maxNumInner"
                        optionFilterProp="title" style="width: 100%" :placeholder="'请选择（可多选）'">
                        <a-select-option v-for="item in child.valueOptions" :key="item.tag_val" :title="item.label">
                          {{ item.label }}
                        </a-select-option>
                      </a-select>
                    </a-form-model-item>
                    <a-form-model-item v-else-if="child.valueOptionsType == 'value'"
                      v-bind="{ wrapperCol: { span: 24 } }" :prop="'domains.' + index + '.' + childIndex + '.value'"
                      :rules="{
              required: true,
              message: '请填写完整',
              trigger: ['blur', 'change'],
            }">
                     <a-input-number
                      :size="$globalSize"
                      class="input-number-no-icon"
                      v-model="child.value"
                      style="width: 100%"
                    />
                    </a-form-model-item>
                    <a-form-model-item v-else-if="child.valueOptionsType == 'search'"
                      v-bind="{ wrapperCol: { span: 24 } }" :prop="'domains.' + index + '.' + childIndex + '.value'"
                      :rules="{
              required: true,
              message: '请搜索标签',
              trigger: ['blur', 'change'],
            }">
                      <a-select :size="$globalSize" show-search v-model="child.value" mode="multiple"
                        placeholder="请输入搜索关键字" style="width: 100%" :default-active-first-option="false"
                        :show-arrow="false" :filter-option="false" :not-found-content="fetching ? undefined : null"
                        @search="(value) => { fetchData(value, child.tag_id) }">
                        <a-spin v-if="fetching" slot="notFoundContent" />
                        <a-select-option v-for="item in tagValueList" :key="item.tag_val" :title="item.label">
                          {{ item.label }}
                        </a-select-option>
                      </a-select>
                    </a-form-model-item>
                    <a-form-model-item v-else v-bind="{ wrapperCol: { span: 24 } }"
                      :prop="'domains.' + index + '.' + childIndex + '.value'" :rules="{
              required: true,
              message: '请填写完整',
              trigger: ['blur', 'change'],
            }">
                      <a-input-number :size="$globalSize" class="input-number-no-icon" v-model="child.value" :min="0"
                        style="width: 71%" />
                    </a-form-model-item>
                  </a-col>
                  <a-col :md="{ span: 1 }" :xxl="{ span: 2 }">
                    <a-form-model-item v-bind="{ wrapperCol: { span: 24 } }">
                      <a-icon class="dynamic-delete-button" type="minus-circle-o"
                        @click="removeDifferentDomainChild(index, childIndex)" />
                    </a-form-model-item>
                  </a-col>
                </a-row>
                <div class="inner-add-filter">
                  <a-button :size="$globalSize"
                    v-show="typeof domain[1] == 'undefined' || (typeof domain[1] != 'undefined' && domain[1].apposition == '且')"
                    @click="addDifferentDomainChild(index, 'and')">
                    增加AND条件
                  </a-button>
                  <a-button :size="$globalSize"
                    v-show="typeof domain[1] == 'undefined' || (typeof domain[1] != 'undefined' && domain[1].apposition == '或')"
                    @click="addDifferentDomainChild(index, 'or')">
                    增加OR条件
                  </a-button>
                </div>
              </a-card>
            </div>
          </a-form-model>
        </a-card>
        <div class="card-footer">
          <div class="button-div">
            <a-button :size="$globalSize" type="primary" @click="addUnionDomain">
              <a-icon type="plus" />
              {{ $t('message.addUserGroup.AddFilteringModule') }}
            </a-button>
            <a-button :size="$globalSize" type="primary" @click="openSaveModal">
              {{ $t('message.addUserGroup.PreviewandSave') }}
            </a-button>
          </div>
        </div>
      </a-card>
    </a-spin>

  </div>
</template>

<script>
import moment from "moment";
import utils from "@/utils";

import addUserGroupServiceV2 from "@/interface/pages/UserGroup/addUserGroupV2";
import addUserGroupService from "@/interface/pages/UserGroup/addUserGroup";
import tagManagementService from "@/interface/pages/Tag/tagManagement";

let loadPopNum;
//标签中文值
let tag_cn = {};
let timeout;
export default {
  name: 'AddTag',
  data() {
    return {
      labelCol: {
        span: localStorage.getItem('i18n').startsWith('zh') ? 6 : 9
      },
      wrapperCol: {
        span: localStorage.getItem('i18n').startsWith('zh') ? 16 : 14
      },
      tag_prompt: '',
      spinningBtn: false,
      loadingSpin: false,
      loadingLabel: false,
      // loading
      reload: false,
      // filters
      unionForm: {
        timeRange1: [],
        timeRange2: [],
        timeRange3: [],
        domains: [
          [
            {
              apposition: "且",
              tag_id: [],
              tag_name: [],
              calc: [],
              calcOptions: [],
              value: '',
              valueOptions: [],
              key: Date.now()
            }
          ]
        ]
      },
      differentForm: {
        timeRange1: [],
        timeRange2: [],
        timeRange3: [],
        domains: []
      },
      tagAll: {
        children: [],
        options: []
      },
      // modal
      popNum: 0,
      saveModal: false,
      saveForm: {
        CalcMode: "offline",
        RuleName: "",
        RuleNameEN: "",
        LabelDimCode: "",
        LabelDimParent: [],
        Description: "",
        Status: 1
      },
      saveFormRules: {
        CalcMode: [
          { required: true, message: () => this.$t('message.DataSetTagManagement.rulesCalcModeRequired'), trigger: "change" }
        ],
        RuleName: [
          { required: true, message: () => this.$t('message.DataSetTagManagement.rulesFieldNameCnRequired'), trigger: "blur" }
        ],
        RuleNameEN: [
          { required: true, message: () => this.$t('message.DataSetTagManagement.rulesFieldNameEnRequired'), trigger: "blur" }
        ],
        LabelDimCode: [
          { required: true, message: () => this.$t('message.DataSetTagManagement.rulesFieldIdRequired'), trigger: "blur" }
        ],
        LabelDimParent: [
          { required: true, message: () => this.$t('message.DataSetTagManagement.rulesLevelRequired'), trigger: "change" }
        ],
        Status: [
          { required: true, message: () => this.$t('message.DataSetTagManagement.rulesStatusRequired'), trigger: "change" }
        ]
      },
      treeData: [],
      // 标记多选框最多显示个数
      maxNumInner: window.screen.height < 1080
        ? 1
        : window.screen.height <= 2160
          ? 2
          : 4,
      // authority
      admin: false,
      // authorityButton: "",
      // formLabel
      formItemLayoutWithOutLabel: {
        wrapperCol: {
          md: {
            offset: 3,
            span: 2
          },
          xxl: {
            offset: 2,
            span: 1
          }
        }
      },
      tagValueList: [],
      fetching: false,
    }
  },
  computed: {
    // 判断是否是编辑模式（根据路由参数中是否有 id 或 dim_code）
    isEditMode() {
      const routeParams = this.$route.params;
      return !!(routeParams.id || routeParams.dim_code);
    }
  },
  mounted() {
    utils.languageChange(this, { labelCol: 9, wrapperCol: 14 }, { labelCol: 6, wrapperCol: 16 })
    this.getFilters();
    this.getTagTreeMenu();

    // 检查是否是编辑模式（从路由参数获取数据）
    const routeParams = this.$route.params;
    console.log('routeParams', routeParams)
    if (routeParams.id || routeParams.dim_code) {
      // 编辑模式，填充数据
      this.loadEditData(routeParams);
    } else {
      // 原有逻辑：处理 tag_cnd
      let tag_cnd = this.$route.params.tag_cnd;
      if (typeof tag_cnd != 'undefined' && tag_cnd.length > 3) {
        let copy_data = JSON.parse(tag_cnd);
        this.unionForm = {
          timeRange1: [],
          timeRange2: [],
          timeRange3: [],
          domains: []
        };
        this.differentForm = {
          timeRange1: [],
          timeRange2: [],
          timeRange3: [],
          domains: []
        };
        this.$nextTick(() => {
          this.unionForm = this.getDomains(copy_data["unionForm"]);
          this.differentForm = this.getDomains(copy_data["differentForm"]);
          console.log(this.unionForm)
          console.log(this.differentForm)
        });
      }
    }

    setTimeout(() => {
      this.reload = false;
    }, 1000 * 3);
    console.log('---', this.unionForm.domains)
  },
  methods: {
    onChangeDynamicTime(dynamic_time, child) {
      child.value = []
    },
    filter(inputValue, path) {
      return path.some(option => option.label.toLowerCase().indexOf(inputValue.toLowerCase()) > -1);
    },
    getDimTagValue(tag_id) {
      let that = this
      this.tag_prompt = ''
      let body = {
        dim_code: tag_id
      };
      addUserGroupService.getDimTagValue(that, { params: body }).then(function (response) {
        let res = response.data;
        if (res.code == '200') {
          that.tag_prompt = res.obj.tag_prompt
        }
      })
    },
    fetchData(value, dim_code) {
      if (timeout) {
        clearTimeout(timeout);
        timeout = null;
      }
      timeout = setTimeout(this.searchTagValue(value, dim_code), 300);

    },
    searchTagValue(value, dim_code) {
      this.tagValueList = []
      if (!value || !dim_code) return
      this.fetching = true
      let body = { dim_code, keyword: value };
      tagManagementService.searchTagVal(this, { params: body })
        .then(
          function (response) {
            let res = response.data;
            if (res.code == "200") {
              this.tagValueList = res.data
            } else {
              this.$message.error(res.message)
            }
            this.fetching = false
          }.bind(this)
        )
        .catch((response) => {
          this.fetching = false
        });
    },
    changeSelect() {
      this.$forceUpdate()
    },
    formatTag(val) {
      var tmp = tag_cn[val];
      if (tmp != null && tmp != "") {
        return tmp
      } else {
        return val;
      }
    },
    moment,
    // 获取下拉框的值
    getFilters() {
      this.loadingLabel = true
      this.reload = true;
      let body = {
        user_id: localStorage.getItem("userId")
      };
      addUserGroupService.tagFilters(this, { params: body }).then(function (response) {
        let res = response.data;
        if (res.code == "200") {
          const obj = res.data
          this.tagAll = obj
          this.loadingLabel = false
          // 一级二级标签禁用
          this.tagAll.options = res.data.options
          this.tagAll.options.forEach(item => {
            if (item.children.length === 0) {
              item.disabled = true
            }
          })

          // 如果是编辑模式，更新标签路径
          const routeParams = this.$route.params;
          if (routeParams.id || routeParams.dim_code) {
            this.$nextTick(() => {
              this.updateTagNamesFromOptions();
            });
          }

          let tag_cnd = this.$route.params.tag_cnd;
          setTimeout(() => {
            this.reload = false;
          }, 1000 * 3);
        }
      }.bind(this)).catch(response => {
        console.log(response);
      });
    },
    // 增加排除人群
    addDifferentDomain() {
      let value = this.unionForm.domains[0][0].value
      if (value === 0) {
        value = true
      }
      if (value == "" || value == null) {
        this.$message.info("请先填写筛选人群");
      } else {
        this.differentForm.domains.push([{
          apposition: typeof this.differentForm.domains[0] == 'undefined'
            ? '且' : typeof this.differentForm.domains[0][0] == 'undefined'
              ? '且' : this.differentForm.domains[0][0].apposition,
          tag_id: [],
          calc: [],
          calcOptions: [],
          value: 0,
          valueOptions: [],
          timeRange: [],
          key: Date.now()
        }]);
      }
    },
    removeDifferent() {
      this.differentForm.domains = [];
    },
    removeDifferentDomain(index) {
      if (index !== -1) {
        this.differentForm.domains.splice(index, 1);
      }
    },
    // 增加筛选模块
    addUnionDomain() {
      this.unionForm.domains.push([{
        apposition: typeof this.unionForm.domains[0] == 'undefined'
          ? '且' : typeof this.unionForm.domains[0][0] == 'undefined'
            ? '且' : this.unionForm.domains[0][0].apposition,
        tag_id: [],
        calc: [],
        calcOptions: [],
        value: 0,
        valueOptions: [],
        timeRange: [],
        key: Date.now()
      }]);
    },
    removeUnionDomain(index) {
      if (index !== -1) {
        this.unionForm.domains.splice(index, 1);
      }
    },
    // union
    addUnionDomainChild(index, apposition) {
      let len = this.unionForm.domains[index].length;
      if (len > 0) {
        let tag_id = this.unionForm.domains[index][len - 1].tag_id;
        let calc = this.unionForm.domains[index][len - 1].calc;
        let value = this.unionForm.domains[index][len - 1].value;
        let dynamic_time = this.unionForm.domains[index][len - 1].dynamic_time

        if (dynamic_time) {
          if (typeof tag_id == 'undefined' || tag_id.length < 1
            || typeof calc == 'undefined' || calc.length < 1
            || typeof value == 'undefined' || value.length !== 2) {
            this.$message.info(this.$t('message.addUserGroup.CompletetheConditions'));
            return;
          }
        } else {
          if (typeof tag_id == 'undefined' || tag_id.length < 1
            || typeof calc == 'undefined' || calc.length < 1
            || typeof value == 'undefined' || value.length < 1) {
            this.$message.info(this.$t('message.addUserGroup.CompletetheConditions'));
            return;
          }
        }
      }
      this.unionForm.domains[index].push({
        apposition: apposition == "and" ? "且" : "或",
        tag_id: [],
        calc: [],
        calcOptions: [],
        value: 0,
        valueOptions: [],
        key: Date.now(),
      });
    },
    removeUnionDomainChild(index, childIndex) {
      if (index !== -1) {
        if (this.unionForm.domains[index].length == 1) {
          this.unionForm.domains.splice(index, 1);
        } else {
          this.unionForm.domains[index].splice(childIndex, 1);
        }
      }
    },
    handleUnionChildTagChange(index, childIndex) {
      let name = 'domains.' + index + '.' + childIndex + '.' + 'tag_name'
      this.$refs.unionForm.validateField(name)
      this.unionForm.domains[index][childIndex].valueOptions = [];
      this.unionForm.domains[index][childIndex].value = ''
      let that = this
      console.log(this.unionForm.domains[index][childIndex])
      console.log(this.unionForm.domains[index][childIndex].tag_name)
      let tag_name = this.unionForm.domains[index][childIndex].tag_name
      this.unionForm.domains[index][childIndex].tag_id = tag_name[tag_name.length - 1]
      let tag_id = tag_name[tag_name.length - 1]

      if (tag_id == null || tag_id.length < 1) {
        return;
      }
      let valueOptions = this.tagAll.children[tag_id];
      let valueOptionsType = valueOptions.type; //类型
      if (valueOptionsType == 'value') {
        that.unionForm.domains[index][childIndex].valueOptions = [];
        that.unionForm.domains[index][childIndex].value = ''
      } else if (valueOptionsType == 'search') {
        that.unionForm.domains[index][childIndex].valueOptions = [];
        that.unionForm.domains[index][childIndex].value = undefined;
        that.tagValueList = []
      } else {
        if (valueOptionsType == 'list') {
          that.unionForm.domains[index][childIndex].value = undefined;
        }
        let body = {
          dim_code: tag_id
        };
        addUserGroupService.getDimTagValue(that, { params: body }).then(function (response) {
          let res = response.data;
          if (res.code == '200') {
            that.unionForm.domains[index][childIndex].valueOptions = res.data;
            that.unionForm.domains[index][childIndex].value = [];
            if (valueOptionsType == 'list') {
              that.unionForm.domains[index][childIndex].value = undefined;
            }
          } else {

          }
        })
      }
      this.unionForm.domains[index][childIndex].valueOptionsType = valueOptions.type;
      this.handleUnionChildCalcChange(index, childIndex, valueOptions);
    },
    handleUnionChildCalcChange(index, childIndex, selectValueOptions) {
      this.unionForm.domains[index][childIndex].calcOptions = [];
      if (selectValueOptions.type == 'value') {
        this.unionForm.domains[index][childIndex].calcOptions = [
          {
            value: "等于",
            label: this.$t('message.addUserGroup.EqualsTo')
          },
          {
            value: "大于",
            label: this.$t('message.addUserGroup.GreaterThan')
          },
          {
            value: "大于等于",
            label: this.$t('message.addUserGroup.GreaterThanOrEqualTo')
          },
          {
            value: "小于",
            label: this.$t('message.addUserGroup.LessThan')
          },
          {
            value: "小于等于",
            label: this.$t('message.addUserGroup.LessThanOrEqualTo')
          }
        ];
      } else if (selectValueOptions.type == 'time') {
        this.unionForm.domains[index][childIndex].calcOptions = [
          {
            value: "在区间",
            label: this.$t('message.addUserGroup.InInterval')
          }
        ];
        this.unionForm.domains[index][childIndex].value = []
      } else if (selectValueOptions.type == 'date') {
        this.unionForm.domains[index][childIndex].calcOptions = [
          {
            value: "等于",
            label: this.$t('message.addUserGroup.EqualsTo')
          },
          {
            value: "在区间",
            label: this.$t('message.addUserGroup.InInterval')
          }
        ];
        this.unionForm.domains[index][childIndex].value = []
      } else if (selectValueOptions.type == 'list') {
        this.unionForm.domains[index][childIndex].calcOptions = [
          {
            value: "等于",
            label: this.$t('message.addUserGroup.EqualsTo')
          },
          {
            value: "不等于",
            label: this.$t('message.addUserGroup.NotEqualTo')
          },
        ];
      } else {
        this.unionForm.domains[index][childIndex].calcOptions = [
          {
            value: "等于",
            label: this.$t('message.addUserGroup.EqualsTo')
          }
        ];
      }
      this.unionForm.domains[index][childIndex].calc = [];
    },
    // diff
    addDifferentDomainChild(index, apposition) {
      let len = this.differentForm.domains[index].length;
      if (len > 0) {
        let tag_id = this.differentForm.domains[index][len - 1].tag_id;
        let calc = this.differentForm.domains[index][len - 1].calc;
        let value = this.differentForm.domains[index][len - 1].value;
        if (typeof tag_id == 'undefined' || tag_id.length < 1
          || typeof calc == 'undefined' || calc.length < 1
          || typeof value == 'undefined' || value.length < 1) {
          this.$message.info(this.$t('message.addUserGroup.CompletetheConditions'));
          return;
        }
      }
      this.differentForm.domains[index].push({
        apposition: apposition == "and" ? "且" : "或",
        tag_id: [],
        calc: [],
        calcOptions: [],
        value: 0,
        valueOptions: [],
        key: Date.now(),
      });
    },
    removeDifferentDomainChild(index, childIndex) {
      if (index !== -1) {
        if (this.differentForm.domains[index].length == 1) {
          this.differentForm.domains.splice(index, 1);
        } else {
          this.differentForm.domains[index].splice(childIndex, 1);
        }
        this.showShrink = false;
        this.shrinkForm = {
          shrink_switch: false,
          shrink_slide: 10,
          shrink_input: 10,
          shrink_user_num: 0
        };
        this.showShrinkNum = false;
      }
    },
    handleDifferentChildTagChange(index, childIndex) {
      let tag_id = this.differentForm.domains[index][childIndex].tag_id;
      if (tag_id == null || tag_id.length < 1) {
        return;
      }
      this.differentForm.domains[index][childIndex].valueOptions = [];
      this.differentForm.domains[index][childIndex].value = ''
      let that = this
      let valueOptions = this.tagAll.children[tag_id];
      let valueOptionsType = valueOptions.type; //类型
      if (valueOptionsType == 'value') {
        that.differentForm.domains[index][childIndex].valueOptions = [];
        that.differentForm.domains[index][childIndex].value = ''
      } else if (valueOptionsType == 'search') {
        that.differentForm.domains[index][childIndex].valueOptions = [];
        that.differentForm.domains[index][childIndex].value = undefined;
        that.tagValueList = []
      } else {
        let body = {
          dim_code: tag_id
        };
        addUserGroupService.getDimTagValue(that, { params: body }).then(function (response) {
          let res = response.data;
          if (res.code == '200') {
            that.differentForm.domains[index][childIndex].valueOptions = res.data;
            that.differentForm.domains[index][childIndex].value = [];
          }
        })
      }
      this.differentForm.domains[index][childIndex].valueOptionsType = valueOptions.type;
      this.handleDifferentChildCalcChange(index, childIndex, valueOptions);
    },
    handleDifferentChildCalcChange(index, childIndex, selectValueOptions) {
      this.differentForm.domains[index][childIndex].calcOptions = [];
      if (selectValueOptions.type == 'value') {
        this.differentForm.domains[index][childIndex].calcOptions = [
          {
            value: "等于",
            label: this.$t('message.addUserGroup.EqualsTo')
          },
          {
            value: "大于",
            label: this.$t('message.addUserGroup.GreaterThan')
          },
          {
            value: "大于等于",
            label: this.$t('message.addUserGroup.GreaterThanOrEqualTo')
          },
          {
            value: "小于",
            label: this.$t('message.addUserGroup.LessThan')
          },
          {
            value: "小于等于",
            label: this.$t('message.addUserGroup.LessThanOrEqualTo')
          }
        ];
      } else if (selectValueOptions.type == 'time') {
        this.differentForm.domains[index][childIndex].calcOptions = [
          {
            value: "在区间",
            label: this.$t('message.addUserGroup.InInterval')
          }
        ];
      } else if (selectValueOptions.type == 'date') {
        this.differentForm.domains[index][childIndex].calcOptions = [
          {
            value: "等于",
            label: this.$t('message.addUserGroup.EqualsTo')
          },
          {
            value: "在区间",
            label: this.$t('message.addUserGroup.InInterval')
          }
        ];
      } else if (selectValueOptions.type == 'list') {
        this.differentForm.domains[index][childIndex].calcOptions = [
          {
            value: "等于",
            label: this.$t('message.addUserGroup.EqualsTo')
          },
          {
            value: "不等于",
            label: this.$t('message.addUserGroup.NotEqualTo')
          },
        ];
      } else {
        this.differentForm.domains[index][childIndex].calcOptions = [
          {
            value: "等于",
            label: this.$t('message.addUserGroup.EqualsTo')
          }
        ];
      }
      this.differentForm.domains[index][childIndex].calc = [];
    },
    // card-tab切换
    tabUnionChange(val) {
      let len = this.unionForm.domains.length;
      for (let i = 0; i < len; i++) {
        this.unionForm.domains[i][0].apposition = val;
      }
    },
    tabDifferentChange(val) {
      let len = this.differentForm.domains.length;
      for (let i = 0; i < len; i++) {
        this.differentForm.domains[i][0].apposition = val;
      }
    },
    // 生成es表达式
    getCalc() {
      let calc2 = {
        filterAndOr: true, // 筛选人群是 and => true or => fasle
        filters: [
          {
            andOr: true,
            filter: [
            ]
          }
        ],
      }
      if (this.unionForm.domains.length > 0) {
        for (let i = 0; i < 1; i++) {
          for (let j = 0; j < this.unionForm.domains[i].length; j++) {
            let filterAndOr = this.unionForm.domains[i].length > 1 ? this.unionForm.domains[i][1].apposition : this.unionForm.domains[i][0].apposition;
            let AndOr = filterAndOr === '且' ? true : false
            calc2.filterAndOr = true
            calc2.filters[0].andOr = AndOr
            let unionFormij = this.unionForm.domains[i][j]
            // 操作符
            let calc = unionFormij.calc;
            let condition = ""
            switch (calc) {
              case '等于':
                condition = 'EQUAL'
                break;
              case '不等于':
                condition = 'UNEQUAL'
                break;
              case '大于等于':
                condition = 'GREATER_EQUAL'
                break;
              case '大于':
                condition = 'GREATER'
                break;
              case '小于等于':
                condition = 'LESS_EQUAL'
                break;
              case '小于':
                condition = 'LESS'
                break;
              case '在区间':
                condition = 'IN_INTERVAL'
                break;
            }
            let dim = unionFormij.tag_id;
            let type = unionFormij.valueOptionsType;
            let value = unionFormij.value
            let dimValue = undefined
            let dynamic_time = unionFormij.dynamic_time
            if (type === 'time' && condition === "IN_INTERVAL") {
              dimValue = []
              if (dynamic_time) {
                dimValue[0] = value[0]
                dimValue[1] = value[1]
              } else {
                dimValue[0] = this.showTime(value[0]._d || value[0])
                dimValue[1] = this.showTime(value[1]._d || value[1])
              }

            } else if (type === 'time' && condition === "EQUAL") {
              dimValue = []
              dimValue[0] = this.showTime(value[0]._d || value[0])
            } else if (type === 'list' || type === 'search') {
              dimValue = value
            } else if (type === 'value') {
              dimValue = []
              dimValue[0] = value
            } else if (type === 'date' && condition === "EQUAL") {
              dimValue = []
              dimValue[0] = this.showTime(value[0]._d || value[0])
            } else if (type === 'date' && condition === "IN_INTERVAL") {
              dimValue = []
              dimValue[0] = this.showTime(value[0]._d || value[0])
              dimValue[1] = this.showTime(value[1]._d || value[1])
            } else {
              dimValue = []
              dimValue[0] = value
            }
            calc2.filters[0].filter.push({
              condition,
              dim,
              dimValue
            })
          }
        }
        if (this.unionForm.domains.length >= 2) {
          let filterAndOr2 = this.unionForm.domains[1][0].apposition
          let AndOr2 = filterAndOr2 === '且' ? true : false
          calc2.filterAndOr = AndOr2
          for (let i = 1; i < this.unionForm.domains.length; i++) {
            calc2.filters[i] = {}
            calc2.filters[i].filter = []
            for (let j = 0; j < this.unionForm.domains[i].length; j++) {
              let filterAndOr = this.unionForm.domains[i].length > 1 ? this.unionForm.domains[i][1].apposition : this.unionForm.domains[i][0].apposition;
              let AndOr = filterAndOr === '且' ? true : false
              calc2.filters[i].andOr = AndOr
              let unionFormij = this.unionForm.domains[i][j]
              // 操作符
              let calc = unionFormij.calc;
              let condition = ""
              switch (calc) {
                case '等于':
                  condition = 'EQUAL'
                  break;
                case '不等于':
                  condition = 'UNEQUAL'
                  break;
                case '大于等于':
                  condition = 'GREATER_EQUAL'
                  break;
                case '大于':
                  condition = 'GREATER'
                  break;
                case '小于等于':
                  condition = 'LESS_EQUAL'
                  break;
                case '小于':
                  condition = 'LESS'
                  break;
                case '在区间':
                  condition = 'IN_INTERVAL'
                  break;
              }
              let dim = unionFormij.tag_id;
              let type = unionFormij.valueOptionsType;
              let value = unionFormij.value
              let dimValue = undefined
              let dynamic_time = unionFormij.dynamic_time
              if (type === 'time' && condition === "IN_INTERVAL") {
                dimValue = []
                if (dynamic_time) {
                  dimValue[0] = value[0]
                  dimValue[1] = value[1]
                } else {
                  dimValue[0] = this.showTime(value[0]._d || value[0])
                  dimValue[1] = this.showTime(value[1]._d || value[1])
                }
              } else if (type === 'time' && condition === "EQUAL") {
                dimValue = []
                dimValue[0] = this.showTime(value[0]._d || value[0])
              } else if (type === 'list' || type === 'search') {
                dimValue = value
              } else if (type === 'value') {
                dimValue = []
                dimValue[0] = value
              } else if (type === 'date' && condition === "EQUAL") {
                dimValue = []
                dimValue[0] = this.showTime(value[0]._d || value[0])
              } else if (type === 'date' && condition === "IN_INTERVAL") {
                dimValue = []
                dimValue[0] = this.showTime(value[0]._d || value[0])
                dimValue[1] = this.showTime(value[1]._d || value[1])
              } else {
                dimValue = []
                dimValue[0] = value
              }
              calc2.filters[i].filter.push({
                condition,
                dim,
                dimValue
              })
            }
          }
        }
      }
      return calc2;
    },
    // 将 getCalc() 返回的格式转换为目标 Expression 格式
    convertCalcToExpression(calcData) {
      if (!calcData || !calcData.filters || calcData.filters.length === 0) {
        return {
          logic: "AND",
          children: []
        };
      }

      // 转换顶层逻辑
      const topLogic = calcData.filterAndOr ? "AND" : "OR";
      const children = [];

      // 遍历每个 filter 组
      calcData.filters.forEach((filterGroup) => {
        if (!filterGroup.filter || filterGroup.filter.length === 0) {
          return;
        }

        const groupLogic = filterGroup.andOr ? "AND" : "OR";

        // 如果只有一个条件，直接转换为 condition
        if (filterGroup.filter.length === 1) {
          const condition = filterGroup.filter[0];
          const convertedCondition = this.convertConditionToExpression(condition);
          if (convertedCondition) {
            children.push(convertedCondition);
          }
        } else {
          // 多个条件，转换为 group
          const groupChildren = [];
          filterGroup.filter.forEach((condition) => {
            const convertedCondition = this.convertConditionToExpression(condition);
            if (convertedCondition) {
              groupChildren.push(convertedCondition);
            }
          });

          if (groupChildren.length > 0) {
            children.push({
              type: "group",
              logic: groupLogic,
              children: groupChildren
            });
          }
        }
      });

      return {
        logic: topLogic,
        children: children
      };
    },
    // 转换单个条件
    convertConditionToExpression(condition) {
      if (!condition || !condition.dim) {
        return null;
      }

      let operator = condition.condition;

      return {
        type: "condition",
        labelCode: condition.dim,
        operator: operator,
        value: condition.dimValue
      };
    },
    // 将 Expression 格式转换为 unionForm 格式（反向转换）
    convertExpressionToUnionForm(expression) {
      if (!expression) {
        return {
          timeRange1: [],
          timeRange2: [],
          timeRange3: [],
          domains: []
        };
      }

      let expressionData;
      if (typeof expression === 'string') {
        try {
          expressionData = JSON.parse(expression);
        } catch (e) {
          console.error('解析 expression 失败:', e);
          return {
            timeRange1: [],
            timeRange2: [],
            timeRange3: [],
            domains: []
          };
        }
      } else {
        expressionData = expression;
      }

      if (!expressionData || !expressionData.children || expressionData.children.length === 0) {
        return {
          timeRange1: [],
          timeRange2: [],
          timeRange3: [],
          domains: []
        };
      }

      const domains = [];

      // 遍历 children，转换为 domains
      expressionData.children.forEach((child, index) => {
        if (child.type === 'condition') {
          // 单个条件
          const domainItem = this.convertConditionToDomainItem(child);
          if (domainItem) {
            domains.push([domainItem]);
          }
        } else if (child.type === 'group') {
          // 分组条件
          const groupDomains = [];
          if (child.children && child.children.length > 0) {
            child.children.forEach((condition) => {
              const domainItem = this.convertConditionToDomainItem(condition);
              if (domainItem) {
                // 设置分组内的逻辑关系
                domainItem.apposition = child.logic === 'OR' ? '或' : '且';
                groupDomains.push(domainItem);
              }
            });
          }
          if (groupDomains.length > 0) {
            domains.push(groupDomains);
          }
        }
      });

      return {
        timeRange1: [],
        timeRange2: [],
        timeRange3: [],
        domains: domains
      };
    },
    // 将 condition 转换为 domainItem
    convertConditionToDomainItem(condition) {
      if (!condition || condition.type !== 'condition' || !condition.labelCode) {
        return null;
      }

      // 转换操作符：从 "EQUAL", "GREATER_EQUAL" 等转换为中文
      const operatorMap = {
        'EQUAL': '等于',
        'UNEQUAL': '不等于',
        'GREATER': '大于',
        'GREATER_EQUAL': '大于等于',
        'LESS': '小于',
        'LESS_EQUAL': '小于等于',
        'IN_INTERVAL': '在区间'
      };

      const calc = operatorMap[condition.operator] || '等于';

      // 处理值：需要根据操作符和值类型来正确处理
      let value = condition.value;

      // 如果操作符是"在区间"，值应该是数组（时间范围或日期范围）
      if (calc === '在区间') {
        if (Array.isArray(value) && value.length >= 2) {
          // 时间范围：转换为 moment 对象数组
          value = [
            value[0] ? (typeof value[0] === 'string' ? moment(value[0]) : value[0]) : null,
            value[1] ? (typeof value[1] === 'string' ? moment(value[1]) : value[1]) : null
          ];
        } else if (!Array.isArray(value)) {
          value = [null, null];
        }
      } else {
        // 其他操作符
        // 从 tagAll.children 中查找标签的实际类型
        let tagType = null;
        if (this.tagAll && this.tagAll.children && this.tagAll.children[condition.labelCode]) {
          tagType = this.tagAll.children[condition.labelCode].type;
        }

        if (Array.isArray(value)) {
          // 如果是数组
          if (value.length > 0) {
            if (tagType === 'date' || tagType === 'time') {
              // 时间/日期类型，转换为moment对象数组
              value = [typeof value[0] === 'string' ? moment(value[0]) : value[0]];
            } else if (tagType === 'list') {
              // 多选类型，保留整个数组
              value = value;
            } else {
              // 其他类型（value、search），取第一个元素
              value = value[0];
            }
          } else {
            value = null;
          }
        } else if (value !== null && value !== undefined) {
          // 单个值
          if (tagType === 'date' || tagType === 'time') {
            // 时间/日期类型，转换为moment对象
            value = [typeof value === 'string' ? moment(value) : value];
          } else if (tagType === 'list') {
            // 多选类型，转换为数组
            value = [value];
          }
          // 其他类型（value、search）保持原样
        }
      }

      // 根据 labelCode 查找标签路径（如果 tagAll.options 已加载）
      let tag_name = [condition.labelCode]; // 默认值
      if (this.tagAll.options && this.tagAll.options.length > 0) {
        const tagPath = this.findLabelPathByCode(condition.labelCode, this.tagAll.options);
        if (tagPath.length > 0) {
          tag_name = tagPath;
        }
      }

      // 从 tagAll.children 中查找标签的实际类型
      let valueOptionsType = 'search'; // 默认类型
      if (this.tagAll && this.tagAll.children && this.tagAll.children[condition.labelCode]) {
        valueOptionsType = this.tagAll.children[condition.labelCode].type || 'search';
      }

      return {
        apposition: "且",
        tag_id: condition.labelCode,
        tag_name: tag_name, // 使用查找的路径
        calc: calc,
        calcOptions: [],
        value: value,
        valueOptions: [],
        valueOptionsType: valueOptionsType,
        key: Date.now() + Math.random()
      };
    },
    // 根据 labelCode 在 tagAll.options 中查找节点并返回完整路径（value 数组）
    findLabelPathByCode(labelCode, options) {
      if (!labelCode || !options || !Array.isArray(options)) {
        return [];
      }

      const targetCode = String(labelCode);
      const path = [];

      const dfs = (nodes, trail) => {
        if (!Array.isArray(nodes)) return false;
        for (let i = 0; i < nodes.length; i++) {
          const node = nodes[i];
          if (!node) continue;

          // 使用 value 构建路径
          const currentValue = node.value !== undefined && node.value !== null ? node.value : node.key;
          const nextTrail = trail.concat([currentValue]);

          // 检查当前节点的 value 是否匹配 labelCode（主要匹配方式）
          if (node.value !== undefined && node.value !== null && String(node.value) === targetCode) {
            path.splice(0, path.length, ...nextTrail);
            return true;
          }

          // 备用匹配：key 或 label
          if (String(node.key) === targetCode || (node.label && String(node.label) === targetCode)) {
            path.splice(0, path.length, ...nextTrail);
            return true;
          }

          // 检查子节点
          if (node.children && Array.isArray(node.children) && node.children.length > 0) {
            if (dfs(node.children, nextTrail)) return true;
          }
        }
        return false;
      };

      dfs(options, []);
      return path;
    },
    // 根据 dim_level_parent 在 treeData 中补全层级路径，返回 [rootKey, ..., parentKey]
    getLevelPathByParentKey(parentKey) {
      if (!parentKey || !this.treeData || !Array.isArray(this.treeData) || this.treeData.length === 0) {
        return [];
      }

      // 保持与 treeData 中 key 的原始类型一致（不要强转数字）
      const targetKey = parentKey;
      const path = [];
      const dfs = (nodes, trail) => {
        if (!Array.isArray(nodes)) return false;
        for (let i = 0; i < nodes.length; i++) {
          const node = nodes[i];
          if (!node || node.key === undefined || node.key === null) continue;

          const currentKey = node.key;
          const nextTrail = trail.concat([currentKey]);

          // 尝试多种匹配方式：严格相等、字符串相等、数字相等
          if (currentKey === targetKey ||
              String(currentKey) === String(targetKey) ||
              Number(currentKey) === Number(targetKey)) {
            path.splice(0, path.length, ...nextTrail);
            return true;
          }

          if (node.children && Array.isArray(node.children) && node.children.length > 0) {
            if (dfs(node.children, nextTrail)) return true;
          }
        }
        return false;
      };
      dfs(this.treeData, []);
      return path.length ? path : [];
    },
    // 获取标签树菜单（用于保存弹窗的标签层级级联选择器）
    getTagTreeMenu() {
      try {
        let body = {
          tenantId: localStorage.getItem("tenantId"),
        };
        tagManagementService
          .getFitlerMyTagTree(this, { params: body })
          .then(
            function (response) {
              let res = response.data;
              if (res.code == "200") {
                if (res.data && res.data.length) {
                  res.data.forEach((item) => {
                    if (item.children) {
                      item.children.forEach((childItem) => {
                        if (childItem.children) {
                          childItem.children.forEach((leaf) => {
                            leaf.isLeaf = true;
                          });
                        }
                      });
                    }
                  });
                  this.treeData = res.data;

                  // 如果是编辑模式，更新标签层级路径
                  const routeParams = this.$route.params;
                  if (routeParams.id || routeParams.dim_code) {
                    if (routeParams.dim_level_parent) {
                      this.$nextTick(() => {
                        const levelPath = this.getLevelPathByParentKey(routeParams.dim_level_parent);
                        if (levelPath.length > 0) {
                          this.saveForm.LabelDimParent = levelPath;
                        } else {
                          // 如果找不到路径，尝试使用 dim_level_parent 作为单元素数组
                          this.saveForm.LabelDimParent = [routeParams.dim_level_parent];
                        }
                      });
                    }
                  }
                } else {
                  this.treeData = [];
                }
              } else {
                if (res.code !== "400") {
                  this.$message.error(res.message);
                }
                this.treeData = [];
              }
            }.bind(this)
          )
          .catch((response) => {
            console.log(response);
            this.treeData = [];
          });
      } catch (error) {
        console.log(error);
        this.treeData = [];
      }
    },
    // 加载编辑数据
    loadEditData(routeParams) {
      // 填充 saveForm
      this.saveForm = {
        CalcMode: routeParams.calc_mode || routeParams.CalcMode || "offline",
        RuleName: routeParams.dim_name_cn || routeParams.RuleName || "",
        RuleNameEN: routeParams.dim_name_en || routeParams.RuleNameEN || "",
        LabelDimCode: routeParams.dim_code || routeParams.LabelDimCode || "",
        LabelDimParent: routeParams.LabelDimParent || [],
        Description: routeParams.description || routeParams.Description || "",
        Status: routeParams.status !== undefined ? routeParams.status : (routeParams.Status !== undefined ? routeParams.Status : 1)
      };

      // 如果有 dim_level_parent，需要查找完整的路径（等待 treeData 加载完成后）
      if (routeParams.dim_level_parent) {
        const setLabelDimParentPath = () => {
          if (this.treeData && this.treeData.length > 0) {
            const levelPath = this.getLevelPathByParentKey(routeParams.dim_level_parent);
            if (levelPath.length > 0) {
              this.saveForm.LabelDimParent = levelPath;
            } else {
              // 如果找不到，尝试使用 dim_level_parent 作为单元素数组
              this.saveForm.LabelDimParent = [routeParams.dim_level_parent];
            }
          } else {
            setTimeout(setLabelDimParentPath, 100);
          }
        };
        this.$nextTick(() => {
          setLabelDimParentPath();
        });
      }

      // 如果有 expression，转换为 unionForm
      if (routeParams.expression) {
        // 等待 tagAll.options 加载完成后再转换
        const convertExpression = () => {
          if (this.tagAll.options && this.tagAll.options.length > 0) {
            const unionFormData = this.convertExpressionToUnionForm(routeParams.expression);
            this.unionForm = {
              ...this.unionForm,
              ...unionFormData
            };

            // 更新所有 tag_name 路径（使用 $nextTick 确保 DOM 更新）
            this.$nextTick(() => {
              this.updateTagNamesFromOptions();

              // 需要加载标签选项数据（等待 tagAll.children 加载完成）
              const loadOptions = () => {
                if (this.tagAll && this.tagAll.children) {
                  this.loadTagOptionsForEdit();
                } else {
                  setTimeout(loadOptions, 100);
                }
              };
              loadOptions();
            });
          } else {
            // 如果 tagAll.options 还未加载，等待一下再试
            setTimeout(convertExpression, 100);
          }
        };

        this.$nextTick(() => {
          convertExpression();
        });
      }
    },
    // 根据 tagAll.options 更新 unionForm 中所有 tag_name 路径
    updateTagNamesFromOptions() {
      if (!this.tagAll.options || this.tagAll.options.length === 0) {
        return;
      }

      if (this.unionForm.domains && this.unionForm.domains.length > 0) {
        this.unionForm.domains.forEach((domainGroup, groupIndex) => {
          if (Array.isArray(domainGroup)) {
            domainGroup.forEach((domainItem, itemIndex) => {
              if (domainItem.tag_id) {
                const tagPath = this.findLabelPathByCode(domainItem.tag_id, this.tagAll.options);
                if (tagPath.length > 0) {
                  // 使用 Vue.set 确保响应式更新
                  this.$set(this.unionForm.domains[groupIndex][itemIndex], 'tag_name', tagPath);
                } else {
                  // 如果找不到路径，至少保留 tag_id 作为单元素数组
                  if (!domainItem.tag_name || domainItem.tag_name.length === 0) {
                    this.$set(this.unionForm.domains[groupIndex][itemIndex], 'tag_name', [domainItem.tag_id]);
                  }
                }
              }
            });
          }
        });
      }
    },
    // 为编辑模式加载标签选项数据
    loadTagOptionsForEdit() {
      // 等待 tagAll.children 加载完成
      if (!this.tagAll || !this.tagAll.children) {
        setTimeout(() => {
          this.loadTagOptionsForEdit();
        }, 100);
        return;
      }

      // 遍历 unionForm.domains，为每个条件加载标签选项（calc和valueOptions）
      if (this.unionForm.domains && this.unionForm.domains.length > 0) {
        this.unionForm.domains.forEach((domainGroup, groupIndex) => {
          if (Array.isArray(domainGroup)) {
            domainGroup.forEach((domainItem, itemIndex) => {
              if (domainItem.tag_id) {
                // 保存已有的 calc 值
                const existingCalc = domainItem.calc;

                // 获取标签的 valueOptionsType 和 valueOptions
                const tag_id = domainItem.tag_id;
                const valueOptions = this.tagAll.children[tag_id];

                if (valueOptions) {
                  const valueOptionsType = valueOptions.type;
                  domainItem.valueOptionsType = valueOptionsType;

                  // 设置 calcOptions（但不清空已有的 calc）
                  this.setCalcOptionsForEdit(groupIndex, itemIndex, valueOptions);

                  // 恢复已有的 calc 值
                  if (existingCalc) {
                    domainItem.calc = existingCalc;
                  }

                  // 根据类型处理值（确保格式正确）
                  this.processValueByType(domainItem, valueOptionsType, existingCalc);

                  // 根据类型加载 valueOptions
                  if (valueOptionsType === 'value') {
                    // 数值类型，不需要加载选项
                    domainItem.valueOptions = [];
                    if (!domainItem.value && domainItem.value !== 0) {
                      domainItem.value = '';
                    }
                  } else if (valueOptionsType === 'search') {
                    // 搜索类型，不需要加载选项
                    domainItem.valueOptions = [];
                    if (!domainItem.value) {
                      domainItem.value = undefined;
                    }
                    this.tagValueList = [];
                  } else {
                    // list、date、time 类型需要加载选项
                    const body = {
                      dim_code: tag_id
                    };
                    addUserGroupService.getDimTagValue(this, { params: body }).then((response) => {
                      const res = response.data;
                      if (res.code === '200') {
                        domainItem.valueOptions = res.data;
                        // 如果是 list 类型，确保 value 是数组，并且值是选项中的 tag_val
                        if (valueOptionsType === 'list') {
                          if (!domainItem.value || !Array.isArray(domainItem.value)) {
                            domainItem.value = [];
                          } else {
                            // 确保值格式正确（应该是 tag_val 数组）
                            domainItem.value = domainItem.value.map(v => {
                              // 如果已经是字符串或数字，直接返回
                              if (typeof v === 'string' || typeof v === 'number') {
                                return v;
                              }
                              // 如果是对象，尝试获取 tag_val
                              return v.tag_val || v.value || v;
                            });
                          }
                        }
                      }
                    }).catch((error) => {
                      console.error('加载标签值选项失败:', error);
                      domainItem.valueOptions = [];
                    });
                  }
                } else {
                  // 如果找不到 valueOptions，尝试通过 tag_id 获取
                  console.warn('未找到标签选项，tag_id:', tag_id);
                  domainItem.valueOptions = [];
                }
              }
            });
          }
        });
      }
    },
    // 为编辑模式设置 calcOptions（不清空已有的 calc 值）
    setCalcOptionsForEdit(index, childIndex, selectValueOptions) {
      this.unionForm.domains[index][childIndex].calcOptions = [];
      if (selectValueOptions.type == 'value') {
        this.unionForm.domains[index][childIndex].calcOptions = [
          {
            value: "等于",
            label: this.$t('message.addUserGroup.EqualsTo')
          },
          {
            value: "大于",
            label: this.$t('message.addUserGroup.GreaterThan')
          },
          {
            value: "大于等于",
            label: this.$t('message.addUserGroup.GreaterThanOrEqualTo')
          },
          {
            value: "小于",
            label: this.$t('message.addUserGroup.LessThan')
          },
          {
            value: "小于等于",
            label: this.$t('message.addUserGroup.LessThanOrEqualTo')
          }
        ];
      } else if (selectValueOptions.type == 'time') {
        this.unionForm.domains[index][childIndex].calcOptions = [
          {
            value: "在区间",
            label: this.$t('message.addUserGroup.InInterval')
          }
        ];
        // 编辑模式下，如果已有值则不重置
        if (!this.unionForm.domains[index][childIndex].value) {
          this.unionForm.domains[index][childIndex].value = [];
        }
      } else if (selectValueOptions.type == 'date') {
        this.unionForm.domains[index][childIndex].calcOptions = [
          {
            value: "等于",
            label: this.$t('message.addUserGroup.EqualsTo')
          },
          {
            value: "在区间",
            label: this.$t('message.addUserGroup.InInterval')
          }
        ];
        // 编辑模式下，如果已有值则不重置
        if (!this.unionForm.domains[index][childIndex].value) {
          this.unionForm.domains[index][childIndex].value = [];
        }
      } else if (selectValueOptions.type == 'list') {
        this.unionForm.domains[index][childIndex].calcOptions = [
          {
            value: "等于",
            label: this.$t('message.addUserGroup.EqualsTo')
          },
          {
            value: "不等于",
            label: this.$t('message.addUserGroup.NotEqualTo')
          },
        ];
      } else {
        this.unionForm.domains[index][childIndex].calcOptions = [
          {
            value: "等于",
            label: this.$t('message.addUserGroup.EqualsTo')
          }
        ];
      }
      // 注意：这里不清空 calc，保留已有的值
    },
    // 根据类型处理值（确保格式正确）
    processValueByType(domainItem, valueOptionsType, calc) {
      if (!domainItem.value && domainItem.value !== 0) {
        // 如果没有值，根据类型设置默认值
        if (valueOptionsType === 'time' || valueOptionsType === 'date') {
          if (calc === '在区间') {
            domainItem.value = [null, null];
          } else {
            domainItem.value = [];
          }
        } else if (valueOptionsType === 'list') {
          domainItem.value = [];
        }
        return;
      }

      // 处理已有值
      if (valueOptionsType === 'time' || valueOptionsType === 'date') {
        // 时间/日期类型：需要转换为 moment 对象
        if (calc === '在区间') {
          // 时间范围：应该是包含两个 moment 对象的数组
          if (Array.isArray(domainItem.value)) {
            if (domainItem.value.length >= 2) {
              domainItem.value = [
                domainItem.value[0] ? (this.isMoment(domainItem.value[0]) ? domainItem.value[0] : moment(domainItem.value[0])) : null,
                domainItem.value[1] ? (this.isMoment(domainItem.value[1]) ? domainItem.value[1] : moment(domainItem.value[1])) : null
              ];
            } else {
              domainItem.value = [null, null];
            }
          } else {
            domainItem.value = [null, null];
          }
        } else {
          // 单个时间/日期：应该是包含一个 moment 对象的数组
          if (Array.isArray(domainItem.value)) {
            if (domainItem.value.length > 0) {
              domainItem.value = [
                domainItem.value[0] ? (this.isMoment(domainItem.value[0]) ? domainItem.value[0] : moment(domainItem.value[0])) : null
              ];
            } else {
              domainItem.value = [null];
            }
          } else {
            domainItem.value = [domainItem.value ? (this.isMoment(domainItem.value) ? domainItem.value : moment(domainItem.value)) : null];
          }
        }
      } else if (valueOptionsType === 'list') {
        // 多选类型：确保是数组
        if (!Array.isArray(domainItem.value)) {
          domainItem.value = [domainItem.value];
        }
      }
    },
    // 判断是否是 moment 对象
    isMoment(obj) {
      return obj && typeof obj === 'object' && obj._isAMomentObject === true;
    },
    // 查询人群人数
    loadPopulation() {
      // this.time_range = "";
      this.popNum = 0;
      this.loadingSpin = true;
      let unionFormValid = true;
      if (this.unionForm.domains.length > 0) {
        unionFormValid = false;
        this.$refs.unionForm.validate(valid => {
          if (valid) {
            unionFormValid = true;
          }
        });
      }
      let differentFormValid = true;
      if (this.differentForm.domains.length > 0) {
        differentFormValid = false;
        this.$refs.differentForm.validate(valid => {
          if (valid) {
            differentFormValid = true;
          }
        });
      }
      if (!unionFormValid || !differentFormValid) {
        this.$message.error(this.$t('message.addUserGroup.CompletetheConditions'));
        return;
      }

      let calc = this.getCalc();
      this.reload = true;

      let body = {
        // calc: JSON.stringify(calc),
        // time_range:this.time_range.toString()
        ...calc
      };
      addUserGroupServiceV2.loadPopulationSize(this, { data: body }).then(function (response) {
        let res = response.data;
        if (res.code == '200') {
          this.popNum = res.data;
          loadPopNum = res.data;
          setTimeout(() => {
            this.reload = false;
            this.loadingSpin = false;
            this.$message.success(this.$t('message.customGroup.TheTotalAudienceCountIs') + this.showThousandNum(this.popNum) + this.$t('message.customGroup.people'))
          }, 300);
        }
      }.bind(this)).catch(response => {
        console.log(response);
      });
      this.reload = false;
      // this.loadingSpin = false;
    },
    disabledTest() {
      return true;
    },
    // 保存Modal
    openSaveModal() {
      if (this.unionForm.domains.length == 0) {
        this.$message.error(this.$t('message.addUserGroup.AddFilteringModule'));
      } else {
        this.spinningBtn = false
        let unionFormValid = true;
        if (this.unionForm.domains.length > 0) {
          unionFormValid = false;
          this.$refs.unionForm.validate(valid => {
            if (valid) {
              unionFormValid = true;
            }
          });
        }
        let differentFormValid = true;
        if (this.differentForm.domains.length > 0) {
          differentFormValid = false;
          this.$refs.differentForm.validate(valid => {
            if (valid) {
              differentFormValid = true;
            }
          });
        }
        if (!unionFormValid || !differentFormValid) {
          this.$message.error(this.$t('message.addUserGroup.CompletetheConditions'));
          return;
        }

        let disabled_flag = this.disabledTest();
        if (!disabled_flag) {
          this.$message.error(this.$t('message.addUserGroup.tip1'));
          return;
        }

        // 预览并保存 直接出人数 并且加遮罩
        this.loadPopulation();
        // 从路由参数初始化表单数据（如果是编辑模式，保留已加载的数据）
        const routeParams = this.$route.params;
        const isEdit = routeParams.id || routeParams.dim_code;

        // 如果是编辑模式且 saveForm 已经有数据，保留现有数据；否则从路由参数初始化
        if (!isEdit || !this.saveForm.RuleName) {
          // 处理标签层级路径
          let labelDimParentPath = routeParams.levelPath || routeParams.LabelDimParent || this.saveForm.LabelDimParent || [];
          if (routeParams.dim_level_parent && (!labelDimParentPath || labelDimParentPath.length === 0)) {
            // 如果有 dim_level_parent 但没有路径，需要查找完整路径
            if (this.treeData && this.treeData.length > 0) {
              const foundPath = this.getLevelPathByParentKey(routeParams.dim_level_parent);
              if (foundPath.length > 0) {
                labelDimParentPath = foundPath;
              } else {
                labelDimParentPath = [routeParams.dim_level_parent];
              }
            } else {
              labelDimParentPath = [routeParams.dim_level_parent];
            }
          }

          this.saveForm = {
            CalcMode: routeParams.calc_mode || routeParams.calcMode || this.saveForm.CalcMode || "offline",
            RuleName: routeParams.dim_name_cn || routeParams.nameCn || routeParams.RuleName || this.saveForm.RuleName || "",
            RuleNameEN: routeParams.dim_name_en || routeParams.nameEn || routeParams.RuleNameEN || this.saveForm.RuleNameEN || "",
            LabelDimCode: routeParams.dim_code || routeParams.fieldName || routeParams.LabelDimCode || this.saveForm.LabelDimCode || "",
            LabelDimParent: labelDimParentPath,
            Description: routeParams.description || routeParams.Description || this.saveForm.Description || "",
            Status: routeParams.status !== undefined ? routeParams.status : (routeParams.Status !== undefined ? routeParams.Status : (this.saveForm.Status !== undefined ? this.saveForm.Status : 1))
          };
        }
        this.$nextTick(() => {
          this.saveModal = true;
        })
      }
    },
    saveBtn() {
      this.$refs.saveForm.validate(valid => {
        if (valid) {
          this.spinningBtn = true;
          try {
            const routeParams = this.$route.params;
            const isEdit = routeParams.id !== undefined;

            // 获取计算表达式数据并转换为目标格式
            const calcData = this.getCalc();
            const convertedExpression = this.convertCalcToExpression(calcData);
            const expression = convertedExpression;

            // 准备保存的标签数据
            const payload = {
              LabelDimCode: this.saveForm.LabelDimCode,
              RuleName: this.saveForm.RuleName,
              RuleNameEN: this.saveForm.RuleNameEN,
              LabelDimParent: Array.isArray(this.saveForm.LabelDimParent) && this.saveForm.LabelDimParent.length
                ? parseInt(this.saveForm.LabelDimParent[this.saveForm.LabelDimParent.length - 1])
                : 0,
              LabelDimType: 'rule',
              CalcMode: this.saveForm.CalcMode,
              Description: this.saveForm.Description || '',
              Status: this.saveForm.Status,
              UserName: localStorage.getItem("userName") || "",
              Expression: expression
            };

            if (isEdit) {
              // 编辑标签
              payload.Id = routeParams.id;
              tagManagementService.updateRuleLabel(this, { data: payload }).then((response) => {
                const res = response.data;
                if (res.code === "200") {
                  this.$message.success(this.$t('message.DataSetTagManagement.updateSuccess'), 2);
                  setTimeout(() => {
                    this.saveModal = false;
                    this.$router.push({
                      path: '/authority/tagManagement'
                    });
                  }, 600);
                } else {
                  this.$message.error(res.message || this.$t('message.DataSetTagManagement.updateFail'), 2);
                }
                this.spinningBtn = false;
              }).catch((error) => {
                console.error(error);
                this.$message.error(this.$t('message.DataSetTagManagement.operateFail'), 2);
                this.spinningBtn = false;
              });
            } else {
              // 新增标签
              tagManagementService.createRuleLabel(this, { data: payload }).then((response) => {
                const res = response.data;
                if (res.code === "200") {
                  this.$message.success(this.$t('message.DataSetTagManagement.createSuccess'), 2);
                  setTimeout(() => {
                    this.saveModal = false;
                    this.$router.push({
                      path: '/authority/tagManagement'
                    });
                  }, 600);
                } else {
                  this.$message.error(res.message || this.$t('message.DataSetTagManagement.createFail'), 2);
                }
                this.spinningBtn = false;
              }).catch((error) => {
                console.error(error);
                this.$message.error(this.$t('message.DataSetTagManagement.operateFail'), 2);
                this.spinningBtn = false;
              });
            }
          } catch (error) {
            console.error(error);
            this.$message.error(this.$t('message.DataSetTagManagement.operateFail'), 2);
            this.spinningBtn = false;
          }
        } else {
          return false;
        }
      });
    },
    closeSaveModal() {
      this.$refs.saveForm.resetFields();
      this.saveModal = false;
    },
    // 时间格式化
    showTime(value) {
      return moment(value).format("YYYY-MM-DD");
    },
    showTime2(value) {
      return utils.formatDate(value, "yyyy-MM-dd hh:mm:ss");
    },
    // 数字的千位分隔符
    showThousandNum(value) {
      return utils.showThousandNumber(value)
    },
    // 格式化复制人群时的数据
    getDomains(form) {
      let union_length = form.domains.length;
      if (typeof form.timeRange1[0] != 'undefined' && form.timeRange1[0].length > 10) {
        let range1_start = moment(new Date(form.timeRange1[0].substring(0, 10)));
        let range1_end = moment(new Date(form.timeRange1[1].substring(0, 10)));
        form.timeRange1 = [range1_start, range1_end];
      }
      if (typeof form.timeRange2[0] != 'undefined' && form.timeRange2[0].length > 10) {
        let range2_start = moment(new Date(form.timeRange2[0].substring(0, 10)));
        let range2_end = moment(new Date(form.timeRange2[1].substring(0, 10)));
        form.timeRange2 = [range2_start, range2_end];
      }
      if (typeof form.timeRange3[0] != 'undefined' && form.timeRange3[0].length > 10) {
        let range3_start = moment(new Date(form.timeRange3[0].substring(0, 10)));
        let range3_end = moment(new Date(form.timeRange3[1].substring(0, 10)));
        form.timeRange3 = [range3_start, range3_end];
      }
      for (let i = 0; i < union_length; i++) {
        let union_child_length = form.domains[i].length;
        for (let ch_inx = 0; ch_inx < union_child_length; ch_inx++) {
          let child_valueOptions = form.domains[i][ch_inx].valueOptions;
          let child_value = form.domains[i][ch_inx].value;
          if (typeof child_valueOptions[0] != 'undefined' && child_valueOptions[0].label == 'time') {
            form.domains[i][ch_inx].value = [moment(new Date(child_value[0].substring(0, 10))), moment(new Date(child_value[1].substring(0, 10)))];
          }
        }
      }
      return form;
    },
    // 时间选择器禁用时间
    disabledDateRange(date) {
      let start = utils.formatDate(date._d, "yyyyMMdd");
      let end = utils.formatDate(new Date(), "yyyyMMdd");
      if (start > end) {
        return true;
      }
      return false;
    },
    disabledRangeTime(current) {
      return current && current > moment().endOf('day');
    },
  }
}
</script>
<style scoped>
.button-div {
  margin-top: 30px;
  float: right;
}

.button-div button,
.inner-add-filter button {
  margin-left: 20px;
}

.check-box-div {
  line-height: 32px;
  margin-top: 30px;
  float: left;
}

.filter-card {
  margin-top: 30px;
}

.inner-add-filter {
  float: right;
}

.close-total-filter {
  float: right;
  margin: -20px -15px;
}

.filter-card-different {
  margin-top: 30px;
  background: #f5f5f5;
}

.different-title {
  font-size: 14px;
  font-weight: 500;
  line-height: 22px;
  margin-bottom: 30px;
}

.my-tag.ant-tag {
  margin-bottom: 20px;
  background-color: rgba(239, 226, 81, 0.4);
  border-color: orange;
  /*color: orange;*/
  color: black;
  cursor: pointer;
}

.tab-no-border {
  margin-bottom: -33px;
}

/*标签预览背景色*/
.btn .ant-btn {
  background-image: linear-gradient(to right, #FFBC0D, #FBBE00, #FBBE00, #FBBE00, #FBBE00, #FFBC0D);
}

.unionFormCard {
  border: 1px solid rgba(11, 28, 57, 0.05);
  border-radius: 8px;
  background: #ffffff;
  box-shadow: 0px 0px 6px 4px rgba(11, 28, 57, 0.05);
}



.collapse-panel-mytitle::before {
  content: "";
  width: 5px;
  height: 26px;
  position: absolute;
  top: 10px;
  left: 6px;
  background: #efe251;
}

.yellow {
  color: #FFBC0D;

}

.tab-and-or ::v-deep .ant-tabs-card-bar .ant-tabs-tab {
  background: #ffffff !important;
  font-weight: 400;
  color: #D8D8D8;
  font-size: 14px !important;
  border-radius: 4px !important;
  border: 1px solid #D8D8D8;
}

.tab-and-or ::v-deep .ant-tabs-card-bar .ant-tabs-tab-active.ant-tabs-tab {
  background: #000000 !important;
  border-radius: 4px !important;
  font-weight: 400 !important;
  color: var(--main-color) !important;
  font-size: 14px !important;
  background-image: none !important;
  box-shadow: none;
}

.tab-and-or ::v-deep .ant-tabs-tab:nth-child(2) {
  margin-left: 20px;
}

.header-title ::v-deep .ant-card-head-title {
  font-weight: 600 !important;
}

.header-title ::v-deep .ant-cascader-menu-item-active:not(.ant-cascader-menu-item-disabled),
.header-title ::v-deep .ant-cascader-menu-item-active:not(.ant-cascader-menu-item-disabled):hover,
.header-title ::v-deep .ant-select-dropdown-menu-item-selected,
.header-title ::v-deep .ant-checkbox-checked .ant-checkbox-inner {
  background-color: var(--main-color) !important;
}
</style>