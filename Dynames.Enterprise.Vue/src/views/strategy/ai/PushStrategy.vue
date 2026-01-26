<template>
  <div style="height: 100vh;background-color: rgb(248,248,248)">
    <!--  header-->
    <a-page-header style="width: 105%;margin-left: -20px">
      <template slot="tags">
        <a-breadcrumb>
          <a-breadcrumb-item href="">
            <a-icon type="rocket"/>
            <span>{{ $t('message.strategyStore.preciseComm') }}</span>
          </a-breadcrumb-item>
          <a-breadcrumb-item href="">
            <a-icon type="book"/>
            <span>{{ $t('message.strategyStore.strategyLibrary') }}</span>
          </a-breadcrumb-item>
        </a-breadcrumb>
        <div class="expand-box" @click="onClickExpand">
          {{ isExpand ? '点击收缩' : '点击展开' }}
          <img v-if="isExpand" class="expand-icon" src="@/assets/contract-icon.png">
          <img v-else class="expand-icon" src="@/assets/expand-icon.png">
        </div>
      </template>
    </a-page-header>
    <div style="height: 30px"></div>

    <div v-if="isExpand">
      <div class="strategy-group">
        <div class="step-bar-box">
          <div class="step-bar-strip" :class="{ 'step-bar-strip-active': strategySelectList[0] }"></div>
          <div class="step-bar-round" :class="{ 'step-bar-round-active': strategySelectList[0] }"></div>
          <div class="step-bar-strip" :class="{ 'step-bar-strip-active': strategySelectList[0] }"></div>
        </div>
        <div class="strategy-item"
             :class="{ 'strategy-item-active': strategySelectList[0] && strategySelectList[0].id === strategy.id }"
             v-for="(strategy, index) in strategyClassList" :key="index" @click="onClickStrategy(strategy, 1)">
          <img :src="strategy.icon" class="strategy-icon"/>
          {{ strategy.name }}
        </div>
      </div>

      <div class="divider-box" v-if="strategyLevel2List.length > 0">
        <div class="step-bar-box">
          <div class="step-bar-strip step-bar-height"></div>
        </div>
        <div class="divider"></div>
      </div>

      <div class="strategy-group" v-if="strategyLevel2List.length > 0">
        <div class="step-bar-box">
          <div class="step-bar-strip" :class="{ 'step-bar-strip-active': strategySelectList[1] }"></div>
          <div class="step-bar-round" :class="{ 'step-bar-round-active': strategySelectList[1] }"></div>
          <div class="step-bar-strip" :class="{ 'step-bar-strip-active': strategySelectList[1] }"></div>
        </div>
        <div class="strategy-item"
             :class="{ 'strategy-item-active': strategySelectList[1] && strategySelectList[1].id === strategy.id }"
             v-for="(strategy, index) in strategyLevel2List" :key="index" @click="onClickStrategy(strategy, 2)">
          {{ strategy.name }}
        </div>
      </div>

      <div class="divider-box" v-if="strategyLevel3List.length > 0">
        <div class="step-bar-box">
          <div class="step-bar-strip step-bar-height"></div>
        </div>
        <div class="divider"></div>
      </div>


      <div class="strategy-group" v-if="strategyLevel3List.length > 0">
        <div class="step-bar-box">
          <div class="step-bar-strip" :class="{ 'step-bar-strip-active': strategySelectList[2] }"></div>
          <div class="step-bar-round" :class="{ 'step-bar-round-active': strategySelectList[2] }"></div>
          <div class="step-bar-strip" :class="{ 'step-bar-strip-active': strategySelectList[2] }"></div>
        </div>
        <div class="strategy-item"
             :class="{ 'strategy-item-active': strategySelectList[2] && strategySelectList[2].id === strategy.id }"
             v-for="(strategy, index) in strategyLevel3List" :key="index" @click="onClickStrategy(strategy, 3)">
          {{ strategy.name }}
        </div>
      </div>

      <div class="divider-box" v-if="strategyLevel4List.length > 0">
        <div class="step-bar-box">
          <div class="step-bar-strip step-bar-height"></div>
        </div>
        <div class="divider"></div>
      </div>

      <div class="strategy-group" v-if="strategyLevel4List.length > 0">
        <div class="step-bar-box">
          <div class="step-bar-strip" :class="{ 'step-bar-strip-active': strategySelectList[3] }"></div>
          <div class="step-bar-round" :class="{ 'step-bar-round-active': strategySelectList[3] }"></div>
          <div class="step-bar-strip" :class="{ 'step-bar-strip-active': strategySelectList[3] }"></div>
        </div>
        <div class="strategy-item"
             :class="{ 'strategy-item-active': strategySelectList[3] && strategySelectList[3].id === strategy.id }"
             v-for="(strategy, index) in strategyLevel4List" :key="index" @click="onClickStrategy(strategy, 4)">
          {{ strategy.name }}
        </div>
      </div>
    </div>
    <div v-else>
      <div class="strategy-group no-gap">
        <div class="strategy-item-box" v-for="(strategy, index) in strategySelectList" :key="index">
          <img v-if="index !== 0" src="@/assets/arrow-icon.png" class="arrow-icon"/>
          <div class="strategy-item strategy-item-active ">
            <img v-if="index === 0" :src="strategy.icon" class="strategy-icon"/>
            {{ strategy.name }}
          </div>
        </div>

      </div>
    </div>
    <div class="strategy-detail" v-if="activeStrategy">
      <div class="detail-header">{{ $t('message.strategyStore.strategyDetails') }}: {{ activeStrategy.name }}</div>
      <div class="detail-content">
        <div class="content-objective">
          <div class="content-header">
            {{ $t('message.strategyStore.businessPurpose') }}
          </div>
          <div class="objective-content-box">
            <div class="objective-content">
              {{ activeStrategy.objective }}
            </div>
          </div>

        </div>
        <div class="content-crowd">
          <div class="content-header">
            {{ $t('message.strategyStore.crowdDefinition') }}
          </div>
          <div class="crowd-content-box">
            <div class="crowd-content-item" v-for="(role,index) in activeStrategy.crowd" :key="index">
              <div class="role-type">{{ index !== 0 ? role.type : ' ' }}</div>
              <div class="role-desc">{{ role.desc }}</div>
            </div>
          </div>
        </div>
        <div class="content-setting">
          <div class="content-header">
            策略设置
          </div>
          <div class="setting-content-box">
            <div class="setting-item-box">
              <div>{{ $t('message.strategyStore.priority') }}</div>
              <div>{{ activeStrategy.priority }}</div>
            </div>
            <div class="setting-item-box">
              <div>{{ $t('message.strategyStore.commCycle') }}</div>
              <div>{{ activeStrategy.communicationDay }}</div>
            </div>
            <div class="setting-item-box">
              <div>{{ $t('message.strategyStore.controlGroupProportion') }}</div>
              <div>{{ activeStrategy.proportion }}{{ activeStrategy.proportion === '-' ? '' : '%' }}</div>
            </div>
            <div class="setting-item-box">
              <div>{{ $t('message.strategyStore.lockinPeriod') }}</div>
              <div>{{ activeStrategy.lockPeriod }}</div>
            </div>
          </div>
        </div>
        <div class="detail-operate">
          <!-- 策略修改 -->
          <a-button  :size="$globalSize"  class="operate-button" type="primary" @click="editStrategy">
            {{ $t('message.strategyStore.editStrategy') }}
          </a-button>
          <!-- 下一步 -->
          <a-button  :size="$globalSize"  class="operate-button" @click="nextSteptHandle" type="primary"> {{
              $t('message.commonUsage.next')
            }}
          </a-button>
        </div>
      </div>
    </div>
    <!--编辑策略-->
    <a-modal v-model="editStrategyShow" :title="$t('message.strategyManagement.operateTip2')" :maskClosable="false"
             width="800px" :okText="$t('message.commonUsage.save')">
      <template slot="footer">
        <a-button  :size="$globalSize"  key="submit" type="primary" @click="editStrategyShow = false">
          {{ $t('message.strategyStore.saveStrategy') }}
        </a-button>
        <a-button  :size="$globalSize"  type="primary" @click="editStrategyShow = false">
          {{ $t('message.commonUsage.cancel') }}
        </a-button>
      </template>
      <a-form-model ref="deliveryRuleForm" :rules="deliveryRules" :model="editStrategyForm" :label-col="{ span: 7 }"
                    :wrapper-col="{ span: 12 }">
        <a-form-model-item :label="$t('message.strategyStore.strategyID') + ':'">
          <a-input :size="$globalSize" type="text" v-model.trim="editStrategyForm.strategy_id" disabled/>
        </a-form-model-item>
        <a-form-model-item :label="$t('message.strategyStore.strategyName') + ':'" prop="strategy_name">
          <a-input :size="$globalSize" type="text" v-model.trim="editStrategyForm.strategy_name" :disabled="readonly"/>
        </a-form-model-item>
        <a-form-model-item :label="$t('message.strategyStore.strategyClassification') + ':'" prop="strategy_type_array">
          <a-cascader :size="$globalSize" :disabled="readonly" :options="strategyTypeList" :fieldNames="fieldNames"
                      @change="editStrategyTypeChange" v-model="editStrategyForm.strategy_type_array"/>
        </a-form-model-item>
        <a-form-model-item :label="$t('message.strategyStore.periodicdelivery') + ':'" prop="strategy_type">
          <a-radio-group :size="$globalSize" :disabled="readonly" v-model="editStrategyForm.strategy_type" @change="onChangeStrategyType">
            <a-radio :value="1"> {{ $t('message.strategyStore.singleTime') }}</a-radio>
            <a-radio :value="3"> {{ $t('message.strategyStore.workDay') }}</a-radio>
            <a-radio :value="4"> {{ $t('message.strategyStore.weekend') }}</a-radio>
            <a-radio :value="2"> {{ $t('message.strategyStore.cycle') }}</a-radio>
          </a-radio-group>
        </a-form-model-item>
        <a-form-model-item :label="$t('message.strategyStore.validityPeriod') + ':'" prop="expiry_date"
                           v-if="editStrategyForm.strategy_type === 1">
          <a-date-picker :size="$globalSize" :disabled="readonly" v-model="editStrategyForm.expiry_date" @change="expiryDatarChange"
                         format="YYYY-MM-DD"/>
        </a-form-model-item>
        <a-form-model-item :label="$t('message.strategyStore.validityPeriod') + ':'" prop="expiry_date" v-else>
          <a-range-picker  :size="$globalSize" :disabled="readonly" :disabled-date="disabledDate" format="YYYY-MM-DD"
                          @change="editStrategyExpiryDataPickerChange" v-model="editStrategyForm.expiry_date"/>
        </a-form-model-item>
        <a-form-item :label="$t('message.strategyManagement.Enterornotruleengine') + ':'">
          <a-radio-group :size="$globalSize" disabled style="width: 120%;" v-model="editStrategyForm.rule_engine">
            <a-radio :value="1"> {{ $t('message.commonUsage.yes') }}</a-radio>
            <a-radio :value="0"> {{ $t('message.commonUsage.no') }}</a-radio>
          </a-radio-group>
        </a-form-item>
        <a-form-model-item :label="$t('message.strategyStore.filteringRuleSelect') + ':'" class="filter-rule"
                           prop="filter_rule_type">
          <a-radio-group :size="$globalSize" :disabled="readonly" style="width: 120%;" v-model="editStrategyForm.filter_rule_type">
            <a-radio :value="1"> {{ $t('message.strategyStore.defaultFilterRule') }}<span class="rule-text">（{{
                $t('message.strategyStore.viewChangeFilters')
              }}）</span></a-radio>
            <a-radio :value="2">
              {{ $t('message.strategyStore.customizedFilters') }}
              <span class="rule-text">（{{ $t('message.strategyStore.controlCreateRule') }}）</span>
            </a-radio>
          </a-radio-group>
        </a-form-model-item>
        <a-form-model-item prop="filter_rules_json" v-if="editStrategyForm.filter_rule_type === 2" labelAlign="right"
                           :label-col="{ span: 10 }" :wrapper-col="{ span: 11 }"
                           :label="$t('message.strategyStore.selectCustomizedFilteringRules') + ':'">
          <a-select :size="$globalSize" :disabled="readonly" mode="multiple" v-model="editStrategyForm.filter_rules_json"
                    :placeholder="$t('message.strategyStore.selectChoose')">
            <a-select-option v-for="item in filterRules" :key="item.id" :value="item.id">
              {{ item.filter_rule_name_cn }}
            </a-select-option>
          </a-select>
        </a-form-model-item>
      </a-form-model>
      <a-form v-if="editStrategyForm.strategy_type == 2" :label-col="{ span: 5 }" :wrapper-col="{ span: 15 }">
        <span style="color:red;padding-left:15%"> {{ $t('message.strategyStore.defaultGregDate') }}</span>
        <a-form-item :label="$t('message.strategyStore.frequency')">
          <a-radio-group :size="$globalSize" :disabled="readonly" v-model="editStrategyForm.job_rate_type">
            <a-radio value="daily">{{ $t('message.strategyStore.perDay') }}(D)</a-radio>
            <a-radio value="weekly">{{ $t('message.strategyStore.everyWeek') }}(W)</a-radio>
            <a-radio value="monthly">{{ $t('message.strategyStore.perMonth') }}(M)</a-radio>
          </a-radio-group>
        </a-form-item>
        <a-form-item v-if="editStrategyForm.job_rate_type === 'daily'" style="margin-right: 50px">
          <a-radio-group :size="$globalSize" :disabled="readonly" style="padding-left:25%;"
                         v-model="editStrategyForm.job_rate_info.interval_type">
            <a-radio value="daily"> {{ $t('message.strategyStore.every') }}(V)
              <a-input-number :size="$globalSize" :disabled="readonly" style="width: 30%"
                              v-model="editStrategyForm.job_rate_info.interval_value" :min="1" :max="10"/>
              {{ $t('message.strategyStore.days') }}
            </a-radio>
            <br/><br/>
            <a-radio value="workday">{{ $t('message.strategyManagement.Everyworkday') }}(K)</a-radio>
            <br/><br/>
            <a-radio value="weekend">{{ $t('message.strategyStore.everyWeekend') }}(W)</a-radio>
          </a-radio-group>
        </a-form-item>
        <a-form-item v-if="editStrategyForm.job_rate_type === 'weekly'"
                     :label="$t('message.strategyStore.repeatInterval') + '(C)'">
          <a-input-number :size="$globalSize" :disabled="readonly" style="width: 30%" v-model="dateTypeWeek" :min="1" :max="7"/>
          {{ $t('message.strategyStore.weeksLater') }}
          <a-radio-group :size="$globalSize" :disabled="readonly" v-model="dateTypeWeek2">
            <a-radio v-for="(item, index) in Weekdays" :key="index" :value="index + 1">
              {{ item.day() }}
            </a-radio>
          </a-radio-group>
        </a-form-item>
        <a-form-item v-if="editStrategyForm.job_rate_type === 'monthly'">
          <div style="margin-left:22%">
            {{ $t('message.strategyStore.every') }}(A)
            <a-input-number :size="$globalSize" :disabled="readonly" style="width:25%" v-model="dateTypeMonth" :min="1" :max="12"
                            @change="dateTypeMonthChange"/>
            {{ $t('message.strategyStore.monthOnThe') }}
            <a-input-number :size="$globalSize" :disabled="readonly" style="width:25%" v-model="dateTypeMonth2" :min="1" :max="28"
                            @change="dateTypeMonthChange2"/>
            {{ $t('message.strategyStore.days') }}
          </div>
        </a-form-item>
      </a-form>
      <a-form :label-col="{ span: 7 }" :wrapper-col="{ span: 12 }">
        <a-form-item :label="$t('message.strategyStore.targetAud')">
          <a-select :size="$globalSize" v-model="editStrategyForm.segment_id" show-search placeholder="Select a person"
                    option-filter-prop="children" :filter-option="filterOption" :disabled="readonly">
            <a-select-option :disabled="readonly" v-for="(item, index) in peoples" :key="index" :value="item.group_id">
              {{ item.group_name }}
            </a-select-option>
          </a-select>
        </a-form-item>
        <a-form-item :label="$t('message.strategyStore.priorityLevelTargetAud')">
          <a-input-number :size="$globalSize" v-model="editStrategyForm.priority_rank" :min="1"/>
          <a-row style="color:red">
            <a-col :span="24">
              {{ $t('message.strategyStore.remarkTopPriority') }}
            </a-col>
          </a-row>
        </a-form-item>
        <a-form-item :label="$t('message.strategyStore.reserveCtrlGroup')">
          <a-radio-group :size="$globalSize" :disabled="readonly" v-model="editStrategyForm.if_control">
            <a-radio :value="1"> {{ $t('message.commonUsage.yes') }}</a-radio>
            <a-radio :value="2"> {{ $t('message.commonUsage.no') }}</a-radio>
          </a-radio-group>
        </a-form-item>
        <a-form-item :label="$t('message.strategyStore.numberProportion')" v-if="editStrategyForm.if_control === 1">
          <a-input-number :size="$globalSize" :disabled="readonly" v-model="editStrategyForm.control_rate" style="width: 66px"
                          :precision="2"
                          :step="0.01" :max="1" :min="0.00"
                          :parser="value => new Number((value).replace('%', '')) / 100"
                          :formatter="value => Math.floor(value * 100) + '%'"/>
        </a-form-item>
        <a-form-item :label="$t('message.strategyStore.numberControl')">
          <a-input-group compact>
            <a-select :size="$globalSize" :disabled="readonly" style="width: 70%" default-value="去重后固定数量"
                      v-model="editStrategyForm.segment_filter">
              <a-select-option value="去重后固定数量">{{
                  $t('message.strategyStore.fixedQuantityAfterDedup')
                }}
              </a-select-option>
              <a-select-option value="基于实际圈选结果">{{
                  $t('message.strategyStore.selectionResultsBased')
                }}
              </a-select-option>
              <a-select-option value="去重后最少数量">{{
                  $t('message.strategyStore.minNumberAfterDeduplication')
                }}
              </a-select-option>
              <a-select-option value="去重后最大数量">{{
                  $t('message.strategyStore.maxQtyAfterDedup')
                }}
              </a-select-option>
              <a-select-option value="特殊情况">{{ $t('message.strategyStore.specialOccasion') }}</a-select-option>
            </a-select>
            <a-input :size="$globalSize" :disabled="readonly" style="width: 30%" default-value=""/>
          </a-input-group>
        </a-form-item>
      </a-form>
    </a-modal>

    <!-- 策略投放信息   -->
    <a-modal v-model="visible7" on-ok="handleOk7" width="770px" :maskClosable="false">
      <template slot="title">
        <div style="text-align: center">{{ $t('message.strategyStore.strategyInformation') }}</div>
      </template>
      <template slot="footer">
        <a-button  :size="$globalSize"  key="submit" type="primary" :load="loading_step7" @click="handleOk7">
          {{ $t('message.commonUsage.next') }}
        </a-button>
      </template>
      <a-form-model  :model="strategyMain" ref="deliveryInformationRuleForm"
                    :rules="deliveryInformationRules">

        <a-form-model-item :label="$t('message.strategyStore.strategyName')" prop="strategy_name"
                           :label-col="{ span: 3 }"
                           :wrapper-col="{ span: 20 }">
          <a-input :size="$globalSize" :placeholder="$t('message.strategyStore.enterStrategyName')" type="text"
                   v-model="strategyMain.strategy_name" style="width:280px;"/>
        </a-form-model-item>
        <a-form-model-item :label="$t('message.strategyStore.periodicdelivery')" prop="strategy_type"
                           :label-col="{ span: 4 }" :wrapper-col="{ span: 20 }">
          <a-radio-group :size="$globalSize" v-model="strategyMain.strategy_type" @change="onChangeStrategyTypeRadio">
            <a-radio :value="1"> {{ $t('message.strategyStore.singleTime') }}</a-radio>
            <a-radio :value="3"> {{ $t('message.strategyStore.workDay') }}</a-radio>
            <a-radio :value="4"> {{ $t('message.strategyStore.weekend') }}</a-radio>
            <a-radio :value="2"> {{ $t('message.strategyStore.cycle') }}</a-radio>
          </a-radio-group>
          <a-select :size="$globalSize" :placeholder="$t('message.strategyStore.selectFrequency')" v-if="strategyMain.strategy_type == 2"
                    style="width:140px;" v-model="strategyMain.job_rate_type"
                    @change="value => changeRateType(value, 'add')">
            <a-select-option value="daily">
              {{ $t('message.strategyStore.perDay') }}(D)
            </a-select-option>
            <a-select-option value="weekly">
              {{ $t('message.strategyStore.everyWeek') }}(W)
            </a-select-option>
            <a-select-option value="monthly">
              {{ $t('message.strategyStore.perMonth') }}(M)
            </a-select-option>
          </a-select>
        </a-form-model-item>
        <a-form-model-item v-if="strategyMain.strategy_type === 1" :label="$t('message.strategyStore.validityPeriod')"
                           prop="expiry_date" :label-col="{ span: 4 }" :wrapper-col="{ span: 20 }">
          <a-date-picker :size="$globalSize" v-model="strategyMain.expiry_date" @change="expiryDatarChange" format="YYYY-MM-DD"/>
        </a-form-model-item>
        <a-form-model-item v-else :label="$t('message.strategyStore.validityPeriod')" prop="expiry_date"
                           :label-col="{ span: 4 }" :wrapper-col="{ span: 20 }">
          <a-range-picker  :size="$globalSize" :disabled-date="disabledDate" format="YYYY-MM-DD" @change="expiryDataPickerChange"
                          v-model="strategyMain.expiry_date" style="width:260px;"/>
        </a-form-model-item>
        <a-form v-if="strategyMain.strategy_type == 2" :label-col="{ span: 5 }" :wrapper-col="{ span: 15 }">
          <a-form-item :label="$t('message.strategyStore.frequency')">
            <a-radio-group :size="$globalSize" v-model="strategyMain.job_rate_type" @change="changeRateType">
              <a-radio value="daily">
                {{ $t('message.strategyStore.perDay') }}(D)
              </a-radio>
              <a-radio value="weekly">{{ $t('message.strategyStore.everyWeek') }}(W)</a-radio>
              <a-radio value="monthly">{{ $t('message.strategyStore.perMonth') }}(M)</a-radio>
            </a-radio-group>
          </a-form-item>
          <a-form-item v-if="strategyMain.job_rate_type === 'daily'" style="margin-right: 50px">
            <a-radio-group :size="$globalSize" style="padding-left:25%;" v-model="strategyMain.job_rate_info.interval_type"
                           @change="dailyRadioChange">
              <a-radio value="daily"> {{ $t('message.strategyStore.every') }}(V)
                <a-input-number :size="$globalSize" style="width: 30%" v-model="strategyMain.job_rate_info.interval_value" :min="1"
                                :max="10"
                                @change="onChange1"/>
                {{ $t('message.strategyStore.days') }}
              </a-radio>
              <br/><br/>
              <a-radio value="workday">{{ $t('message.strategyManagement.Everyworkday') }}(K)</a-radio>
              <br/><br/>
              <a-radio value="weekend">{{ $t('message.strategyStore.everyWeekend') }}(W)</a-radio>
            </a-radio-group>
          </a-form-item>
          <a-form-item v-if="strategyMain.job_rate_type === 'weekly'"
                       :label="$t('message.strategyStore.repeatInterval') + '(C)'">
            <a-input-number :size="$globalSize" style="width: 30%" v-model="dateTypeWeek1" :min="1" :max="7" @change="onChangeWeekRadio"/>
            {{ $t('message.strategyStore.weeksLater') }}
            <a-radio-group :size="$globalSize" v-model="dateTypeWeek22" @change="dateTypeWeekChange2">
              <a-radio v-for="(item, index) in Weekdays" :key="index" :value="index + 1">
                {{ item.day }}
              </a-radio>
            </a-radio-group>
          </a-form-item>
          <a-form-item v-if="strategyMain.job_rate_type === 'monthly'">
            <div style="margin-left:22%">
              {{ $t('message.strategyStore.every') }}(A)
              <a-input-number :size="$globalSize" style="width:25%" v-model="dateTypeMonth11" :min="1" :max="12"
                              @change="dateTypeMonthChange1"/>
              {{ $t('message.strategyStore.monthOnThe') }}
              <a-input-number :size="$globalSize" style="width:25%" v-model="dateTypeMonth22" :min="1" :max="28"
                              @change="dateTypeMonthChange22"/>
              {{ $t('message.strategyStore.thDay') }}
            </div>
          </a-form-item>
        </a-form>
        <a-form-model-item :label="$t('message.strategyManagement.StrategyClassification')" prop="strategyTypeArray"
                           :label-col="{ span: 3 }" :wrapper-col="{ span: 13 }">
          <!-- 策略分类值未定义-->
          <a-cascader :size="$globalSize" :options="strategyTypeList" :fieldNames="fieldNames"
                      :placeholder="$t('message.strategyManagement.BWMAddRules3')" @change="strategyTypeChange"
                      v-model="strategyMain.strategyTypeArray"/>
        </a-form-model-item>
        <a-form-model-item :label="$t('message.strategyManagement.Enterornotruleengine')" prop="rule_engine"
                           :label-col="{ span: 6 }" :wrapper-col="{ span: 11 }">
          <a-radio-group :size="$globalSize" style="width: 120%;" v-model="strategyMain.rule_engine">
            <a-radio :value="1"> {{ $t('message.commonUsage.yes') }}</a-radio>
            <a-radio :value="0" disabled> {{ $t('message.commonUsage.no') }}</a-radio>
          </a-radio-group>
        </a-form-model-item>
        <a-form-model-item class="filter-rule" prop="filter_rule_type"
                           :label="$t('message.strategyStore.filteringRuleSelect')" :label-col="{ span: 4 }"
                           :wrapper-col="{ span: 8 }">
          <a-radio-group :size="$globalSize" style="width: 120%;" v-model="strategyMain.filter_rule_type" @change="filterRuleChange">
            <a-radio :value="1"> {{ $t('message.strategyStore.defaultFilterRule') }}<span class="rule-text">（{{
                $t('message.strategyStore.viewChangeFilters')
              }}）</span></a-radio>
            <a-radio :value="2">
              {{ $t('message.strategyStore.customizedFilters') }}
              <span class="rule-text">（{{ $t('message.strategyStore.controlCreateRule') }}）</span>
            </a-radio>
          </a-radio-group>
        </a-form-model-item>
        <a-form-model-item v-if="strategyMain.filter_rule_type === 2"
                           :label="$t('message.strategyStore.selectCustomizedFilteringRules')" labelAlign="right"
                           prop="filter_rules_json"
                           :label-col="{ span: 7 }" :wrapper-col="{ span: 10 }">
          <a-select :size="$globalSize" mode="multiple" v-model="strategyMain.filter_rules_json"
                    :placeholder="$t('message.strategyStore.selectChoose')">
            <a-select-option v-for="item in filterRules" :key="item.id" :value="item.id">
              {{ item.filter_rule_name_cn }}
            </a-select-option>
          </a-select>
        </a-form-model-item>
      </a-form-model>
    </a-modal>
    <!-- 投放人群-->
    <a-modal v-model="visible2" on-ok="handleOk2" :maskClosable="false" width="600px">
      <template slot="title">
        <div style="text-align: center">{{ $t('message.strategyStore.deliveryAud') + '2' }}</div>
      </template>
      <template slot="footer">
        <a-button  :size="$globalSize"  key="submit" type="primary" :loading="loading_step2" @click="handleOk2">
          {{ $t('message.strategyStore.saveEvents') }}
        </a-button>
        <a-button  :size="$globalSize"  type="primary" @click="back7">
          {{ $t('message.commonUsage.previous') }}
        </a-button>
      </template>

      <a-form :label-col="labelCol" :wrapper-col="wrapperCol">
        <a-form-item :label="$t('message.strategyStore.targetAud')">
          <a-select :size="$globalSize" v-model="people" show-search placeholder="Select a person" option-filter-prop="children"
                    :filter-option="filterOption">
            <a-select-option v-for="(item, index) in peoples" :key="index" :value="item.group_id"
                             :title="item.group_id">
              {{ item.group_name }} ({{ item.group_id }})
            </a-select-option>
          </a-select>
        </a-form-item>
        <a-form-item :label="$t('message.strategyStore.SelectCrowdStatus')">
          <a-radio-group :size="$globalSize" disabled v-model="group_status">
            <a-radio value="静态"> {{ $t('message.strategyStore.StaticAudience') }}</a-radio>
            <a-radio value="动态"> {{ $t('message.strategyStore.DynamicCustGroup') }}</a-radio>
          </a-radio-group>
        </a-form-item>
        <a-form-item :label="$t('message.customGroup.title3')">
          <a-input :size="$globalSize" disabled v-model="people_number" :reverse="true" style="width:160px;"/>
        </a-form-item>
        <a-form-item :label="$t('message.strategyStore.priorityLevelTargetAud')">
          <a-input-number :size="$globalSize" v-model="strategyMain.priority_rank" :min="1"/>
          <a-row style="color:red">
            <a-col :span="24">
              {{ $t('message.strategyStore.remarkTopPriority') }}
            </a-col>
          </a-row>
        </a-form-item>
        <a-form-item :label="$t('message.strategyStore.reserveCtrlGroup')">
          <a-radio-group :size="$globalSize" v-model="strategyMain.if_control" @change="onIfControlChange">
            <a-radio :value="1"> {{ $t('message.commonUsage.yes') }}</a-radio>
            <a-radio :value="2"> {{ $t('message.commonUsage.no') }}</a-radio>
          </a-radio-group>
        </a-form-item>
        <a-form-item :label="$t('message.strategyStore.numberProportion')" v-if="strategyMain.if_control === 1">
          <a-input-number :size="$globalSize" v-model="strategyMain.control_rate" style="width: 66px" :precision="2" :step="0.01" :max="1"
                          :min="0.00" :parser="value => new Number((value).replace('%', '')) / 100"
                          :formatter="value => Math.floor(value * 100) + '%'"/>
        </a-form-item>
        <a-form-item :label="$t('message.strategyStore.numberControl')">
          <a-input-group compact>
            <a-select :size="$globalSize" style="width: 70%" default-value="去重后固定数量" v-model="strategyMain.segment_filter">
              <a-select-option value="去重后固定数量">{{
                  $t('message.strategyStore.fixedQuantityAfterDedup')
                }}
              </a-select-option>
              <a-select-option value="基于实际圈选结果">{{
                  $t('message.strategyStore.selectionResultsBased')
                }}
              </a-select-option>
              <a-select-option value="去重后最少数量">{{
                  $t('message.strategyStore.minNumberAfterDeduplication')
                }}
              </a-select-option>
              <a-select-option value="去重后最大数量">{{
                  $t('message.strategyStore.maxQtyAfterDedup')
                }}
              </a-select-option>
              <a-select-option value="特殊情况">{{ $t('message.strategyStore.specialOccasion') }}</a-select-option>
            </a-select>
            <a-input :size="$globalSize" style="width: 30%" default-value=""/>
          </a-input-group>
        </a-form-item>
      </a-form>
    </a-modal>
    <a-modal v-model="nextStept" width="600px" :maskClosable="false">
      <template slot="title">
        <div style="text-align: center">{{
            $t('message.strategyStore.strategyImplement')
          }}
        </div>
      </template>
      <template slot="footer">
        <a-button  :size="$globalSize"  key="submit" type="primary" @click="nextStept = false">
          {{
            $t('message.commonUsage.save')
          }}
        </a-button>
      </template>
      <a-form :label-col="labelCol" :wrapper-col="wrapperCol">
        <a-form-item :label="$t('message.strategyStore.stratExecName')">
          <a-input :size="$globalSize" :placeholder="$t('message.strategyStore.enterExecName')" type="text" style="width:280px;"/>
        </a-form-item>
        <a-form-item :label="$t('message.strategyStore.strategyImplementID')">
          <a-input :size="$globalSize" :placeholder="$t('message.strategyStore.enterStrategyImplementID')" type="text"
                   style="width:280px;"/>
        </a-form-item>
      </a-form>
    </a-modal>
  </div>
</template>
<script>
import utils from "@/utils";

export default {
  name: "PushStrategy",
  mounted() {
    utils.languageChange(this, {labelCol: 8, wrapperCol: 16}, {labelCol: 6, wrapperCol: 16})
  },
  data() {
    return {
      strategyClassList: [
        {
          icon: require('@/assets/wasr-industry-icon.png'),
          id: '1',
          name: 'WQSR',
          children: [
            {
              id: '11',
              name: '常规策略',
              children: [
                {
                  id: '111',
                  name: '基于生命周期的策略',
                  children: [
                    {
                      id: '1111',
                      // 策略名
                      name: '首单激活',
                      // 业务目的
                      objective: '结合用户的生命周期，对其进行下一单提醒，提升消费频率',
                      // 人群定义
                      crowd: [
                        {
                          desc: "【近90天订单次】 = 1",
                          type: 'AND'
                        },
                        {
                          desc: "【近180天订单次数】 = 1",
                          type: 'AND'
                        },
                        {desc: "【近14天订单次数】 = 0", type: 'AND'},
                        {desc: "【近28天订单次数】 = 1", type: 'AND'},
                        {desc: "【首单复购概率】 > =0.5 & 0.8", type: 'AND'},
                        {desc: "【首单是否公域】 = 1", type: 'AND'},
                        {desc: "【最偏好的周内购买时段】 = 'weekday'", type: 'AND'},
                      ],
                      // 优先级
                      priority: 1,
                      // 沟通日期
                      communicationDay: '工作日',
                      // 控制组比例
                      proportion: 5,
                      // 锁定期
                      lockPeriod: 14
                    },
                    {
                      id: '1112',
                      name: '下一单刺激',
                      objective: '根据用户近期下单次数，刺激下单，增加下单次数',
                      crowd: [
                        {desc: "【近90天订单次数_堂食】 = 2", type: 'AND'},
                        {desc: "【最近一次交易时间距今天数_堂食】 ∈ (30,56]", type: 'AND'},
                        {desc: "【最偏好的周内购买时段_ 堂食】 = 'weekday'", type: 'AND'},
                      ],
                      priority: 1,
                      communicationDay: '工作日',
                      proportion: 5,
                      lockPeriod: 14
                    },
                    {
                      id: '1113',
                      name: '频次下降用户提频',
                      objective: '对于消费频次下降的用户，进行沟通，提升下单频次',
                      crowd: [
                        {desc: "【外卖渠道偏好】 = 自有渠道", type: 'AND'},
                        {desc: "【渠道90-180会员属性】 = 'heavy'", type: 'AND'},
                        {desc: "【渠道0_90会员属性】 in ('medium','light')", type: 'AND'},
                        {desc: "【外卖最近一单距今天数】 > 30", type: 'AND'},
                        {desc: "(【外卖最近一单距今天数】 <= 90", type: 'AND'},
                        {desc: "【外卖渠道偏好】 = 自有渠道)", type: 'OR'},
                        {desc: "【会员属性_before_90_180】 = 'medium'", type: 'AND'},
                        {desc: "【会员属性_after_90】 = 'light'", type: 'AND'},
                        {desc: "【外卖最近一单距今天数】 > 30", type: 'AND'},
                        {desc: "【外卖最近一单距今天数】 <= 90", type: 'AND'},
                      ],
                      priority: 2,
                      communicationDay: '每天',
                      proportion: 5,
                      lockPeriod: 14
                    },
                    {
                      id: '1114',
                      name: '流失召回',
                      objective: '对于流失的用户，根据产品偏好，进行精准沟通',
                      crowd: [
                        {desc: "【全渠道最后一单时间距今天数】 between 91 and 180", type: 'AND'},
                        {desc: "【最常消费的市场_全渠道】_近365天 in ('shanghai')", type: 'AND'},
                        {desc: "【最近一次购买的城市_ 堂食】 in ('上海市')", type: 'AND'},
                        {desc: "【protein_prefer】 = 'chicken'", type: 'AND'},
                      ],
                      priority: 3,
                      communicationDay: '每天',
                      proportion: 5,
                      lockPeriod: 14
                    },
                  ]
                },
                {
                  id: '112',
                  name: '基于场景时间的策略',
                  children: [
                    {
                      id: '1121',
                      name: '早餐场景',
                      objective: '对于早餐场景消费的流失用户，进行召回提频',
                      crowd: [
                        {desc: "【近120天早餐订单次数_ 堂食】 > 0", type: 'AND'},
                        {desc: "【近30天早餐订单次数_ 堂食】 = 0", type: 'AND'},
                      ],
                      priority: 4,
                      communicationDay: '每天',
                      proportion: 5,
                      lockPeriod: 14
                    },
                    {
                      id: '1122',
                      name: '夜宵场景',
                      objective: '对夜宵消费场景偏好的人群沟通，达到提频和召回的效果',
                      crowd: [
                        {desc: "【最近一次交易时间距今天数_ 堂食】 ∈ (49,77]", type: 'AND'},
                        {desc: "【最偏好的周内购买时段_ 堂食】 = 'weekday'", type: 'AND'},
                        {desc: "【下单时段偏好】 in ('Dinner','Night Snack','After Midnight')", type: 'AND'},
                      ],
                      priority: 5,
                      communicationDay: '工作日',
                      proportion: 5,
                      lockPeriod: 14
                    },
                    {
                      id: '1123',
                      name: '单人场景刺激',
                      objective: '对单人消费场景偏好的人群进行提醒，达到提频和召回的效果',
                      crowd: [
                        {desc: "【近365天内最常下单daypart_全渠道】 in ('Lunch','Dinner')", type: 'AND'},
                        {desc: "【最偏好的周内购买时段_ 堂食_全量】 = 'weekday'", type: 'AND'},
                        {desc: "【近365天工作日最常购买的订单size】 in ('1','2')", type: 'AND'},
                        {desc: "【最近一次交易时间距今天数_ 堂食】 between 30 and 60", type: 'AND'},
                      ],
                      priority: 1,
                      communicationDay: '工作日',
                      proportion: 5,
                      lockPeriod: 1
                    },
                    {
                      id: '1124',
                      name: '多人场景刺激',
                      objective: '对多人消费场景偏好的人群进行提醒，达到提频和召回的效果',
                      crowd: [
                        {desc: "【最近一次交易时间距今天数_ 堂食】>= 31", type: 'AND'},
                        {desc: "【最偏好的周内购买时段_ 堂食_全量】 = 'weekend'", type: 'AND'},
                        {desc: "(【口味偏好】 = 'sweet'", type: 'AND'},
                        {desc: "【种类偏好】 = 'snack'", type: 'OR'},
                        {desc: "【成分偏好】 ='chicken'", type: 'OR'},
                        {desc: "【近365天内周末最常购买的订单size】 in ('2','3to4','5more'))", type: 'OR'},
                      ],
                      priority: 6,
                      communicationDay: '周末',
                      proportion: 5,
                      lockPeriod: 14
                    },
                    {
                      id: '1125',
                      name: '家庭场景',
                      objective: '通过对有家庭绑定的用户进行精准沟通，提升家庭场景亲子下单频次',
                      crowd: [
                        {desc: "【是否家庭绑定用户】 = 1", type: 'AND'},
                        {desc: "【365天订单数_ 堂食】 <= 10", type: 'AND'},
                        {desc: "((【近180天订单次数_ 堂食】 > 【近90天订单次数_ 堂食】", type: 'AND'},
                        {desc: "【近90天订单次数_ 堂食】 =0 )", type: 'AND'},
                        {desc: "(【近90天订单次数_ 堂食】 > 【近30天订单次数_ 堂食】))", type: 'OR'},
                        {desc: "【近30天订单次数_ 堂食】= 0", type: 'AND'},
                      ],
                      priority: 7,
                      communicationDay: '周末',
                      proportion: 5,
                      lockPeriod: 14
                    },
                  ]
                },
                {
                  id: '113',
                  name: '基于地区的策略',
                  children: [
                    {
                      id: '1131',
                      name: '低线城市',
                      objective: '根据低线城市用户价格敏感程度，对其进行提醒，提升消费频次',
                      crowd: [
                        {desc: "【价格敏感程度】 = high or mid", type: 'AND'},
                        {desc: "【近90天订单次数_堂食】 < 6", type: 'AND'},
                        {desc: "【商圈偏好】 不等于 'Specialty'", type: 'AND'},
                        {desc: "【店铺类型偏好】 不等于 'Special'", type: 'AND'},
                        {desc: "【0-7天下单概率】 >= 0.4 <= 0.5", type: 'AND'},
                        {desc: "【近21天订单次数_堂食】 > 0", type: 'AND'},
                        {desc: "【近14天订单次数_堂食】= 0", type: 'AND'},
                        {desc: "【最偏好的周内购买时段_堂食】 = weekday", type: 'AND'},
                      ],
                      priority: 8,
                      communicationDay: '每个工作日',
                      proportion: 5,
                      lockPeriod: 14
                    },
                    {
                      id: '1132',
                      name: '新店铺扶持',
                      objective: '结合新店铺经营情况，对店铺进行工作日引流，增加店铺营业额',
                      crowd: [
                        {desc: "【最常消费的市场】 = '成都'", type: "AND"},
                        {desc: "【近30天内下单次数】 >= 3", type: "AND"},
                        {desc: "【近30天内下单金额】 > 20", type: "AND"},
                        {desc: "【最偏好的周内购买时段_堂食】 = weekday", type: "AND"},
                        {desc: "【下单daypart偏好】 = lunch", type: "AND"},
                      ],
                      priority: 9,
                      communicationDay: '每个工作日',
                      proportion: 5,
                      lockPeriod: 14
                    },
                    {
                      id: '1133',
                      name: '高竞争店铺扶持',
                      objective: '根据用户经常下单店铺的周边竞品数量，结合用户活跃度进行提醒，提高营业额',
                      crowd: [
                        {desc: "【最常下单门店周边竞品门店数量】 >= 2", type: "AND"},
                        {desc: "【最常消费的市场】 = '佛山'", type: "AND"},
                        {desc: "【近60天订单次数】 >= 2", type: "AND"},
                        {desc: "【近60天下单总金额】 >= 40", type: "AND"},
                        {desc: "【近30天用户状态】 = '活跃'", type: "AND"},
                      ],
                      priority: 10,
                      communicationDay: '每一天',
                      proportion: 5,
                      lockPeriod: 14
                    },
                  ]
                },
                {
                  id: '114',
                  name: '基于行为的策略',
                  children: [
                    {
                      id: '1141',
                      name: '会员活动浏览后提醒',
                      objective: '根据用户历史点击参与活动次数及活动期间下单金额，进行活动提醒，提升活动参与度',
                      crowd: [
                        {desc: "【近180天是否参与过会员活动】 = 1", type: "AND"},
                        {desc: "【最近一次参与会员活动距今天数】 <= 21", type: "AND"},
                        {desc: "【近30天点击会员活动次数】 >= 2", type: "AND"},
                        {desc: "【页面浏览时长/分钟】 >= 3", type: "AND"},
                        {desc: "【活动期间下单金额】 >=20", type: "AND"},
                        {desc: "【0-7天下单概率】 >= 0.3", type: "AND"},
                      ],
                      priority: 1,
                      communicationDay: '会员活动期间',
                      proportion: 5,
                      lockPeriod: 1
                    },
                    {
                      id: '1142',
                      name: '流失预防加购',
                      objective: '针对已经加购但仍长时间未下单的用户，进行沟通提醒，刺激下单',
                      crowd: [
                        {desc: "【近90天订单次数_堂食】 > 【近60天订单次数_堂食】", type: "AND"},
                        {desc: "【近60天订单次数_堂食】 = 0", type: "AND"},
                        {desc: "【近120天最近一次加购时间】 在区间 [-69，-13]", type: "AND"},
                        {desc: "【最近一次加购行为发生在最近一次下单行为之后】 = 1", type: "AND"},
                        {desc: "【近90天订单次数_堂食】 < 6", type: "AND"},
                        {desc: "【近60天外卖订单次数】 = 0", type: "AND"},
                        {desc: "【最偏好的周内购买时段_堂食】 = weekday", type: "AND"},
                      ],
                      priority: 12,
                      communicationDay: '每天',
                      proportion: 5,
                      lockPeriod: 14
                    },
                    {
                      id: '1143',
                      name: '流失预防浏览',
                      objective: '对于浏览但仍未下单的用户，进行沟通提醒，刺激下单',
                      crowd: [
                        {desc: "【近90天订单次数_堂食】 > 【近60天订单次数_堂食】", type: "AND"},
                        {desc: "【近60天订单次数_堂食】 = 0", type: "AND"},
                        {desc: "【近120天最近一次浏览时间 在区间 [-29，-6]", type: "AND"},
                        {desc: "【最近一次浏览行为发生在最近一次下单行为之后】 = 1", type: "AND"},
                        {desc: "【最近一次下单后无加购行为】 = 1", type: "AND"},
                        {desc: "【近90天订单次数_堂食】 < 6", type: "AND"},
                        {desc: "【近60天外卖订单次数】 = 0", type: "AND"},
                      ],
                      priority: 13,
                      communicationDay: '每天',
                      proportion: 5,
                      lockPeriod: 14
                    },
                    {
                      id: '1144',
                      name: '加购未下单提醒',
                      objective: '结合用户流失周期，对其加购且未下单行为进行提醒，促进其下单意愿',
                      crowd: [
                        {desc: "【近180天订单次数_堂食】 > 0", type: "AND"},
                        {desc: "【近90天订单次数_堂食】 = 0", type: "AND"},
                        {desc: "【近180天最近一次加购时间】 在区间 [69，13]", type: "AND"},
                        {desc: "【最近一次加购行为发生在最近一次下单行为之后】 = 1", type: "AND"},
                        {desc: "【近120天有加购】 = 1", type: "AND"},
                        {desc: "【近90天订单次数_堂食】 < 6", type: "AND"},
                        {desc: "【最偏好的周内购买时段_堂食】 = weekday", type: "AND"},
                      ],
                      priority: 14,
                      communicationDay: '每个工作日',
                      proportion: 5,
                      lockPeriod: 14
                    },
                  ]
                },
                {
                  id: '115',
                  name: '基于渠道的策略',
                  children: [
                    {
                      id: '1151',
                      name: '公域转化自有平台',
                      objective: '结合公域用户活跃周期，对其进行复购概率预测，提升用户转化为自有平台',
                      crowd: [
                        {desc: "【近90天订单次数_堂食】 = 1", type: "AND"},
                        {desc: "【近180天订单次数_堂食】 = 1", type: "AND"},
                        {desc: "【近28天订单次数_堂食】 = 1", type: "AND"},
                        {desc: "【近14天订单次数_堂食】 = 0", type: "AND"},
                        {desc: "【首单复购概率_堂食】 >= 0.5 < 0.8", type: "AND"},
                        {desc: "【首单是否公域_堂食】 = 1", type: "AND"},
                        {desc: "【最偏好的周内购买时段_堂食】 = 'weekday'", type: "AND"},
                      ],
                      priority: 15,
                      communicationDay: '每个工作日',
                      proportion: 5,
                      lockPeriod: 14
                    },
                    {
                      id: '1152',
                      name: '外卖转自有平台',
                      objective: '结合用户外卖渠道活跃程度，对用户进行平台转化提醒，增加转化',
                      crowd: [
                        {desc: "【外卖渠道近90d用户属性】 = '活跃'", type: "AND"},
                        {desc: "【近180天内外卖订单次数】 >= 5", type: "AND"},
                        {desc: "【近90天内外卖总消费金额】 >= 30", type: "AND"},
                        {desc: "【近180天内堂食下单次数】 >= 2", type: "AND"},
                        {desc: "【近90天内堂食总消费金额】 >= 20", type: "AND"},
                        {desc: "【最偏好的周内购买时段_堂食】 = 'weekend'", type: "AND"},
                      ],
                      priority: 16,
                      communicationDay: '每个周末',
                      proportion: 5,
                      lockPeriod: 14
                    },
                    {
                      id: '1153',
                      name: '外卖转堂食',
                      objective: '结合用户外卖渠道活跃程度，对用户进行堂食转化提醒，提升渠道间的用户转化',
                      crowd: [
                        {desc: "【订单次数_堂食】 = 0", type: "AND"},
                        {desc: "【近90天订单次数_外卖】 >= 2", type: "AND"},
                        {desc: "【近90天内外卖总消费金额】 >= 40", type: "AND"},
                        {desc: "【最偏好的周内购买时段_外卖】 = 'weekend'", type: "AND"},
                      ],
                      priority: 17,
                      communicationDay: '每个工作日',
                      proportion: 5,
                      lockPeriod: 14
                    },
                    {
                      id: '1154',
                      name: '堂食转外卖',
                      objective: '结合用户堂食渠道活跃程度，对用户进行外卖转化提醒，增加转化',
                      crowd: [
                        {desc: "【订单次数_外卖】 = 0", type: "AND"},
                        {desc: "【近90天订单次数_堂食】 >= 2", type: "AND"},
                        {desc: "【近90天内外卖总消费金额】 >= 30", type: "AND"},
                        {desc: "【最偏好的周内购买时段_堂食】 = 'weekday'", type: "AND"},
                      ],
                      priority: 18,
                      communicationDay: '每个工作日',
                      proportion: 5,
                      lockPeriod: 14
                    },
                  ]
                },
                {
                  id: '116',
                  name: '基于营销的策略',
                  children: [
                    {
                      id: '1161',
                      name: '配合会员活动',
                      objective: '在用户有在线互动行为后，进行二次沟通，提升转化率',
                      crowd: [
                        {desc: "【注册会员以来是否领取过会员日券】 = 1", type: "AND"},
                        {desc: "【核销会员日券次数】 = 0", type: "AND"},
                        {desc: "【近90天内订单次数_全渠道】 = 0", type: "AND"},
                        {desc: "【近180天内订单次数_全渠道】 = 1", type: "AND"},
                      ],
                      priority: 1,
                      communicationDay: '会员活动日',
                      proportion: 5,
                      lockPeriod: 1
                    },
                    {
                      id: '1162',
                      name: '新品用户提醒',
                      objective: '结合用户新品参与程度，进行新品上线提醒，实现新品增收目标',
                      crowd: [
                        {desc: "【近30天订单订单次数】 >= 3", type: "AND"},
                        {desc: "【最近一次交易时间距今天数_堂食】 <= 6", type: "AND"},
                        {desc: "【近180天购买新品次数】 >= 3", type: "AND"},
                        {desc: "【近5天新品页面点击浏览次数】 > 1", type: "AND"},
                        {desc: "【近365天新品订单购买总金额】 > 20", type: "AND"},
                      ],
                      priority: 1,
                      communicationDay: '新品上线期间',
                      proportion: 5,
                      lockPeriod: 1
                    },
                  ]
                },
                {
                  id: '117',
                  name: '基于事件的策略',
                  children: [
                    {
                      id: '1171',
                      name: '雨天刺激',
                      objective: '在雨天天气时，针对外卖渠道流失用户进行沟通召回',
                      crowd: [
                        {desc: "【外卖渠道偏好】 = 1", type: "AND"},
                        {desc: "【外卖渠道近90d会员属性】 = 'lapsed'", type: "AND"},
                        {desc: "(【外卖渠道90-180会员属性】 in ('heavy','medium')", type: "AND"},
                        {desc: "渠道转移原因 = 'still active but delivery lapsed')", type: "OR"},
                        {
                          desc: "【365天最常购买的门店天气_堂食】 in ('中雨', '中雪', '冻雨', '大暴雨', '大雨',  '特大暴雨', '阵雨',  '雨夹雪', '雷阵雨', '雷阵雨伴有冰雹')",
                          type: "AND"
                        },
                      ],
                      priority: 1,
                      communicationDay: '根据天气沟通',
                      proportion: 5,
                      lockPeriod: 14
                    },
                    {
                      id: '1172',
                      name: '高温刺激',
                      objective: '在高温天气时，针对外卖渠道流失用户进行沟通召回',
                      crowd: [
                        {desc: "【外卖渠道偏好】 = 1", type: "AND"},
                        {desc: "【外卖渠道近90d会员属性】 = 'lapsed'", type: "AND"},
                        {desc: "【365天最常购买的门店天气最高气温_全渠道】 >= 35", type: "AND"},
                        {desc: "(【外卖渠道90-180会员属性】 IN ('heavy', 'medium')", type: "AND"},
                        {desc: "【渠道转移原因】 = 'still active but delivery lapsed')", type: "OR"},
                      ],
                      priority: 2,
                      communicationDay: '根据天气沟通',
                      proportion: 5,
                      lockPeriod: 14
                    },
                    {
                      id: '1173',
                      name: '节假日',
                      objective: '利用节假日活动节点，针对长流失用户进行沟通召回，提升用户唤醒率',
                      crowd: [
                        {desc: "【全渠道近720天下单城市数量】 >= 3", type: "AND"},
                        {desc: "【全渠道】 recency 365/720", type: "AND"},
                      ],
                      priority: 1,
                      communicationDay: '法定节假日',
                      proportion: 5,
                      lockPeriod: 1
                    },
                  ]
                },
              ]
            }, {
              id: '12',
              name: 'ADHOC策略',
              children: [
                {
                  id: '121',
                  name: '北京会员流失召回',
                  // 业务目的
                  objective: '根据用户口味偏好及近期购买频次对会员进行偏好召回，召回流失用户下单',
                  // 人群定义
                  crowd: [
                    {
                      desc: "最近一次交易时间距今天数_FC>=31",
                      type: 'AND'
                    },
                    {
                      desc: "最偏好的周内购买时段_FC_全量 = 'weekend'",
                      type: 'AND'
                    },
                    {desc: "是否黑名单 = 0", type: 'AND'},
                    {desc: "口味偏好 = 'sweet'", type: 'AND'},
                    {desc: "近90天内线上总消费金额>=30", type: 'AND'},
                    {desc: "最近一次购买的城市_ 堂食 in ('北京市')", type: 'AND'},
                  ],
                  // 优先级
                  priority: 1,
                  // 沟通日期
                  communicationDay: '单次',
                  // 控制组比例
                  proportion: 5,
                  // 锁定期
                  lockPeriod: 1
                },
                {
                  id: '122',
                  name: '湖南区域会员提频',
                  // 业务目的
                  objective: '根据用户最常消费市场及偏好时段进行沟通，对指定市场消费的会员进行消费次数提升',
                  // 人群定义
                  crowd: [
                    {
                      desc: "全渠道最后一单时间距今天数 between 31 and 60",
                      type: 'AND'
                    },
                    {
                      desc: "最常消费的市场_全渠道_近365天 in ('Hunan')",
                      type: 'AND'
                    },
                    {desc: "最近一次购买的城市_FC in ('郴州市','株洲市','湘潭市','衡阳市')", type: 'AND'},
                    {desc: "最偏好的周内购买时段_FC_全量 = 'weekend'", type: 'AND'},
                  ],
                  // 优先级
                  priority: 1,
                  // 沟通日期
                  communicationDay: '单次',
                  // 控制组比例
                  proportion: 5,
                  // 锁定期
                  lockPeriod: 1
                },
                {
                  id: '123',
                  name: '上海多渠道提频',
                  // 业务目的
                  objective: '根据用户活跃度，对全方位渠道用户进行活动沟通，通过多渠道沟通吸引用户下单',
                  // 人群定义
                  crowd: [
                    {
                      desc: "最近一次交易时间距今天数_FC>150",
                      type: 'AND'
                    },
                    {
                      desc: "是否为公众号粉丝 = 1",
                      type: 'AND'
                    },
                    {desc: "(流失回购线上概率_FC >= 0.2", type: 'AND'},
                    {desc: "是否绑定淘宝会员 = 1", type: 'OR'},
                    {desc: "是否绑定抖音会员 = 1", type: 'OR'},
                    {desc: "是否社群用户 = 1", type: 'OR'},
                    {desc: "最近一次购买的城市 in ('上海市')", type: 'AND'},
                  ],
                  // 优先级
                  priority: 1,
                  // 沟通日期
                  communicationDay: '单次',
                  // 控制组比例
                  proportion: 5,
                  // 锁定期
                  lockPeriod: 1
                },
              ]
            }
          ]
        },
      ],
      strategyLevel2List: [],
      strategyLevel3List: [],
      strategyLevel4List: [],
      activeStrategy: null,
      strategySelectList: [],
      isExpand: true,
      labelCol: {
        span: localStorage.getItem('i18n').startsWith('zh') ? 6 : 8
      },
      wrapperCol: {
        span: localStorage.getItem('i18n').startsWith('zh') ? 16 : 16
      },
      nextStept: false,
      priority: '',
      editStrategyShow: false,
      editStrategyForm: {},
      readonly: false,
      peoples: [
        {group_name: '流失召回国庆多城市下单-16scfbEVM', group_id: 1},
        {group_name: '流失召回国庆多城市下单-16pgcsEVM', group_id: 2},
        {group_name: '低线城市提频-工作日-2元中薯（满10元可用）2-0726', group_id: 3}
      ],
      Weekdays: [
        {day: ()=>this.$t('message.strategyStore.monday')},
        {day: ()=>this.$t('message.strategyStore.tuesday')},
        {day: ()=>this.$t('message.strategyStore.wednesday')},
        {day: ()=>this.$t('message.strategyStore.thursday')},
        {day: ()=>this.$t('message.strategyStore.friday')},
        {day: ()=>this.$t('message.strategyStore.saturday')},
        {day: ()=>this.$t('message.strategyStore.sunday')},
      ],
      fieldNames: {
        label: 'title', value: 'id', children: 'children'
      },
      filterRules: [
        {
          "id": 1,
          "filter_rule_name_cn": "去重过滤",
          "filter_rule_name_en": "dup_filter",
          "global_config_enable": 1,
          "create_user_id": 21529,
          "create_user": "evelyn.tang",
          "create_time": "2022-04-19T07:56:34.000+0000"
        },
        {
          "id": 2,
          "filter_rule_name_cn": "历史控制组过滤",
          "filter_rule_name_en": "contrl_filter",
          "global_config_enable": 1,
          "create_user_id": 21529,
          "create_user": "evelyn.tang",
          "create_time": "2022-04-19T07:56:34.000+0000"
        },
        {
          "id": 3,
          "filter_rule_name_cn": "疫情人数过滤",
          "filter_rule_name_en": "epidemic_filter",
          "global_config_enable": 1,
          "create_user_id": 21529,
          "create_user": "evelyn.tang",
          "create_time": "2022-04-19T07:56:34.000+0000"
        },
        {
          "id": 4,
          "filter_rule_name_cn": "全局间隔天数过滤",
          "filter_rule_name_en": "global_rn_filter",
          "global_config_enable": 1,
          "create_user_id": 21529,
          "create_user": "evelyn.tang",
          "create_time": "2022-04-19T07:56:34.000+0000"
        },
        {
          "id": 5,
          "filter_rule_name_cn": "单策略间隔天数过滤_30天",
          "filter_rule_name_en": "single_r30_filter",
          "global_config_enable": 1,
          "create_user_id": 21529,
          "create_user": "evelyn.tang",
          "create_time": "2022-04-19T07:56:34.000+0000"
        },
        {
          "id": 6,
          "filter_rule_name_cn": "全局控制组过滤",
          "filter_rule_name_en": "single_contrl_filter",
          "global_config_enable": 1,
          "create_user_id": 21529,
          "create_user": "evelyn.tang",
          "create_time": "2022-04-19T07:56:34.000+0000"
        }
      ],
      level2Select: '',
      name: '',
      // Ad-hoc策略
      level2Select2: '',
      // 按周
      dateTypeWeek: null,
      dateTypeWeek2: null,
      // 按月
      dateTypeMonth: null,
      dateTypeMonth2: null,
      deliveryRules: {
        filter_rule_type: [{
          required: true,
          message: this.$t('message.strategyStore.selectFilterRule'),
          trigger: 'change'
        }],
        filter_rules_json: [{
          required: true,
          message: this.$t('message.strategyStore.pleaseSelectCustomizedFilteringRules'),
          trigger: 'change'
        }],
        strategy_name: [{
          required: true,
          message: this.$t('message.strategyStore.enterStrategyName'),
          trigger: 'change'
        }],
        expiry_date: [{
          required: true,
          message: this.$t('message.strategyStore.validityPeriodOfDelivery'),
          trigger: 'change'
        }],
        strategy_type_array: [{
          required: true,
          message: this.$t('message.strategyStore.selectStratCategory'),
          trigger: 'change'
        }],
        rule_engine: [{
          required: true,
          message: this.$t('message.strategyStore.pleaseSelectRuleEngine'),
          trigger: 'change'
        }],
        strategy_type: [{
          required: true,
          message: this.$t('message.strategyStore.periodicDeliverySelect'),
          trigger: 'change'
        }],
      },
      strategyTypeList: [
        {
          "children": [
            {
              "level": 2,
              "children": [
                {
                  "level": 3,
                  "children": [
                    {
                      "level": 4,
                      "children": [],
                      "id": 169,
                      "title": "提频xx活动"
                    }
                  ],
                  "id": 104,
                  "title": "提频"
                },
                {
                  "level": 3,
                  "children": [
                    {
                      "level": 4,
                      "children": [],
                      "id": 170,
                      "title": "流失召回xx活动"
                    },
                    {
                      "level": 4,
                      "children": [],
                      "id": 182,
                      "title": "流失召回BBQBIC"
                    },
                    {
                      "level": 4,
                      "children": [],
                      "id": 201,
                      "title": "流失召回中秋最常下单城市"
                    },
                    {
                      "level": 4,
                      "children": [],
                      "id": 202,
                      "title": "流失召回中秋多城市下单"
                    },
                    {
                      "level": 4,
                      "children": [],
                      "id": 203,
                      "title": "流失召回BA"
                    },
                    {
                      "level": 4,
                      "children": [],
                      "id": 212,
                      "title": "流失召回好笋上头堡"
                    }
                  ],
                  "id": 146,
                  "title": "流失召回"
                },
                {
                  "level": 3,
                  "children": [
                    {
                      "level": 4,
                      "children": [],
                      "id": 171,
                      "title": "长流失召回xx活动"
                    }
                  ],
                  "id": 156,
                  "title": "长流失召回"
                }
              ],
              "id": 103,
              "title": "Pilot"
            },
            {
              "level": 2,
              "children": [
                {
                  "level": 3,
                  "id": 107,
                  "title": "提频"
                },
                {
                  "level": 3,
                  "children": [
                    {
                      "level": 4,
                      "children": [],
                      "id": 128,
                      "title": "五单六单流失"
                    },
                    {
                      "level": 4,
                      "children": [],
                      "id": 129,
                      "title": "四单五单流失"
                    },
                    {
                      "level": 4,
                      "children": [],
                      "id": 130,
                      "title": "三单四单流失"
                    },
                    {
                      "level": 4,
                      "children": [],
                      "id": 131,
                      "title": "二单三单流失"
                    },
                    {
                      "level": 4,
                      "children": [],
                      "id": 132,
                      "title": "首单二单流失"
                    },
                    {
                      "level": 4,
                      "children": [],
                      "id": 133,
                      "title": "流失预防浏览"
                    },
                    {
                      "level": 4,
                      "children": [],
                      "id": 168,
                      "title": "流失预防加购"
                    }
                  ],
                  "id": 127,
                  "title": "流失预防"
                },
                {
                  "level": 3,
                  "children": [
                    {
                      "level": 4,
                      "children": [],
                      "id": 167,
                      "title": "长流失召回支付行为"
                    }
                  ],
                  "id": 144,
                  "title": "长流失召回"
                },
                {
                  "level": 3,
                  "children": [
                    {
                      "level": 4,
                      "children": [],
                      "id": 166,
                      "title": "流失召回浏览&加购"
                    }
                  ],
                  "id": 155,
                  "title": "流失召回"
                }
              ],
              "id": 106,
              "title": "Automation"
            },
            {
              "level": 2,
              "children": [
                {
                  "level": 3,
                  "children": [
                    {
                      "level": 4,
                      "children": [],
                      "id": 172,
                      "title": "疫情关店xx城市…"
                    }
                  ],
                  "id": 157,
                  "title": "疫情关店"
                },
                {
                  "level": 3,
                  "children": [
                    {
                      "level": 4,
                      "children": [],
                      "id": 173,
                      "title": "流失召回xx城市…"
                    }
                  ],
                  "id": 158,
                  "title": "流失召回"
                }
              ],
              "id": 154,
              "title": "Regional rebounce"
            }
          ],
          "level": 1,
          "id": 152,
          "title": "personalized promo"
        },
        {
          "children": [
            {
              "level": 2,
              "children": [
                {
                  "level": 3,
                  "children": [
                    {
                      "level": 4,
                      "children": [],
                      "id": 176,
                      "title": "会员日happymeal"
                    },
                    {
                      "level": 4,
                      "children": [],
                      "id": 200,
                      "title": "会员日流失召回"
                    }
                  ],
                  "id": 175,
                  "title": "会员日"
                },
                {
                  "level": 3,
                  "children": [
                    {
                      "level": 4,
                      "children": [],
                      "id": 178,
                      "title": "流失召回甜品"
                    },
                    {
                      "level": 4,
                      "children": [],
                      "id": 207,
                      "title": "流失召回RGM"
                    },
                    {
                      "level": 4,
                      "children": [],
                      "id": 208,
                      "title": "流失召回SMS"
                    },
                    {
                      "level": 4,
                      "children": [],
                      "id": 213,
                      "title": "流失召回国庆多城市下单"
                    }
                  ],
                  "id": 177,
                  "title": "流失召回"
                },
                {
                  "level": 3,
                  "children": [
                    {
                      "level": 4,
                      "children": [],
                      "id": 181,
                      "title": "早餐卡"
                    }
                  ],
                  "id": 179,
                  "title": "早餐提醒"
                },
                {
                  "level": 3,
                  "children": [
                    {
                      "level": 4,
                      "children": [],
                      "id": 206,
                      "title": "新会员激活"
                    }
                  ],
                  "id": 205,
                  "title": "激活"
                }
              ],
              "id": 174,
              "title": "other promo"
            }
          ],
          "level": 1,
          "id": 153,
          "title": "非personalized promo"
        },
        {
          "children": [
            {
              "level": 2,
              "children": [
                {
                  "level": 3,
                  "children": [
                    {
                      "level": 4,
                      "children": [],
                      "id": 186,
                      "title": "小程序"
                    }
                  ],
                  "id": 185,
                  "title": "仅处理"
                }
              ],
              "id": 184,
              "title": "pre-churn测试"
            },
            {
              "level": 2,
              "children": [
                {
                  "level": 3,
                  "children": [
                    {
                      "level": 4,
                      "children": [],
                      "id": 190,
                      "title": "新用户提频1单"
                    },
                    {
                      "level": 4,
                      "children": [],
                      "id": 191,
                      "title": "新用户提频2单"
                    },
                    {
                      "level": 4,
                      "children": [],
                      "id": 192,
                      "title": "新用户提频3单"
                    },
                    {
                      "level": 4,
                      "children": [],
                      "id": 193,
                      "title": "新用户提频4单"
                    },
                    {
                      "level": 4,
                      "children": [],
                      "id": 194,
                      "title": "新用户提频5单"
                    }
                  ],
                  "id": 188,
                  "title": "新用户提频"
                },
                {
                  "level": 3,
                  "children": [
                    {
                      "level": 4,
                      "children": [],
                      "id": 195,
                      "title": "激活用户提频1单"
                    },
                    {
                      "level": 4,
                      "children": [],
                      "id": 196,
                      "title": "激活用户提频2单"
                    },
                    {
                      "level": 4,
                      "children": [],
                      "id": 197,
                      "title": "激活用户提频3单"
                    },
                    {
                      "level": 4,
                      "children": [],
                      "id": 198,
                      "title": "激活用户提频4单"
                    },
                    {
                      "level": 4,
                      "children": [],
                      "id": 199,
                      "title": "激活用户提频5单"
                    }
                  ],
                  "id": 189,
                  "title": "激活用户提频"
                }
              ],
              "id": 187,
              "title": "pre-churn"
            }
          ],
          "level": 1,
          "id": 183,
          "title": "pre-churn"
        },
        {
          "children": [
            {
              "level": 2,
              "children": [
                {
                  "level": 3,
                  "children": [
                    {
                      "level": 4,
                      "children": [],
                      "id": 211,
                      "title": "测试"
                    }
                  ],
                  "id": 210,
                  "title": "测试"
                }
              ],
              "id": 209,
              "title": "测试"
            }
          ],
          "level": 1,
          "id": 204,
          "title": "测试"
        }
      ],
      visible2: false,
      visible7: false,
      loading_step7: false,
      strategyMain: {
        // 频率
        job_rate_type: "default",
        //策略分类v-model
        strategyTypeArray: [],
        job_rate_info: {
          interval_type: "",
          interval_value: ""
        },
        // 周期 单次
        strategy_type: 1,
        // 策略投放信息
        strategy_name: "",
        expiry_start_date: "",
        expiry_end_date: "",
        expiry_date: [],
        strategy_level_one_id: 1,
        strategy_level_two_id: 1,
        strategy_level_three_id: 1,
        rule_engine: 1,

        // 投放人群
        segment_id: null,
        user_total_count: 0,
        priority_rank: 1,
        if_control: 1,
        control_rate: 0,
        control_time: "",
        segment_filter: "",
        // 全局设置
        config_id: 1,
        // 2022-01-13 batch_id
        batch_id: ''
      },
      deliveryInformationRules: {
        strategy_id: [{required: true, message: '请输入策略ID', trigger: 'change'}],
        strategy_name: [{required: true, message: '请输入策略名称', trigger: 'change'}],
        expiry_date: [{required: true, message: '请选择投放有效期', trigger: 'change'}],
        strategyTypeArray: [{required: true, message: '请选择策略分类', trigger: 'change'}],
        rule_engine: [{required: true, message: '请选择rule engine', trigger: 'change'}],
        strategy_type: [{required: true, message: '请选择周期性投放', trigger: 'change'}],
      },
      autoid: 1,
      loading_step2: false,
      people: '',
      group_status: '静态',
      people_number: 200,
    }
  },
  methods: {
    onClickExpand() {
      this.isExpand = !this.isExpand;
    },
    onClickStrategy(strategy, level) {
      switch (level) {
        case 1: {
          if (this.strategySelectList[0] && this.strategySelectList[0].id != strategy.id) {
            this.strategySelectList.splice(1)
            this.activeStrategy = null
            this.strategyLevel2List = []
            this.strategyLevel3List = []
            this.strategyLevel4List = []
          }
          this.strategySelectList[0] = strategy
          this.strategyLevel2List = strategy.children
          break
        }
        case 2: {
          if (this.strategySelectList[1] && this.strategySelectList[1].id != strategy.id) {
            this.strategySelectList.splice(2)
            this.activeStrategy = null
            this.strategyLevel3List = []
            this.strategyLevel4List = []
          }
          this.strategySelectList[1] = strategy
          this.strategyLevel3List = strategy.children
          break
        }
        case 3: {
          if (this.strategySelectList[2] && this.strategySelectList[2].id != strategy.id) {
            this.strategySelectList.splice(3)
            this.activeStrategy = null
            this.strategyLevel4List = []
          }
          this.strategySelectList[2] = strategy
          if (strategy.children) {
            this.strategyLevel4List = strategy.children
          } else {
            this.onClickStrategy(strategy, 4)
          }
          break
        }
        case 4: {
          this.strategySelectList[3] = strategy
          this.activeStrategy = strategy
          this.$forceUpdate()
          break
        }
        default: {
        }
      }
    },
    nextSteptHandle() {
      this.nextStept = true
    },
    handleOk2(e) {
      this.visible2 = false
    },
    strategyTypeChange(value) {
      this.strategyMain.strategy_level_parent_id = value[0];
      this.strategyMain.strategy_level_one_id = value[1];
      this.strategyMain.strategy_level_two_id = value[2];
      this.strategyMain.strategy_level_three_id = value[3];
    },
    filterRuleChange(val) {
      this.$forceUpdate()
    },
    handleOk7(e) {
      this.loading_step7 = true;
      this.$refs.deliveryInformationRuleForm.validate(valid => {
        if (valid) {
          if (this.strategyMain.strategy_type == 2 && (!this.strategyMain.job_rate_type || this.strategyMain.job_rate_type == 'default')) {
            return this.$message.warning("请选择周期性投放的 '频率' ！");
          } else {
            // 频率判断
            if (this.strategyMain.strategy_type == 2 & this.strategyMain.job_rate_type === 'daily') { // (按天)
              if (!this.strategyMain.job_rate_info.interval_type) {
                return this.$message.warning("请选择按天投放的类型 ！");
              } else if (this.strategyMain.job_rate_info.interval_type === 'daily' && !this.strategyMain.job_rate_info.interval_value) {
                return this.$message.warning("请选择按天投放的天数 ！");
              }
            } else if (this.strategyMain.strategy_type == 2 & this.strategyMain.job_rate_type === 'weekly') { // (按周)
              if (!this.dateTypeWeek1 || !this.dateTypeWeek22) {
                return this.$message.warning("请选择按周投放的间隔日期 ！");
              }
            } else if (this.strategyMain.strategy_type == 2 & this.strategyMain.job_rate_type === 'monthly') { // (按月)
              if (!this.dateTypeMonth11 || !this.dateTypeMonth22) {
                return this.$message.warning("请选择按月投放的月份和天数 ！");
              }
            }
          }
          setTimeout(() => {
            this.visible7 = false;
            this.loading_step7 = false;
            this.visible2 = true;
          }, 500);
        } else {
          return false;
        }
      });
    },
    onChangeStrategyTypeRadio(value) {
      let type = value.target.value
      if (type === 1 || type === 3 || type === 4) {
        if (this.strategyMain.interval_type) {
          delete this.strategyMain.interval_type
        }
        if (this.strategyMain.interval_value) {
          delete this.strategyMain.interval_value
        }
      } else if (type === 2) {
        this.strategyMain.job_rate_type = undefined,
            this.strategyMain.interval_type = null,
            this.strategyMain.interval_value = 1
      }
      this.strategyMain.expiry_start_date = ''
      this.strategyMain.expiry_end_date = ''
      if (type === 1) {
        this.strategyMain.expiry_date = null

      } else {
        this.strategyMain.expiry_date = []
      }
    },

    dateTypeMonthChange(e) {
    },
    dateTypeMonthChange2(e) {
    },
    editStrategy() {
      this.editStrategyForm = {
        "id": 769,
        "strategy_id": '10100200' + this.priority,
        "strategy_name": this.activeStrategy.name,
        "strategy_level_parent_id": 152,
        "strategy_level_one_id": 106,
        "strategy_level_two_id": 107,
        "strategy_level_three_id": 110,
        "expiry_start_date": "2022-06-08T16:00:00.000+0000",
        "expiry_end_date": "2022-12-30T16:00:00.000+0000",
        "strategy_type": 3,
        "segment_id": 3,
        "batch_id": "2030",
        "rule_engine": 1,
        "job_rate_type": "default",
        "job_rate_info": {
          "interval_type": "",
          "interval_value": ""
        },
        "user_total_count": 59855,
        "user_complete_count": "",
        "priority_rank": this.priority,
        "if_control": 1,
        "control_rate": 0.05,
        "control_create_status": "",
        "segment_filter": "基于实际圈选结果",
        "if_valid": 1,
        "r30": 14,
        "filter_rules_json": [1, 2, 3],
        "filter_rule_type": 2,
        "create_user_id": 21529,
        "create_user": "evelyn.tang",
        "create_time": "2022-07-26T04:46:35.000+0000",
        "strategyMainActionList": "",
        "config_id": 1,
        "dist_group_id": "",
        "strategy_status": "",
        "strategy_type_array": [152, 106, 107, 110],
        "expiry_date": [
          "2022-06-08T16:00:00.000+0000",
          "2022-12-30T16:00:00.000+0000"
        ]
      }
      this.editStrategyShow = true
    },
    disabledDate(current) {
      return current && current < this.endDay
    },
    editStrategyExpiryDataPickerChange(datas, dataStrings) {
      this.$forceUpdate()
      this.editStrategyForm.expiry_start_date = dataStrings[0];
      this.editStrategyForm.expiry_end_date = dataStrings[1];
    },
    expiryDatarChange(datas, dataStrings) {
      this.$forceUpdate()
      this.editStrategyForm.expiry_start_date = dataStrings;
      this.editStrategyForm.expiry_end_date = dataStrings;
    },
    onChangeStrategyType(value) {
      this.$forceUpdate()
      let type = value.target.value
      if (type === 1) {
        this.editStrategyForm.expiry_date = null
        this.editStrategyForm.expiry_start_date = ''
        this.editStrategyForm.expiry_end_date = ''
      } else {
        this.editStrategyForm.expiry_date = []
        this.editStrategyForm.expiry_start_date = ''
        this.editStrategyForm.expiry_end_date = ''
      }
    },
    filterOption(input, option) {
      return (
          option.componentOptions.children[0].text.toLowerCase().indexOf(input.toLowerCase()) >= 0
      );
    },
    editStrategyTypeChange(value) {
      this.editStrategyForm.strategy_level_parent_id = value[0];
      this.editStrategyForm.strategy_level_one_id = value[1];
      this.editStrategyForm.strategy_level_two_id = value[2];
      this.editStrategyForm.strategy_level_three_id = value[3];
      this.$forceUpdate()
    },
    back7() {
      this.visible7 = true;
      this.visible2 = false;
    },
    onIfControlChange(e) {
      if (e.target.value == 2) {
        this.strategyMain.control_rate = 0
      }
    },
  }
}
</script>
<style lang="less" scoped>
.level1Tab ::v-deep .ant-tabs-nav .ant-tabs-tab {
  color: #000000;
  background: #D9D9D9;
  font-weight: bold;
}

.level1Tab ::v-deep .ant-tabs-nav .ant-tabs-tab-active {
  color: var(--font-color);
  background: var(--main-color);
  font-weight: bold;
}

.level1Tab ::v-deep .ant-tabs-ink-bar {
  background: transparent;
}

.level3Tab ::v-deep .ant-radio-button-wrapper,
.level2Tab ::v-deep .ant-radio-button-wrapper {
  height: 72px;
  // display: inline-flex;
  width: 140px;
  padding-top: 18px;
  line-height: 20px;
  text-align: center;
  margin-right: 6px;
  background: #F0F0F0;
  border: none;
  font-weight: bolder;
}

.level3Tab ::v-deep .ant-radio-group {
  display: flex;
}

.level3Tab ::v-deep .ant-radio-group label span,
.level2Tab ::v-deep .ant-radio-group label span {
  display: flex;
  align-items: center;
  justify-content: center;
}

.level3Tab ::v-deep .ant-radio-button-wrapper.ant-radio-button-wrapper-checked,
.level2Tab ::v-deep .ant-radio-button-wrapper.ant-radio-button-wrapper-checked {
  color: var(--font-color);
  background-color: var(--main-color);
  border: none;
}

.level3Tab ::v-deep .ant-radio-button-wrapper:not(:first-child)::before,
.level2Tab ::v-deep .ant-radio-button-wrapper:not(:first-child)::before {
  background-color: transparent
}

.level3-container {
  padding: 0 15px !important;
  display: flex;
  align-items: center;
  justify-content: center;
}

.my-triangle {
  margin-top: 6px;
  margin-left: 80px;
  width: 0px;
  height: 0px;
  border: 14px solid transparent;
  border-top-color: var(--main-color);
  /* border-left-color:lightseagreen; */
  /* border-right-color:lightseagreen; */
  /*  border-bottom-color:lightseagreen; */
}

.detail-container {
  .row {
    display: flex;
    padding: 10px 30px 30px 0;

    .detail-title {
      width: 90px;
      font-weight: bold;
      font-size: 15px;
    }

    .detail-name {
      flex: 1
    }
  }
}

.title {
  color: gray;
}

.main-title {
  font-size: 18px;
  font-weight: bold;
  color: #000000;
  border-bottom: 2px solid var(--main-color);
}

.strategy-detail {
  font-size: 16px;
}

.align-center {
  text-align: center;
}

.align-right {
  text-align: right;
}

.no-gap {
  grid-gap: 0 !important;
}

.strategy-group {
  display: flex;
  grid-gap: 16px;

  .strategy-item-box {
    display: flex;
    align-items: center;

    .arrow-icon {
      width: 12px;
      height: 12px;
      margin: 0 8px;
    }
  }

  .strategy-item {
    width: 256px;
    height: 56px;
    background-color: #ffffff;
    border-radius: 8px;
    display: flex;
    align-items: center;
    justify-content: center;
    grid-gap: 16px;
    color: rgba(0, 0, 0, .6);
    font-size: 18px;
    font-weight: 500;
    box-shadow: 0px 5px 4px rgba(0, 0, 0, .04);

    .strategy-icon {
      width: 20px;
      height: 20px;
    }
  }

  .strategy-item-active {
    color: var(--main-color);
    border: 1px solid var(--main-color);
  }


}

.step-bar-box {
  width: 16px;
  margin-right: 4px;

  .step-bar-strip {
    width: 1px;
    background-color: #E7E7E7;
    height: 20px;
    margin: 0 auto;
  }

  .step-bar-round {
    width: 16px;
    height: 16px;
    border: 1px solid #E7E7E7;
    border-radius: 50%;
  }

  .step-bar-strip-active {
    background-color: var(--main-color);
  }

  .step-bar-round-active {
    border: 1px solid var(--main-color);
  }

}

.divider-box {
  width: 100%;
  display: flex;
  grid-gap: 16px;

  .step-bar-height {
    height: 34px;
    flex: 0 0 auto;
    background-color: var(--main-color);
  }

  .divider {
    height: 1px;
    flex: 1;
    display: inline-block;
    background-color: #E7E7E7;
    margin: 16px 0;
  }
}

.strategy-detail {
  margin-top: 24px;
  box-shadow: 0px 2px 4px rgba(0, 0, 0, .06);
  border-radius: 8px;
  background-color: #ffffff;

  .detail-header {
    margin-top: 23px;
    margin-left: 24px;
    font-size: 16px;
    color: rgba(0, 0, 0, .6);
  }

  .detail-content {
    display: flex;
    padding-bottom: 24px;
    position: relative;

    .content-header {
      font-size: 14px;
      color: rgba(0, 0, 0, .9);
    }

    .content-objective {
      padding: 16px 15px 0 24px;

      .objective-content {
        font-size: 14px;
        color: rgba(0, 0, 0, .9);
        border-radius: 8px;
        width: 256px;
        padding: 16px 24px;
        background-color: rgba(239, 140, 58, .05);
      }

      .objective-content-box {
        margin-top: 16px;
        width: 272px;
        height: calc(100% - 30px);
        border-right: 1px solid var(--main-color);
      }
    }

    .content-crowd {
      margin-left: 17px;
      padding: 16px 15px 0 0;

      .crowd-content-box {
        margin-top: 16px;
        width: 736px;
        border-right: 1px solid var(--main-color);
        display: flex;
        flex-wrap: wrap;
        grid-gap: 16px;

        .crowd-content-item {
          width: 352px;
          padding: 16px 24px;
          background-color: rgba(239, 140, 58, .05);
          font-size: 14px;
          color: rgba(0, 0, 0, .9);
          line-height: 14px;
          display: flex;

          .role-type {
            width: 40px;
          }

          .role-desc {
            margin-left: 4px;
            width: 230px;
            text-align: center;
          }
        }
      }
    }

    .content-setting {
      margin-left: 17px;
      padding-top: 16px;

      .setting-content-box {
        .setting-item-box {
          width: 256px;
          height: 56px;
          font-size: 14px;
          color: rgba(0, 0, 0, .9);
          line-height: 56px;
          background-color: rgba(239, 140, 58, .05);
          display: flex;
          justify-content: space-between;
          margin-bottom: 8px;
          padding: 0 24px;
        }
      }
    }

    .detail-operate {
      position: absolute;
      right: 24px;
      bottom: 32px;
      margin-left: 128px;
      width: 192px;

      .operate-button {
        margin-top: 16px;
        color: #ffffff;
        width: 192px;
        height: 40px;
        border-radius: 8px;
        font-size: 16px;
        font-weight: 600;
        background: linear-gradient(to right, var(--linear-gradient-start), var(--linear-gradient-end));
      }
    }
  }
}

.expand-box {
  font-size: 14px;
  color: rgba(0, 0, 0, .26);
  font-weight: 400;
  margin-left: 16px;
  display: inline-flex;
  align-items: center;

  .expand-icon {
    width: 12px;
    height: 12px;
    margin-left: 2px;
  }
}

.ant-breadcrumb {
  display: inline-block;
}
</style>

