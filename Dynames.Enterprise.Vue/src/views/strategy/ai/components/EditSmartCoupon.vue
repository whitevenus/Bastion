<!-- 智能优惠券编辑、详情弹窗 -->
<template>
    <div>
        <!--智能优惠券-->
        <a-modal class="modal-container" width="1100px" v-model="autoCouponShow" :title="$t('message.strategyPushMgt.SmartCoupons')" :maskClosable="false" @cancel="handleCancel">
           <template slot="footer">
               <a-button  :size="$globalSize"  type="primary" @click="backToStrategy"> {{ $t('message.commonUsage.previous') }} </a-button>
               <a-button  :size="$globalSize"  type="primary" @click="couponNext2"> {{ $t('message.commonUsage.next') }} </a-button>
           </template>
           <a-card>
                <a-row :gutter="[16, 16]">
                   <a-col :span="3"><span class="title-name"><span class="coupon-required-text"></span>{{ $t('message.strategyManagement.filterRuleCol2') }}
                        <a-tooltip placement="topLeft" arrow-point-at-center>
                            <template slot="title">
                                {{ $t('message.strategyPushMgt.productQuantity3510') }}
                            </template>
                            <a-icon type="question-circle" />
                        </a-tooltip>
                   ：</span></a-col>
                   <a-col :span="7"><span class="title-name">{{ $t('message.strategyPushMgt.product') }}</span></a-col>
                   <a-col :span="7"><span class="title-name ml40">{{ $t('message.strategyPushMgt.Importance') }}</span></a-col>
                   <a-col :span="7"><span class="title-name">{{ $t('message.strategyPushMgt.CoveredCategories') }}</span> </a-col>
                </a-row>
                
                <a-row :gutter="[16, 16]" >
                    <a-col :span="3"></a-col>
                    <a-col :span="7">
                        <a-checkbox-group v-model="autoProductTargetObj.productType" @change="productTypeChange" :disabled="couponType==='detail'">
                            <a-checkbox v-for="item in productsTypeList" :key="item.id" :style="productRadioStyle"
                               :value="item.key"> {{ item.value }} </a-checkbox>
                        </a-checkbox-group>
                    </a-col>
                    <a-col :span="7" class="mid">
                        <a-radio-group :size="$globalSize" :disabled="disableContent1" v-model="autoProductTargetObj.important1" button-style="solid" @change="forceUpdate()">
                           <a-radio-button v-for="item in importantOptions" :key="item.id" :value="item.key">{{item.value}}</a-radio-button>
                        </a-radio-group>

                        <a-radio-group :size="$globalSize" :disabled="disableContent2" v-model="autoProductTargetObj.important2" button-style="solid" @change="forceUpdate()">
                           <a-radio-button v-for="item in importantOptions" :key="item.id" :value="item.key">{{item.value}}</a-radio-button>
                        </a-radio-group>

                        <a-radio-group :size="$globalSize" :disabled="disableContent3" v-model="autoProductTargetObj.important3" button-style="solid" @change="forceUpdate()">
                           <a-radio-button v-for="item in importantOptions" :key="item.id" :value="item.key">{{item.value}}</a-radio-button>
                        </a-radio-group>

                        <a-radio-group :size="$globalSize" :disabled="disableContent4" v-model="autoProductTargetObj.important4" button-style="solid" @change="forceUpdate()">
                           <a-radio-button v-for="item in importantOptions" :key="item.id" :value="item.key">{{item.value}}</a-radio-button>
                        </a-radio-group>
                    </a-col>
                    <a-col :span="7" class="mid">
                        <a-select :size="$globalSize" :disabled="disableContent1" mode="multiple" allowClear :maxTagCount="1" v-model="autoProductTargetObj.categoryCovered1"
                           style="width: 180px" @change="e=>changeCategoryCovered(e,1)">
                            <a-select-option v-for="item in categoryCoveredOptions" :key="item.key">
                               {{ item.value }}
                            </a-select-option>
                        </a-select>
                        <br />
                        <a-select :size="$globalSize" :disabled="disableContent2" mode="multiple" allowClear :maxTagCount="1" v-model="autoProductTargetObj.categoryCovered2"
                           style="width: 180px" @change="e=>changeCategoryCovered(e,2)">
                            <a-select-option v-for="item in categoryCoveredOptions" :key="item.key">
                               {{ item.value }}
                            </a-select-option>
                        </a-select>
                        <br />

                        <a-select :size="$globalSize" :disabled="disableContent3" mode="multiple" allowClear :maxTagCount="1" v-model="autoProductTargetObj.categoryCovered3"
                           style="width: 180px" @change="e=>changeCategoryCovered(e,3)">
                            <a-select-option v-for="item in categoryCoveredOptions" :key="item.key">
                               {{ item.value }}
                            </a-select-option>
                        </a-select>
                        <br />

                        <a-select :size="$globalSize" :disabled="disableContent4" mode="multiple" allowClear :maxTagCount="1" v-model="autoProductTargetObj.categoryCovered4"
                            style="width: 180px" @change="e=>changeCategoryCovered(e,4)">
                            <a-select-option v-for="item in categoryCoveredOptions" :key="item.key">
                               {{ item.value }}
                           </a-select-option>
                       </a-select>
                   </a-col>
                </a-row>
                <a-row :gutter="[16, 16]">
                    <a-col :span="3"><span class="title-name"><span class="coupon-required-text">*</span>{{ $t('message.strategyPushMgt.PrimaryTargets') }}
                        <a-tooltip placement="topLeft" arrow-point-at-center>
                            <template slot="title">
                              {{ $t('message.strategyPushMgt.tips1') }}
                            </template>
                            <a-icon type="question-circle" />
                        </a-tooltip>
                    :</span></a-col>
                    <a-col :span="21">
                        <a-radio-group :size="$globalSize" v-model="autoProductTargetObj.chiefAim" :disabled="couponType==='detail'" @change="forceUpdate()">
                           <a-radio :style="radioStyle" v-for="item in chiefAimOptions" :key="item.value" :value="item.value"> {{ item.name }} </a-radio>
                        </a-radio-group>
                    </a-col>
                </a-row>
                <a-row :gutter="[16, 16]">
                    <a-col :span="3"><div class="title-name mt6"><span class="coupon-required-text"></span>{{ $t('message.strategyPushMgt.OtherTargets') }}
                        <a-tooltip placement="topLeft" arrow-point-at-center>
                            <template slot="title">{{ $t('message.strategyPushMgt.tips2') }}</template>
                            <a-icon type="question-circle" />
                        </a-tooltip>
                    :</div></a-col>
                    <a-col :span="21">
                        <a-checkbox-group v-model="autoProductTargetObj.otherAim" @change="otherAimChange" :disabled="couponType==='detail'">
                           <!--<a-checkbox :style="radioStyle" :value="1">多样性提升</a-checkbox> -->
                           <a-checkbox :style="radioStyle" :value="2">{{ $t('message.strategyPushMgt.AvoidCouponsPushed') }}</a-checkbox>
                        </a-checkbox-group>
                        <a-input-number :size="$globalSize" @change="forceUpdate()" v-model='autoProductTargetObj.otherAimPush' :disabled="couponType==='detail'"/> &nbsp;&nbsp; {{ $t('message.strategyPushMgt.stopSend',{num:autoProductTargetObj.otherAimPush}) }}
                    </a-col>
                </a-row>
            </a-card>
        </a-modal>

        <!-- 产品页 -->
        <a-modal width="1000px" class="modal-product" v-model="autoCouponShow2" :title="$t('message.strategyPushMgt.ProductPage')" :maskClosable="false" @cancel="handleCancel">
            <template slot="footer">
                <a-spin :spinning="spinningProductPage">
                <a-button  :size="$globalSize"  @click="autoCouponShow2 = false; autoCouponShow = true"> {{ $t('message.commonUsage.previous') }} </a-button>
                <a-button  :size="$globalSize"  class="edit-btn" v-if="couponType ==='detail'" type="primary" @click="closeModal">{{ $t('message.commonUsage.close') }}</a-button>
                <a-button  :size="$globalSize"  class="edit-btn" v-else type="primary" @click="savaAutoCouponProductConfig" :loading="loading_coupon"> {{ $t('message.commonUsage.save') }} </a-button>
                </a-spin>
            </template>
            <a-spin :spinning="spinningProductPage">
            <a-row :gutter="[16, 16]">
                <a-col :span="4"><span class="title-name"><span class="coupon-required-text"></span>{{ $t('message.strategyPushMgt.ProductAdjustment') }}
                    <a-tooltip placement="topLeft" arrow-point-at-center>
                        <template slot="title">
                            {{$t('message.strategyPushMgt.OptionalMsg3')}}
                        </template>
                        <a-icon type="question-circle" />
                    </a-tooltip>
                :</span></a-col>
                <a-col :span="20">
                    <div class="inline-block">
                        <span class="title-name pr20">{{ $t('message.strategyPushMgt.ProductSelection') }} &nbsp;&nbsp;</span>
                        <a-button  :size="$globalSize"  type="primary"  @click="productControl" v-if="couponType!=='detail'"> {{ $t('message.commonUsage.edit') }} </a-button>
                    </div>
                    <a-table class="product-table" :pagination="productPage" row-key="id" :columns="resultcolumnsProduct" :data-source="productResultData" />
                </a-col>
            </a-row>
            <a-row :gutter="[16, 16]">
                <a-col :span="4"><span class="title-name"><span class="coupon-required-text"></span>{{ $t('message.strategyPushMgt.CouponQuantityControl') }}
                    <a-tooltip placement="topLeft" arrow-point-at-center>
                        <template slot="title">
                            {{$t('message.strategyPushMgt.OptionalMsg1')}}
                        </template>
                        <a-icon type="question-circle" />
                    </a-tooltip>
                :</span></a-col>
                <a-col :span="20">
                    <div class="inline-block">
                        <span class="title-name pr20">{{ $t('message.strategyPushMgt.CouponSelection') }} </span>
                        <a-button  :size="$globalSize"  class="edit-btn mr10" type="primary"  @click="productNumControl" v-if="couponType!=='detail'"> {{ $t('message.commonUsage.edit') }} </a-button>
                      <div v-if="couponType!=='detail'">
                        <a-button  :size="$globalSize"  class="edit-btn mr10" type="primary" icon="download"  @click="downloadTemplate"> {{ $t('message.strategyPushMgt.DownloadTemplate') }} </a-button>
                        <a-upload
                            accept=".xlsx, .xls"
                            name="file"
                            :multiple="false"
                            :fileList="[]"
                            action="#"
                            :customRequest="customRequest"
                        >
                            <a-button  :size="$globalSize"  class="edit-btn" type="primary" icon="upload" > {{ $t('message.strategyPushMgt.BatchImport') }} </a-button>
                        </a-upload>
                      </div>
                    </div>
                    <a-table class="product-table" :pagination="productPage" row-key="coupon_id" :columns="resultcolumnsCoupon" :data-source="couponNumResultData">
                        <template slot="number" slot-scope="text,record">
                            {{text}} 张/{{record.data_type}}
                        </template>
                    </a-table>
                </a-col>
            </a-row>
            <a-row :gutter="[16, 16]">
                <a-col :span="4"><span class="title-name"><span class="coupon-required-text"></span>{{ $t('message.strategyPushMgt.MinimumDiscountCoupon') }}
                    <a-tooltip placement="topLeft" arrow-point-at-center>
                        <template slot="title">
                            {{$t('message.strategyPushMgt.OptionalMsg2')}}
                        </template>
                        <a-icon type="question-circle" />
                    </a-tooltip>
                :</span></a-col>
                <a-col :span="20">
                    <div class="inline-block">
                        <span class="title-name pr20">{{ $t('message.strategyPushMgt.CouponSelection') }}</span>
                        <a-button  :size="$globalSize"  class="edit-btn" type="primary"  @click="couponBaseEdit" v-if="couponType!=='detail'">
                          {{ $t('message.commonUsage.edit') }} </a-button>
                    </div>
                    <a-table class="product-table" row-key="coupon_id" :pagination="productPage" :columns="couponResultColumns" :data-source="couponBaseResultData"></a-table>
                </a-col>
            </a-row> 
            </a-spin>
        </a-modal>


        <!-- 产品调整 -->
        <a-modal width="800px" v-model="productShow" :title="$t('message.strategyPushMgt.ProductAdjustment')" :maskClosable="false" @ok="productAdjustOk">
            <a-row :gutter="[16, 16]">
                <a-col :span="4"><span class="title-name"><span class="coupon-required-text">*</span>{{ $t('message.strategyPushMgt.ProductSelection') }}:</span></a-col>
                <a-col :span="20">
                    <a-input-search class="search_input_style" :placeholder="$t('message.strategyPushMgt.searchNameOrID')" v-model="search_product_input" />
                    <a-table row-key="level_3_code" :columns="productColumns" :data-source="productTableData" :pagination="numPagination"
                        :row-selection="{ selectedRowKeys: productrowSelection, onChange: onSelectChangeProduct }"
                        bordered />
                </a-col>
            </a-row>
            <a-row :gutter="[16, 16]">
                <a-col :span="4"><span class="title-name"><span class="coupon-required-text">*</span>{{ $t('message.strategyPushMgt.EditContent') }}:</span></a-col>
                <a-col :span="4">
                    <a-radio-group :size="$globalSize" v-model="productAdjustObj.modifyRadio">
                        <a-radio :style="radioStyle" v-for="item in modifyOptions" :key="item.value" :value="item.value">{{item.name}}</a-radio>
                    </a-radio-group>
                </a-col>
                <a-col :span="4">
                    <div :style="radioStyle">
                        <a-select :size="$globalSize" allowClear  default-value="" style="width: 120px" v-model="productAdjustObj.fixedPosition">
                            <a-select-option v-for="item in fixedPositionOptions" :key="item.value" :value="item.value">
                                {{ item.name }}
                            </a-select-option>
                        </a-select>
                    </div>
                    <div :style="radioStyle">
                        <a-select :size="$globalSize" allowClear  default-value="" style="width: 120px" v-model="productAdjustObj.promotePosition">
                            <a-select-option v-for="item in promoteOptions" :key="item.value" :value="item.value">
                                {{ item.name }}
                            </a-select-option>
                        </a-select>
                    </div>

                    <div :style="radioStyle">
                        <a-select :size="$globalSize" allowClear  default-value="" style="width: 120px" v-model="productAdjustObj.reducePosition">
                            <a-select-option v-for="item in  reduceOptions" :key="item.value" :value="item.value">
                                {{ item.name }}
                            </a-select-option>
                        </a-select>
                    </div>
                    <!-- <div :style="radioStyle">
                        <a-input-number :size="$globalSize" style="width: 120px"  :min="-5" :max="5" :step="1"
                            :formatter="value => `${value}`" v-model="productAdjustObj.modifyValue" /> 
                    </div> -->
                </a-col>
            </a-row>
            <a-row :gutter="[16, 16]">
                <a-col :span="4"><span class="title-name"><span class="coupon-required-text">*</span>{{ $t('message.strategyPushMgt.UsageRange') }}:</span></a-col>
                <a-col :span="20">
                    <a-select :size="$globalSize" :maxTagCount="2" mode="multiple" style="width: 370px" v-model="productAdjustObj.usedScope">
                        <a-select-option v-for="item in productsTypeList" :key="item.id" :value="item.key">
                            {{ item.value }}
                        </a-select-option>
                    </a-select>
                </a-col>
            </a-row>
        </a-modal>

        <!-- 产品数量控制 -->
        <a-modal width="860px" v-model="couponNumShow" :title="$t('message.strategyPushMgt.CouponQuantityControl')" :maskClosable="false"
            @ok="couponNumOk">
            <a-row>
                <a-col :span="2"></a-col>
                <span class="title-name">{{ $t('message.strategyPushMgt.QueryCoupons') }}: &nbsp;&nbsp;&nbsp;&nbsp;</span>
                <a-input-search class="search_input_style" v-model="search_num_input" :placeholder="$t('message.strategyPushMgt.couponNameOrID')" />
                <a-col :span="2"></a-col>  
            </a-row>
            <a-row>
                <a-table row-key="coupon_id" :columns="couponNumColumns" :data-source="couponNumTableData"
                    :row-selection="{ selectedRowKeys: couponNumRowSelection, onChange: onSelectChangeCouponNum }"
                    bordered :pagination="numPagination">
                    <template slot="operation" slot-scope="text, record">
                        <a-input-number :size="$globalSize" v-model="record.num" @change="val=>changNum(val,record)" :step="100" class="product-num" />
                        <a-select :size="$globalSize" v-model="record.data_type">
                            <a-select-option style="width:80px" v-for="item in unitOptions" :key="item.value" :value="item.value">{{item.name}}</a-select-option>
                        </a-select>
                    </template>
                </a-table>
            </a-row>
        </a-modal>

         <!-- 优惠券选择 -->
         <a-modal width="800px" v-model="couponBaseControl" :title="$t('message.strategyPushMgt.QueryCoupons')" :maskClosable="false"
            @ok="couponBaseControlOk">
            <a-row>
                <a-col :span="2"></a-col>
                <span class="title-name">{{ $t('message.strategyPushMgt.CouponSelection') }}: &nbsp;&nbsp;&nbsp;&nbsp;</span>
                <a-input-search class="search_input_style" v-model="search_coupon_input" :placeholder="$t('message.strategyPushMgt.searchNameOrID')" />
                <a-col :span="2"></a-col>  
            </a-row>
            <a-row>
                <a-table row-key="coupon_id" :pagination="numPagination" :columns="couponResultColumns" :data-source="couponTableData"
                    :row-selection="{ selectedRowKeys: couponBaseRowSelection, onChange: onSelectChangeCoupon }"
                    bordered>
                </a-table>
            </a-row>
        </a-modal>

        <!-- 保底优惠券为空提示 -->
        <a-modal width="600px" centered v-model="couponPromptVisible" :maskClosable="false" @ok="couponPromptOk">
            <template slot="title">
                <a-icon type="exclamation-circle" class="exclamation-circle"/>
              {{ $t('message.strategyManagement.Tips') }}
            </template>
            <div class="prompt-text">不选择保底券，超出数量控制或者没有匹配到券的人员将会被过滤删除!</div>
        </a-modal>
    </div>
</template>
<script>
import utils from "@/utils";
import moment from 'moment';
import AiProduct from "@/interface/pages/AutoProduct/AutoProduct"
import CouponTag from "@/interface/pages/Coupon/Coupon"
import launchStrategyService from "@/interface/pages/Strategy/launchStrategyService";
export default {
    props: {

        detailInfo: {
            type: Object,
            default: {}
        },
        couponType: { // 详情：detail; 编辑：edit
            type: String,
            default: ''
        },
        strategy: { // 策略信息
            type: Object,
            default: {}
        }
    },
    name: 'EditSmartCoupon',
    data() {
        return {
            spinningProductPage: false,
            strategy_id: null,
            autoCouponShow: true, //智能优惠券
            autoCouponShow2: false, // 产品页
            autoCouponShow3: false, // 周期投放页
            productsTypeList: [],
            importantOptions: [],
            categoryCoveredOptions: [],
            autoProductTargetObj: {
                productType: [],
                important1: null,
                important2: null,
                important3: null,
                important4: null,
                categoryCovered1: [],
                categoryCovered2: [],
                categoryCovered3: [],
                categoryCovered4: [],
            },
            disableContent1: true,
            disableContent2: true,
            disableContent3: true,
            disableContent4: true,
            radioStyle: { display: 'block', height: '30px', lineHeight: '30px' },
            productRadioStyle: { display: 'block', height: '36px',lineHeight: '36px' },
            chiefAimOptions: [
                { value: 1, name: '销售额提升' },
                { value: 2, name: '利润提升' },
                { value: 3, name: '客单数提升' },
            ],
            productShow: false,
            couponNumShow: false,
            couponBaseControl: false,
            productPage: { // 产品页的分页
                defaultPageSize: 3, //默认当前页数据量
                showTotal: (total) => `${this.$t('message.commonUsage.total')} ${total} ${this.$t('message.commonUsage.records')}`, //数据总量
                showSizeChanger: true, //显示当前页数据量改变
                pageSizeOptions: ["3","5"], //页容量显示
            },
            resultcolumnsProduct: [
                { dataIndex: 'level_3_code', key: 'level_3_code', title: ()=>this.$t('message.strategyPushMgt.ProductID'),width: 150 },
                { dataIndex: 'level_3_name', key: 'level_3_name', title: ()=>this.$t('message.strategyPushMgt.ProductName'),width: 150 },
                { dataIndex: 'content', key: 'content', title: ()=>this.$t('message.strategyPushMgt.AdjustContent'),width: 150 },
                { dataIndex: 'resource', key: 'resource', title: ()=>this.$t('message.strategyPushMgt.ApplicationScope'), ellipsis: true,width: 150 }
            ],
            resultcolumnsCoupon: [
                { dataIndex: 'coupon_name', key: 'name', title: ()=>this.$t('message.couponManagement.tableTitle3'),width: 150 },
                { dataIndex: 'num', key: 'number', title: ()=>this.$t('message.strategyPushMgt.QuantityControl'), scopedSlots: { customRender: "number" },width: 150 },
            ],
            couponResultColumns: [
                { dataIndex: 'coupon_id', key: 'coupon_id', title: ()=>this.$t('message.couponManagement.tableTitle1'),width: 150 },
                { dataIndex: 'coupon_name', key: 'coupon_name', title: ()=>this.$t('message.couponManagement.tableTitle3'),width: 150 },
            ],
            productResultData: [],
            couponNumResultData: [],
            couponBaseResultData: [],
            open1: false,
            value: 1,
            valueTime: undefined,
            loading_coupon: false,
            modifyOptions: [
                { value: 'move', name: '固定位置' },
                // { value: 'add', name: '提升/降低' },
                { value: 'promote', name: '提升' },
                { value: 'reduce', name: '降低' },
                { value: 'del', name: '排除' },
            ],
            fixedPositionOptions: [
                { value: 1, name: this.$t('message.strategyPushMgt.name1') },
                { value: 2, name: this.$t('message.strategyPushMgt.name2') },
                { value: 3, name: this.$t('message.strategyPushMgt.name3') },
                { value: 4, name: this.$t('message.strategyPushMgt.name4') },
                { value: 5, name: this.$t('message.strategyPushMgt.name5') },
                { value: 6, name: this.$t('message.strategyPushMgt.name6') },
                { value: 7, name: this.$t('message.strategyPushMgt.name7') },
                { value: 8, name: this.$t('message.strategyPushMgt.name8') },
                { value: 9, name: this.$t('message.strategyPushMgt.name9') },
                { value: 10, name:this.$t('message.strategyPushMgt.name10')},
            ],
            promoteOptions: [
                { value: 1, name: this.$t('message.strategyPushMgt.nameNum1') },
                { value: 2, name: this.$t('message.strategyPushMgt.nameNum2') },
                { value: 3, name: this.$t('message.strategyPushMgt.nameNum3') },
                { value: 4, name: this.$t('message.strategyPushMgt.nameNum4') },
                { value: 5, name: this.$t('message.strategyPushMgt.nameNum5') }
            ],
            reduceOptions: [
                { value: -1, name: this.$t('message.strategyPushMgt.nameNum1') },
                { value: -2, name: this.$t('message.strategyPushMgt.nameNum2') },
                { value: -3, name: this.$t('message.strategyPushMgt.nameNum3') },
                { value: -4, name: this.$t('message.strategyPushMgt.nameNum4') },
                { value: -5, name: this.$t('message.strategyPushMgt.nameNum5') }
            ],
            productAdjustObj: {
                search: '',// 搜索文字
                modifyRadio: void 0, // 修改内容
                fixedPosition: void 0, // 修改位置
                promotePosition: void 0, //
                reducePosition: void 0, //
                // modifyValue: null,// 变化值
                usedScope: [],// 使用范围
            },
            search_product_input: '',
            search_num_input: '',
            search_coupon_input: '',
            productColumns: [
                { dataIndex: 'level_3_code', key: 'level_3_code', title: ()=>this.$t('message.strategyPushMgt.ProductID') },
                { dataIndex: 'level_3_name', key: 'level_3_name', title: ()=>this.$t('message.strategyPushMgt.ProductName') }
            ],
            productData: [],
            numPagination: {
                defaultPageSize: 5, //默认当前页数据量
                showTotal: (total) => `${this.$t('message.commonUsage.total')} ${total} ${this.$t('message.commonUsage.records')}`, //数据总量
            },
            productrowSelection: [],
            productSelectedRows: [],
            couponNumData: [],
            couponBaseData: [],
            couponNumColumns: [
                { dataIndex: 'coupon_id', key: 'id', title: ()=>this.$t('message.couponManagement.tableTitle4'),width: 300 },
                { dataIndex: 'coupon_name', key: 'name', title: ()=>this.$t('message.couponManagement.tableTitle3') },
                { dataIndex: 'operation', key: '', width: 210,title: ()=>this.$t('message.strategyPushMgt.QuantityControl'), scopedSlots: { customRender: 'operation' }, }
            ],
            couponBaseRowSelection: [],
            couponBaseSelectionRow: [],
            couponNumRowSelection: [],
            couponNumSelectedRows: [],
            unitOptions: [
                { value: '天', name: '天' },
                { value: '周', name: '周' },
                { value: '月', name: '月' },
            ],
            smallCouponObj: {},//保存的最终数据
            couponPromptVisible: false,
        }
    },
    computed: {
        productTableData() {
            const search = this.search_product_input
            if (search) {
                return this.productData.filter(data => {
                    let key_name = ['level_3_code','level_3_name']
                    return key_name.some(key => {
                        return String(data[key]).toLowerCase().indexOf(search.toLowerCase()) > -1
                    })
                })
            }
            return this.productData 
        },
        couponNumTableData() { // 优惠券数量控制:模糊搜索
            const search = this.search_num_input
            if (search) {
                return this.couponNumData.filter(data => {
                    let key_name = ['coupon_id','coupon_name']
                    return key_name.some(key => {
                        return String(data[key]).toLowerCase().indexOf(search.toLowerCase()) > -1
                    })
                })
            }
            return this.couponNumData
        },
        couponTableData() {
            const search = this.search_coupon_input
            if (search) {
                return this.couponBaseData.filter(data => {
                    let key_name = ['coupon_id','coupon_name']
                    return key_name.some(key => {
                        return String(data[key]).toLowerCase().indexOf(search.toLowerCase()) > -1
                    })
                })
            }
            return this.couponBaseData
        }
    },
    watch: {
        'autoProductTargetObj.productType' (val) {
            if(this.couponType === 'edit') {
                // console.log(val);
                let totalIds = [] // 所有产品的id [ 1,2,3,4 ]
                this.productsTypeList.forEach(item => {
                    const id = item.id
                    totalIds.push(id)
                    this['disableContent'+id] = true // 选项置灰
                    
                    // 没有选项都清空数据
                    if(val.length === 0) {
                        this.autoProductTargetObj['important'+id] = void 0;
                        this.autoProductTargetObj['categoryCovered'+id] = [] 
                    }
                })

                let ids = [] 
                val.forEach(item => {
                    let id = ''
                    for (let index = 0; index < this.productsTypeList.length; index++) {
                        const element = this.productsTypeList[index];
                        // console.log(element);
                        if(item === element.key) {
                            id = element.id
                            ids.push(element.id)
                            // console.log(id);
                            this['disableContent'+id] = false // 选中的置灰取消
                        }
                        
                    }
                })
                totalIds.forEach(tId => {
                    if(!ids.includes(tId)) { // 没有中的清空数据
                        this.autoProductTargetObj['important'+tId] = void 0;
                        this.autoProductTargetObj['categoryCovered'+tId] = []  
                    }   
                })
            }  
        }
    },
    created() {
        console.log(this.detailInfo);
        this.getAutoMeta()
        this.getProductLevel3List()
        this.getCouponNumList()
        this.getCouponBaseList()
        this.strategy_id = this.detailInfo.strategy_id
    },
    methods: {
        closeModal() {
            this.autoCouponShow2 = false;
            this.$emit('destoryEditCouponComponent')
        },
        backToStrategy() {
            this.$emit('backToStrategy')
        },
        couponPromptOk() {
            this.couponPromptVisible = false
            // this.autoCouponShow2 = false
            // this.autoCouponShow3 = true
            this.createStrategy()
        },
        updateControlNum() { // 编辑页面的控制数量和已选的保持一致
            const autoCouponNumObj = this.couponNumSelectedRows
            if(autoCouponNumObj.length>0) {
                for (let index = 0; index < autoCouponNumObj.length; index++) {
                    const element = autoCouponNumObj[index];
                    this.couponNumTableData.forEach(item => {
                        if(item.coupon_id === element.coupon_id) {
                            item.data_type = element.data_type
                            item.num = element.num
                        }
                    }) 
                }
            }
        },
        downloadTemplate() {
            window.open('/api/ai/exportCouponNumExcel','_blank')
        },
        customRequest(val) {
            this.spinningProductPage = true
            const fileFormData = new FormData()
            fileFormData.append('file', val.file)
            // fileFormData.append('strategy_id', this.strategy_id)
            CouponTag.uploadCouponNumExcel(this,{data: fileFormData}).then((response)=>{
                let res=response.data;
                console.log(res);
                if(res.code ==='200') {
                    const result = res.data
                    if(result.length > 0) {
                        this.couponNumResultData = result
                        const selectedKeys = []
                        // 更新 优惠券数量控制弹窗列表和导入一致
                        for (let index = 0; index < result.length; index++) {
                            const element = result[index];
                            selectedKeys.push(element.coupon_id)
                            this.couponNumTableData.forEach(item=>{
                                if(item.coupon_id === element.coupon_id) {
                                    item.data_type = element.data_type
                                    item.num = element.num
                                }
                            }) 
                        }
                        
                        this.couponNumRowSelection = selectedKeys
                        this.smallCouponObj.autoCouponNumObj = result
                        this.couponNumSelectedRows = result
                    }
                    this.$message.success(res.message); 
                } else {
                    this.$message.error(res.message);
                }
            }).catch((error)=>{
                console.log("上传失败！" + error);
            }).finally(()=>{
                this.spinningProductPage = false
            })
        },
        handleCancel() {
            this.$emit('destoryEditCouponComponent')
        },
        setModifyRadio(type) {
            const item = this.modifyOptions.filter(item=>item.value === type)
            if(item.length>0) {
                let name = item[0].name
                let result = ''
                if(this.productAdjustObj.modifyRadio === 'move') {
                    const fixedPosition = this.productAdjustObj.fixedPosition
                    const fixedPositionArr = this.fixedPositionOptions.filter(item =>item.value === fixedPosition)
                    result = name + '' + fixedPositionArr[0].name
                } else if(this.productAdjustObj.modifyRadio == 'promote') {
                    const promotePosition = this.productAdjustObj.promotePosition
                    const promotePositionArr = this.promoteOptions.filter(item =>item.value === promotePosition)
                    result = name + '' + promotePositionArr[0].name
                } else if(this.productAdjustObj.modifyRadio == 'reduce') {
                    const reducePosition = this.productAdjustObj.reducePosition
                    const reduceOptionsArr = this.reduceOptions.filter(item =>item.value === reducePosition)
                    result = name + '' + reduceOptionsArr[0].name
                } 
                // else if(this.productAdjustObj.modifyRadio == 'add') {
                //     result = name + '' + this.productAdjustObj.modifyValue
                // }
                 else {
                    result = name
                }
                return result
            }else {
                return ''
            }
        },
        setUsedScope(value) {
            let name = []
            for (let index = 0; index < value.length; index++) {
                const element = value[index];
                this.productsTypeList.forEach(item=>{
                    if(element === item.key) {
                        name.push(item.value)
                    }
                })
            }
            if(name.length > 0) {
                return name.join(',');
            } else {
                return ''
            }
        },
        productAdjustOk() {
            console.log(this.productSelectedRows);//勾选数据
            if(this.productSelectedRows.length > 0) {
                //产品调整:校验
                if(!this.productAdjustObj.modifyRadio) {
                    return this.$message.warning(this.$t('message.strategyPushMgt.SelectModifiedContent'));
                }
                if(this.productAdjustObj.modifyRadio==='move'&& !this.productAdjustObj.fixedPosition) {
                    return this.$message.warning(this.$t('message.strategyPushMgt.SelectFixedPosition'));
                } else if (this.productAdjustObj.modifyRadio==='promote'&& !this.productAdjustObj.promotePosition){
                    return this.$message.warning(this.$t('message.strategyPushMgt.EnterPromotionInfo'));
                } else if (this.productAdjustObj.modifyRadio==='reduce'&& !this.productAdjustObj.reducePosition){
                    return this.$message.warning(this.$t('message.strategyPushMgt.FillDecreaseValue'));
                }
                // else if (this.productAdjustObj.modifyRadio==='add'&& !this.productAdjustObj.modifyValue){
                //     return this.$message.warning('请填写提升/降低！');
                // }
                if(this.productAdjustObj.usedScope.length===0) {
                    return this.$message.warning(this.$t('message.strategyPushMgt.SelectUsageRange'));
                }
                this.productResultData = utils.deepCopy(this.productSelectedRows)
                const modifyRadioStr = this.setModifyRadio(this.productAdjustObj.modifyRadio)
                const usedScopeStr = this.setUsedScope(this.productAdjustObj.usedScope)
                for (let i in this.productResultData) {
                    this.productResultData[i].content = modifyRadioStr;
                    this.productResultData[i].resource = usedScopeStr;
                }
                const params = {
                    content_type: this.productAdjustObj.modifyRadio,
                    content_num: null,
                    resource: this.productAdjustObj.usedScope
                }

                if(this.productAdjustObj.modifyRadio==='move') {
                    params.content_num = this.productAdjustObj.fixedPosition
                } else if(this.productAdjustObj.modifyRadio ==='promote') {
                    params.content_type ='add'
                    params.content_num = this.productAdjustObj.promotePosition
                } else if(this.productAdjustObj.modifyRadio ==='reduce') {
                    params.content_type ='add'
                    params.content_num = this.productAdjustObj.reducePosition
                }
                // else if (this.productAdjustObj.modifyRadio==='add'){
                //     params.content_num = this.productAdjustObj.modifyValue
                // } 
                else {
                    params.content_num = null
                }
                let arr = utils.deepCopy(this.productSelectedRows)
                for (let index = 0; index < arr.length; index++) {
                    arr[index] = { ...arr[index], ...params };  
                }
                this.smallCouponObj.autoProductObj = arr
            } else {
                // 产品调整为空
                this.productResultData = utils.deepCopy(this.productSelectedRows)
                this.smallCouponObj.autoProductObj = []
            }
            this.productShow = false
        },
        couponNumOk() {
           this.couponNumResultData = this.couponNumSelectedRows
           this.smallCouponObj.autoCouponNumObj = this.couponNumSelectedRows
           this.couponNumShow = false 
        },
        couponBaseControlOk() {
            this.couponBaseResultData = this.couponBaseSelectionRow
            this.smallCouponObj.autoCouponBaseObj = this.couponBaseSelectionRow
            this.couponBaseControl = false
        },
        onSelectChangeCouponNum(selectedKeys,selectedRows) {
            this.couponNumRowSelection = selectedKeys
            this.couponNumSelectedRows = selectedRows
        },
        changNum(val,record) {
            this.couponNumSelectedRows.filter(item=>{
                if(item.coupon_id === record.coupon_id) {
                    item.num = val
                }
            })
        },
        onSelectChangeProduct(selectedKeys,selectedRows) {
            this.productrowSelection = selectedKeys
            this.productSelectedRows = selectedRows
        },
        onSelectChangeCoupon(selectedKeys,selectedRows) {
            this.couponBaseRowSelection = selectedKeys
            this.couponBaseSelectionRow = selectedRows
        },
        getProductLevel3List() {
            AiProduct.getProductLevel3List(this,{params:{}}).then((response)=>{
                let res = response.data;
                if(res.code === '200') {
                    this.productData = res.data  
                } else {
                    this.productData = []
                }
            }).catch((error)=>{
                console.log("查询失败！" + error);
            })
        },
        getCouponNumList() {
            CouponTag.getCouponNumList(this,{params:{}}).then((response)=>{
                let res = response.data;
                if(res.code === '200') {
                    this.couponNumData = res.data
                } else {
                    this.couponNumData = []
                }
            }).catch((error)=>{
                console.log("查询失败！" + error);
            })
        },
        getCouponBaseList() {
            CouponTag.getCouponBaseList(this,{params:{}}).then((response)=>{
                let res = response.data;
                if(res.code === '200') {
                    this.couponBaseData = res.data
                } else {
                    this.couponBaseData = []
                }
            }).catch((error)=>{
                console.log("查询失败！" + error);
            })
        },
        // 根据key 返回id 
        getIdByKey(key) {
            if(key) {
                let id = null
                this.productsTypeList.forEach(item=>{
                    if(item.key === key){
                        id = item.id
                    }
                })
                return id
            }
        },
        couponNext2() {
            // 验证表单
            const productTypeList = this.autoProductTargetObj.productType // 产品选择来源 选择数据
            // if(productTypeList.length === 0) {
            //     return this.$message.warning('请选择产品选择来源！');
            // }
            if(productTypeList.length>0) {
                for(let i = 0;i < productTypeList.length;i++) {
                    const id = this.getIdByKey(productTypeList[i])
                    const importContent = this.autoProductTargetObj['important'+id]
                    const categoryCovered = this.autoProductTargetObj['categoryCovered'+id]
                    // if(importContent && categoryCovered.length > 0) {
                    if(importContent) {} else {
                        return this.$message.warning(this.$t('message.strategyManagement.SelectImportanceLevel'));
                    }
                    if(categoryCovered.length <= 0) {
                        return this.$message.warning(this.$t('message.strategyManagement.SelectCategory'));
                    }
                }
            }
            if (!this.autoProductTargetObj.chiefAim) {
                return this.$message.warning(this.$t('message.strategyPushMgt.SelectPrimaryTargets'));
            }

            if(this.autoProductTargetObj.otherAim.length > 0 && !this.autoProductTargetObj.otherAimPush) {
                if(this.autoProductTargetObj.otherAimPush === 0) {} else {
                    return this.$message.warning(this.$t('message.strategyPushMgt.EnterOtherTargets'));
                }
            }
            let arr = []
            productTypeList.forEach(item => {
                const id = this.getIdByKey(item)
                let obj = {}
                obj.modelName = item
                obj.rk = this.autoProductTargetObj['important'+id]
                obj.foodTypes = this.autoProductTargetObj['categoryCovered'+id]
                arr.push(obj)
            })
            this.smallCouponObj = {
                autoProductTargetObj: {},
                autoProductObj: [],
                autoCouponNumObj: [],
                autoCouponBaseObj: [],
                // pushTime: '',
                strategy_id: this.strategy_id
            }
            this.smallCouponObj.autoProductTargetObj.productSelect = arr
            this.smallCouponObj.autoProductTargetObj.chiefAim = this.autoProductTargetObj.chiefAim
            let otherAim = this.autoProductTargetObj.otherAim
            if(otherAim.length>0) {
                this.smallCouponObj.autoProductTargetObj.otherAim = 'true'
                this.smallCouponObj.autoProductTargetObj.otherAimPush = this.autoProductTargetObj.otherAimPush
            } else {
                this.smallCouponObj.autoProductTargetObj.otherAim = 'false'
                this.smallCouponObj.autoProductTargetObj.otherAimPush = 0
            }
            this.smallCouponObj.autoProductObj = this.detailInfo.autoProductObj
            this.smallCouponObj.autoCouponNumObj = this.detailInfo.autoCouponNumObj
            this.smallCouponObj.autoCouponBaseObj = this.detailInfo.autoCouponBaseObj
            // this.smallCouponObj.pushTime = this.detailInfo.pushTime
            this.autoCouponShow = false
            this.autoCouponShow2 = true
        },
        // couponNext3() {
        //     if(this.smallCouponObj.autoCouponBaseObj.length<=0) {
        //         // return this.$message.warning('保底优惠券不能为空！');
        //         this.couponPromptVisible = true
        //     } else {
        //         this.autoCouponShow2 = false
        //         this.autoCouponShow3 = true
        //     }
        // },
        getAutoMeta() {
            CouponTag.getAutoMeta(this,{params:{}}).then((response)=>{
                let res = response.data;
                if(res.code === '200') {
                    this.productsTypeList = res.data.model_name
                    this.categoryCoveredOptions = res.data.food_type
                    this.importantOptions = res.data.rk
                    // 初始化数据智能优惠券
                    if(this.couponType === 'detail') {
                        this.initDetailData()
                    } else if(this.couponType === 'edit') {
                        this.initEditData()
                    }
                } else {
                    this.productsTypeList = []
                    this.categoryCoveredOptions = []
                    this.importantOptions = []
                }
            })
            // .catch((error)=>{
            //     console.log("查询失败！" + error);
            // })
        },
        initDetailData() {
            const autoProductTargetObj = this.detailInfo.autoProductTargetObj
            this.autoProductTargetObj.chiefAim = autoProductTargetObj.chiefAim
            let productType = []
            autoProductTargetObj.productSelect.forEach(item => {
                productType.push(item.modelName)
            })
            // 重要性
            const productSelect = autoProductTargetObj.productSelect
            for (let index = 0; index < productSelect.length; index++) {
                const items = productSelect[index]
                const element = productSelect[index].modelName;
                this.productsTypeList.forEach(item => {
                    if(element === item.key) {  
                        const id = item.id
                        const categoryCovered = 'categoryCovered'+id
                        const important = 'important'+id
                        this.$set(this.autoProductTargetObj,categoryCovered,items.foodTypes)
                        this.$set(this.autoProductTargetObj,important,items.rk)
                     }
                })
            }
            this.autoProductTargetObj.productType = productType
            if(autoProductTargetObj.otherAim === 'true') {
                this.autoProductTargetObj.otherAim = [2]
                this.autoProductTargetObj.otherAimPush = autoProductTargetObj.otherAimPush
            } else {
                this.autoProductTargetObj.otherAim = []
                this.autoProductTargetObj.otherAimPush = null
            }
            const autoProductObj = utils.deepCopy(this.detailInfo.autoProductObj)
            autoProductObj.forEach(item=>{ // 列表数据的展示
                item.content = this.setContentType(item.content_type,item.content_num)
                let resource = item.resource
                item.resource = this.setResource(resource)
            })
            this.productResultData = autoProductObj
            this.couponNumResultData = this.detailInfo.autoCouponNumObj
            this.couponBaseResultData = this.detailInfo.autoCouponBaseObj
            this.valueTime = moment(this.detailInfo.pushTime,'HH:mm:ss')
            // console.log(this.autoProductTargetObj);       
        },
        initEditData() {
            this.initDetailData()
            // 保底优惠券:
            this.couponBaseRowSelection = []
            this.couponBaseSelectionRow = this.detailInfo.autoCouponBaseObj
            this.detailInfo.autoCouponBaseObj.forEach(item=>{
                this.couponBaseRowSelection.push(item.coupon_id)
            })
            // 优惠券数量控制:
            this.couponNumRowSelection = []
            this.couponNumSelectedRows = this.detailInfo.autoCouponNumObj
            this.detailInfo.autoCouponNumObj.forEach(item=>{
                this.couponNumRowSelection.push(item.coupon_id)
            })

            // 产品调整:
            this.productrowSelection = []
            this.productSelectedRows = this.detailInfo.autoProductObj
            this.detailInfo.autoProductObj.forEach(item=>{
                this.productrowSelection.push(item.level_3_code)
            })
            if(this.detailInfo.autoProductObj.length>0) {
               const autoProductObjItem = this.detailInfo.autoProductObj[0]
               this.productAdjustObj.modifyRadio = autoProductObjItem.content_type
              
               if(this.productAdjustObj.modifyRadio==='add') {// 提升/降低
                  const content_value = autoProductObjItem.content_num
                  if(content_value > 0) {
                    this.productAdjustObj.modifyRadio = 'promote'
                    this.productAdjustObj.promotePosition = content_value
                  } else {
                    this.productAdjustObj.modifyRadio = 'reduce'
                    this.productAdjustObj.reducePosition = content_value
                  }
                //   this.productAdjustObj.modifyValue = autoProductObjItem.content_num
               } else if(this.productAdjustObj.modifyRadio==='move') { // 固定位置
                  this.productAdjustObj.fixedPosition = autoProductObjItem.content_num
               }
               this.productAdjustObj.usedScope = autoProductObjItem.resource
            }
        },
        setContentType(type,num) {
            // const item = this.modifyOptions.filter(item=>item.value === type)
            // if(item.length>0) {
                // let name = item[0].name
                let result = ''
                if(type === 'move') {
                    const fixedPositionArr = this.fixedPositionOptions.filter(item =>item.value === num)
                    result = this.modifyOptions.filter(item=>item.value === type)[0].name + ' ' + fixedPositionArr[0].name
                } else if(type === 'add') {
                    if(num >0 ) {
                        const num_value = this.promoteOptions.filter(item =>item.value === num)
                        result = '上升' + ' ' + num_value[0].name
                    } else {
                        const num_value = this.reduceOptions.filter(item =>item.value === num)
                        result = '下降' + ' ' + num_value[0].name
                    }
                } else {
                    result = this.modifyOptions.filter(item=>item.value === type)[0].name
                }               
                return result
            // }else {
                // return ''
            // }
        },
        setResource(arr) {
            let name = []
            if(arr) {
                for (let index = 0; index < arr.length; index++) {
                    const element = arr[index];
                    this.productsTypeList.forEach(item=>{
                        if(element === item.key) {
                            name.push(item.value)
                        }
                    })
                }
                return name.join(',')
            } else {
                return null
            }
        },
        productTypeChange() {
            this.forceUpdate()
        },
        changeCategoryCovered(val,num) {
            this.forceUpdate()
        },
        otherAimChange(val) {
            if(val.length === 0) {
                this.autoProductTargetObj.otherAimPush = void 0
            } else if (val[0] === 2) {
                this.autoProductTargetObj.otherAimPush = 3
            }
            this.forceUpdate()
        },
        productControl() {
            this.productShow = true
        },
        productNumControl() {
            this.updateControlNum()
            this.couponNumShow = true
        },
        couponBaseEdit() {
            this.couponBaseControl = true
        },
        onChangeTime(time, timeString) {
            if(time) {
                this.valueTime = moment(timeString,'HH:mm')
                this.smallCouponObj.pushTime = timeString + ":00";
            }else {
                this.valueTime = null
                this.smallCouponObj.pushTime = '';
            }
            console.log(this.smallCouponObj);
        },
        savaAutoCouponProductConfig() {//编辑确认按钮
            // if(!this.smallCouponObj.pushTime) {
            //     return this.$message.warning('请填写时间！');
            // }
            // console.log(this.smallCouponObj);
            if(this.smallCouponObj.autoCouponBaseObj.length<=0) {
                // return this.$message.warning('保底优惠券不能为空！');
                this.couponPromptVisible = true
            } else {
                this.createStrategy()
            }

            // 保存
            // this.loading_coupon = true
            // CouponTag.saveAutoCouponProductConfig(this,{data: this.smallCouponObj}).then((response)=>{
            //     let res=response.data;
            //     if(res.code ==='200') {
            //         this.loading_coupon = false
            //         this.$message.success(res.message);
            //         this.$emit('destoryEditCouponComponent')
            //         // this.$emit('getStrategyAction')
            //         this.autoCouponShow3 = false
            //     } else {
            //         this.$message.error(res.message);
            //     }
            // }).catch((error)=>{
            //     console.log("新增失败！" + error);
            // }).finally(()=>{
            //     this.loading_coupon = false
            // })
        },
        createStrategy() {
            let params = {
                strategyMain: this.strategy,
                type: 2,
                config: this.smallCouponObj
            }
            // console.log(params);
            // 保存
            this.loading_coupon = true
            launchStrategyService.createStrategy(this, {data: params})
            .then((response) => {
                let res = response.data;
                if (res.code == 200) {
                    this.$message.success(res.message);
                    setTimeout(() => {
                        this.loading_coupon = false
                        this.autoCouponShow2 = false
                        this.$emit('destoryEditCouponComponent')
                        this.$emit('refreshStrategyTable')     
                    }, 1000);
                } else {
                    this.$message.error(res.message);
                }
            })
            .finally(()=>{
                this.loading_coupon = false
            })
            // this.loading_coupon = true
            // launchStrategyService.saveStrategyAndAutoConfig(this, {data: params})
            // .then((response) => {
            //     let res = response.data;
            //     if (res.code == 200) {
            //         this.$message.success(res.message);
            //         setTimeout(() => {
            //             this.loading_coupon = false
            //             this.autoCouponShow2 = false
            //             this.$emit('destorySmallCoupon')
            //             this.$emit('refreshStrategyTable')     
            //         }, 1000);
            //     } else {
            //         this.$message.error(res.message);
            //     }
            // })
            // .finally(()=>{
            //     this.loading_coupon = false
            // })
        },
        forceUpdate() {
            this.$forceUpdate()
        },
    }
}
</script>
<style scoped lang="less">
    .coupon-required-text {
        display: inline-block;
        color: #f5222d;
        width: 12px;
    }
    .edit-btn {
        margin-top: -4px;
    }
    .mr10 {
        margin-right: 10px;
    }
    .title-name {
        font-weight: bold;
        color: #000000;
    }
    .inline-block {
        display: flex;
    }
    .ant-checkbox-wrapper+.ant-checkbox-wrapper {
        margin-left: 0;
    }
    .mt6 {
        margin-top: 6px;
    }
    .ml40 {
        margin-left: 40px
    }
    .pr20 {
        padding-right:20px
    }
    .search_input_style {
        width: 360px;
        margin-bottom:14px
    }
    .product-table ::v-deep .ant-empty-normal {
        margin: 0!important;
    }
    .mid > div {
        margin-bottom: 5px;
    }

    .modal-container ::v-deep .ant-checkbox-disabled.ant-checkbox-checked .ant-checkbox-inner::after {
        border-color: #fefefe;
    }
    .modal-container ::v-deep .ant-input-number-disabled {
        color: #000000;
    }
    .modal-container ::v-deep .ant-radio-button-wrapper-disabled.ant-radio-button-wrapper-checked {
        background-color: var(--main-color);
    }
    .modal-container ::v-deep .ant-radio-disabled .ant-radio-inner::after {
        background-color: var(--main-color);
    }
    .modal-product {
        ::v-deep .ant-btn-primary:not([disabled]):hover,
        ::v-deep .ant-btn-primary:not([disabled]):focus {
            border-color: var(--main-color)!important;
        }
    }
    .prompt-text {
        font-size: 15px;
    }
    .exclamation-circle {
        color: var(--main-color);
    }
</style>