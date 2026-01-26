<template>
    <div>
        <a-row type="flex">
            <a-col :span="8">
                <a-card class="tab-plan-row2">
                    <a-radio-group :size="$globalSize" class="float-right" default-value="a"  @change="value => changeCharts(value, 'mallDirectlyNotOlecharts')">
                        <a-radio-button value="a"><a-icon type="bar-chart" /></a-radio-button>
                        <a-radio-button value="b"><a-icon type="pie-chart" /></a-radio-button>
                    </a-radio-group>
                    <div class="chart-title">微商城直营非奥莱新老客户状态类累计消费次数</div>
                    <div id="mallDirectlyNotOlecharts" class="width-100" style="height:230px;"></div>
                </a-card>       
            </a-col>
            <a-col :span="8">
                <a-card class="tab-plan-row2">
                    <a-radio-group :size="$globalSize" class="float-right" default-value="a"  @change="value => changeCharts(value, 'mallDirectlyOverallcharts')">
                        <a-radio-button value="a"><a-icon type="bar-chart" /></a-radio-button>
                        <a-radio-button value="b"><a-icon type="pie-chart" /></a-radio-button>
                    </a-radio-group>
                    <div class="chart-title">微商城直营整体新老客户状态类累计消费次数</div>
                    <div id="mallDirectlyOverallcharts" class="width-100" style="height:230px"></div>
                </a-card>
            </a-col>
            <a-col :span="8">
                <a-card class="tab-plan-row2">
                    <a-radio-group :size="$globalSize" class="float-right" default-value="a"  @change="value => changeCharts(value, 'mallSellOlecharts')">
                        <a-radio-button value="a"><a-icon type="bar-chart" /></a-radio-button>
                        <a-radio-button value="b"><a-icon type="pie-chart" /></a-radio-button>
                    </a-radio-group>
                    <div class="chart-title">微商城经销奥莱新老客户状态类累计消费次数</div>
                    <div id="mallSellOlecharts" class="width-100" style="height:230px"></div>
                </a-card>
            </a-col>
        </a-row>
        <div style="height:10px"></div>
        <a-row type="flex">
            <a-col :span="8">
                <a-card class="tab-plan-row2">
                    <a-radio-group :size="$globalSize" class="float-right" default-value="a"  @change="value => changeCharts(value, 'mallSellNotOlecharts')">
                        <a-radio-button value="a"><a-icon type="bar-chart" /></a-radio-button>
                        <a-radio-button value="b"><a-icon type="pie-chart" /></a-radio-button>
                    </a-radio-group>
                    <div class="chart-title">微商城经销非奥莱新老客户状态类累计消费次数</div>
                    <div id="mallSellNotOlecharts" class="width-100" style="height:230px"></div>
                </a-card>       
            </a-col>
            <a-col :span="8">
                <a-card class="tab-plan-row2">
                    <a-radio-group :size="$globalSize" class="float-right" default-value="a"  @change="value => changeCharts(value, 'mallSellOverallcharts')">
                        <a-radio-button value="a"><a-icon type="bar-chart" /></a-radio-button>
                        <a-radio-button value="b"><a-icon type="pie-chart" /></a-radio-button>
                    </a-radio-group>
                    <div class="chart-title">微商城经销整体新老客户状态类累计消费次数</div>
                    <div id="mallSellOverallcharts" class="width-100" style="height:230px"></div>
                </a-card>
            </a-col>
            <a-col :span="8">
                <a-card class="tab-plan-row2">
                    <a-radio-group :size="$globalSize" class="float-right" default-value="a"  @change="value => changeCharts(value, 'mallOverallecharts')">
                        <a-radio-button value="a"><a-icon type="bar-chart" /></a-radio-button>
                        <a-radio-button value="b"><a-icon type="pie-chart" /></a-radio-button>
                    </a-radio-group>
                    <div class="chart-title">微商城整体新老客户状态类累计消费次数</div>
                    <div id="mallOverallecharts" class="width-100" style="height:230px"></div>
                </a-card>
            </a-col>
        </a-row>
        <div style="height:10px"></div>
        <a-row type="flex">
            <a-col :span="8">
                <a-card class="tab-plan-row2">
                    <a-radio-group :size="$globalSize" class="float-right" default-value="a"  @change="value => changeCharts(value, 'boxDirectlyOlecharts')">
                        <a-radio-button value="a"><a-icon type="bar-chart" /></a-radio-button>
                        <a-radio-button value="b"><a-icon type="pie-chart" /></a-radio-button>
                    </a-radio-group>
                    <div class="chart-title">BOX直营奥莱新老客户状态类累计消费次数</div>
                    <div id="boxDirectlyOlecharts" class="width-100" style="height:230px"></div>
                </a-card>       
            </a-col>
            <a-col :span="8">
                <a-card class="tab-plan-row2">
                    <a-radio-group :size="$globalSize" class="float-right" default-value="a"  @change="value => changeCharts(value, 'boxDirectlyNotOlecharts')">
                        <a-radio-button value="a"><a-icon type="bar-chart" /></a-radio-button>
                        <a-radio-button value="b"><a-icon type="pie-chart" /></a-radio-button>
                    </a-radio-group>
                    <div class="chart-title">BOX直营非奥莱新老客户状态类累计消费次数</div>
                    <div id="boxDirectlyNotOlecharts" class="width-100" style="height:230px"></div>
                </a-card>
            </a-col>
            <a-col :span="8">
                <a-card class="tab-plan-row2">
                    <a-radio-group :size="$globalSize" class="float-right" default-value="a"  @change="value => changeCharts(value, 'boxDirectlyOverallecharts')">
                        <a-radio-button value="a"><a-icon type="bar-chart" /></a-radio-button>
                        <a-radio-button value="b"><a-icon type="pie-chart" /></a-radio-button>
                    </a-radio-group>
                    <div class="chart-title">BOX直营整体新老客户状态类累计消费次数</div>
                    <div id="boxDirectlyOverallecharts" class="width-100" style="height:230px"></div>
                </a-card>
            </a-col>
        </a-row>
        <div style="height:10px"></div>
        <a-row type="flex">
            <a-col :span="8">
                <a-card class="tab-plan-row2">
                    <a-radio-group :size="$globalSize" class="float-right" default-value="a"  @change="value => changeCharts(value, 'boxSellOlecharts')">
                        <a-radio-button value="a"><a-icon type="bar-chart" /></a-radio-button>
                        <a-radio-button value="b"><a-icon type="pie-chart" /></a-radio-button>
                    </a-radio-group>
                    <div class="chart-title">BOX经销奥莱新老客户状态类累计消费次数</div>
                    <div id="boxSellOlecharts" class="width-100" style="height:230px"></div>
                </a-card>       
            </a-col>
            <a-col :span="8">
                <a-card class="tab-plan-row2">
                    <a-radio-group :size="$globalSize" class="float-right" default-value="a"  @change="value => changeCharts(value, 'boxSellNotOlecharts')">
                        <a-radio-button value="a"><a-icon type="bar-chart" /></a-radio-button>
                        <a-radio-button value="b"><a-icon type="pie-chart" /></a-radio-button>
                    </a-radio-group>
                    <div class="chart-title">BOX经销非奥莱新老客户状态类累计消费次数</div>
                    <div id="boxSellNotOlecharts" class="width-100" style="height:230px"></div>
                </a-card>
            </a-col>
            <a-col :span="8">
                <a-card class="tab-plan-row2">
                    <a-radio-group :size="$globalSize" class="float-right" default-value="a"  @change="value => changeCharts(value, 'boxSellOverallecharts')">
                        <a-radio-button value="a"><a-icon type="bar-chart" /></a-radio-button>
                        <a-radio-button value="b"><a-icon type="pie-chart" /></a-radio-button>
                    </a-radio-group>
                    <div class="chart-title">BOX经销整体新老客户状态类累计消费次数</div>
                    <div id="boxSellOverallecharts" class="width-100" style="height:230px"></div>
                </a-card>
            </a-col>
        </a-row>
        <div style="height:10px"></div>
        <a-row type="flex">
            <a-col :span="8">
                <a-card class="tab-plan-row2">
                    <a-radio-group :size="$globalSize" class="float-right" default-value="a"  @change="value => changeCharts(value, 'boxOverallecharts')">
                        <a-radio-button value="a"><a-icon type="bar-chart" /></a-radio-button>
                        <a-radio-button value="b"><a-icon type="pie-chart" /></a-radio-button>
                    </a-radio-group>
                    <div class="chart-title">BOX整体新老客户状态类累计消费次数</div>
                    <div id="boxOverallecharts" class="width-100" style="height:230px"></div>
                </a-card>       
            </a-col>
            <a-col :span="8">
                <a-card class="tab-plan-row2">
                    <a-radio-group :size="$globalSize" class="float-right" default-value="a"  @change="value => changeCharts(value, 'OfflineDirectlyOlecharts')">
                        <a-radio-button value="a"><a-icon type="bar-chart" /></a-radio-button>
                        <a-radio-button value="b"><a-icon type="pie-chart" /></a-radio-button>
                    </a-radio-group>
                    <div class="chart-title">线下直营奥莱新老客户状态类累计消费次数</div>
                    <div id="OfflineDirectlyOlecharts" class="width-100" style="height:230px"></div>
                </a-card>
            </a-col>
            <a-col :span="8">
                <a-card class="tab-plan-row2">
                    <a-radio-group :size="$globalSize" class="float-right" default-value="a"  @change="value => changeCharts(value, 'OfflineDirectlyNotOlecharts')">
                        <a-radio-button value="a"><a-icon type="bar-chart" /></a-radio-button>
                        <a-radio-button value="b"><a-icon type="pie-chart" /></a-radio-button>
                    </a-radio-group>
                    <div class="chart-title">线下直营非奥莱老客户状态类累计消费次数</div>
                    <div id="OfflineDirectlyNotOlecharts" class="width-100" style="height:230px"></div>
                </a-card>
            </a-col>
        </a-row>
        <div style="height:10px"></div>
        <a-row type="flex">
            <a-col :span="8">
                <a-card class="tab-plan-row2">
                    <a-radio-group :size="$globalSize" class="float-right" default-value="a"  @change="value => changeCharts(value, 'OfflineDirectlyOverallecharts')">
                        <a-radio-button value="a"><a-icon type="bar-chart" /></a-radio-button>
                        <a-radio-button value="b"><a-icon type="pie-chart" /></a-radio-button>
                    </a-radio-group>
                    <div class="chart-title">线下直营整体新老客户状态类累计消费次数</div>
                    <div id="OfflineDirectlyOverallecharts" class="width-100" style="height:230px"></div>
                </a-card>       
            </a-col>
            <a-col :span="8">
                <a-card class="tab-plan-row2">
                    <a-radio-group :size="$globalSize" class="float-right" default-value="a"  @change="value => changeCharts(value, 'OfflineSellOlecharts')">
                        <a-radio-button value="a"><a-icon type="bar-chart" /></a-radio-button>
                        <a-radio-button value="b"><a-icon type="pie-chart" /></a-radio-button>
                    </a-radio-group>
                    <div class="chart-title">线下经销奥莱老客户状态类累计消费次数</div>
                    <div id="OfflineSellOlecharts" class="width-100" style="height:230px"></div>
                </a-card>
            </a-col>
            <a-col :span="8">
                <a-card class="tab-plan-row2">
                    <a-radio-group :size="$globalSize" class="float-right" default-value="a"  @change="value => changeCharts(value, 'OfflineSellNotOlecharts')">
                        <a-radio-button value="a"><a-icon type="bar-chart" /></a-radio-button>
                        <a-radio-button value="b"><a-icon type="pie-chart" /></a-radio-button>
                    </a-radio-group>
                    <div class="chart-title">线下经销非奥莱老客户状态类累计消费次数</div>
                    <div id="OfflineSellNotOlecharts" class="width-100" style="height:230px"></div>
                </a-card>
            </a-col>
        </a-row>
        <div style="height:10px"></div>
        <a-row type="flex">
            <a-col :span="8">
                <a-card class="tab-plan-row2">
                    <a-radio-group :size="$globalSize" class="float-right" default-value="a"  @change="value => changeCharts(value, 'OfflineSellOverallecharts')">
                        <a-radio-button value="a"><a-icon type="bar-chart" /></a-radio-button>
                        <a-radio-button value="b"><a-icon type="pie-chart" /></a-radio-button>
                    </a-radio-group>
                    <div class="chart-title">线下经销整体新老客户状态类累计消费次数</div>
                    <div id="OfflineSellOverallecharts" class="width-100" style="height:230px"></div>
                </a-card>       
            </a-col>
            <a-col :span="8">
                <a-card class="tab-plan-row2">
                    <a-radio-group :size="$globalSize" class="float-right" default-value="a"  @change="value => changeCharts(value, 'OfflineDirectlyecharts')">
                        <a-radio-button value="a"><a-icon type="bar-chart" /></a-radio-button>
                        <a-radio-button value="b"><a-icon type="pie-chart" /></a-radio-button>
                    </a-radio-group>
                    <div class="chart-title">线下整体老客户状态类累计消费次数</div>
                    <div id="OfflineDirectlyecharts" class="width-100" style="height:230px"></div>
                </a-card>
            </a-col>
            <a-col :span="8">
                <a-card class="tab-plan-row2">
                    <a-radio-group :size="$globalSize" class="float-right" default-value="a"  @change="value => changeCharts(value, 'ecommerceDirectlycharts')">
                        <a-radio-button value="a"><a-icon type="bar-chart" /></a-radio-button>
                        <a-radio-button value="b"><a-icon type="pie-chart" /></a-radio-button>
                    </a-radio-group>
                    <div class="chart-title">电商整体老客户状态类累计消费次数</div>
                    <div id="ecommerceDirectlycharts" class="width-100" style="height:230px"></div>
                </a-card>
            </a-col>
        </a-row>
    </div>
</template>
<script>
import util from "@/utils";
import { histogramChart, horizontalHistogramChart ,pieChart} from "@/utils/myCharts.js"
export default {
    name: 'PurchaseLabel',
    data() {
        return {
            util,
            mallData: {
                datax: [ '01','02','03','04','05','06','07','08','09','10','11','12'],
                datay: [100,90,80,70,60,50,40,30,20,10,20,60],
            },
            pieChartData: {
                legend: [ '01','02','03','04','05','06','07','08','09','10','11','12'],
                data: [
                        {value: 50, name: '01'},
                        {value: 10, name: '02'},
                        {value: 50, name: '03'},
                        {value: 10, name: '04'},
                        {value: 50, name: '05'},
                        {value: 10, name: '06'},
                        {value: 50, name: '07'},
                        {value: 10, name: '08'},
                        {value: 50, name: '09'},
                        {value: 10, name: '10'},
                        {value: 50, name: '11'},
                        {value: 10, name: '12'}
                    ]
            }

        }
    },
    mounted() {
        this.initPurchaseCharts()
    },
    methods: {
        initPurchaseCharts() {
            histogramChart('mallDirectlyNotOlecharts',this.mallData)
            histogramChart('mallDirectlyOverallcharts',this.mallData)
            histogramChart('mallSellOlecharts',this.mallData)
            histogramChart('mallSellNotOlecharts',this.mallData)
            histogramChart('mallSellOverallcharts',this.mallData)
            histogramChart('mallOverallecharts',this.mallData)
            histogramChart('boxDirectlyOlecharts',this.mallData)
            histogramChart('boxDirectlyNotOlecharts',this.mallData)
            histogramChart('boxDirectlyOverallecharts',this.mallData)
            histogramChart('boxSellOlecharts',this.mallData)
            histogramChart('boxSellNotOlecharts',this.mallData)
            histogramChart('boxSellOverallecharts',this.mallData)
            histogramChart('boxOverallecharts',this.mallData)
            histogramChart('OfflineDirectlyOlecharts',this.mallData)
            histogramChart('OfflineDirectlyNotOlecharts',this.mallData)
            histogramChart('OfflineDirectlyOverallecharts',this.mallData)
            histogramChart('OfflineSellOlecharts',this.mallData)
            histogramChart('OfflineSellNotOlecharts',this.mallData)
            histogramChart('OfflineSellOverallecharts',this.mallData)
            histogramChart('OfflineDirectlyecharts',this.mallData)
            histogramChart('ecommerceDirectlycharts',this.mallData)
        },
        changeCharts(targetValue,targetId) {
            let id = targetId;
            let type = targetValue.target.value;
            if(type === 'b') {
                pieChart(id,this.pieChartData)
            }else {
                histogramChart(id,this.mallData)
            }
            // if(id === 'childBirthdaycharts') {
            //     if(type === 'b') {
            //         pieChart(id,this.pieChartData)
            //     }else {
            //         histogramChart(id,this.childBirthdayData)
            //     }
            // }else if(id === 'adultBirthdaycharts') {
            //     if(type === 'b') {
            //         pieChart(id,this.pieChartData)
            //     }else {
            //         histogramChart(id,this.childBirthdayData)
            //     }
            // }   
        },
    }
}
</script>
<style lang="less" scoped>
    .tab-plan-row2 {
        height: 300px;

         .float-right{
            float: right;
        }

        .width-100 {
            width: 100%;
        }

        .chart-title {
            font-size: 13px;
            font-weight: bold;
            text-align: left;
            color: rgba(0, 0, 0, .8);
        }
    }
    // radio-group 样式
    .ant-radio-button-wrapper:hover {
        color: orange!important;
    }
    .ant-radio-button-wrapper-checked:not(.ant-radio-button-wrapper-disabled),
    .ant-radio-button-wrapper-checked:not(.ant-radio-button-wrapper-disabled):active {
        color: orange!important;
        border-color:orange!important;
    }
    .ant-radio-button-wrapper-checked:not(.ant-radio-button-wrapper-disabled)::before {
        background-color: orange!important;
    }
</style>