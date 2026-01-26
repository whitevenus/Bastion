<template>
    <div>
        <a-row type="flex">
            <a-col :span="12">
                <a-card class="tab-plan-row2 border-chart-container">
                    <div>
                        <a-radio-group :size="$globalSize" class="float-right" default-value="a"  @change="value => changeCharts(value, 'CouponsDistribution')">
                            <a-radio-button value="a"><a-icon type="bar-chart" /></a-radio-button>
                            <a-radio-button value="b"><a-icon type="pie-chart" /></a-radio-button>
                        </a-radio-group>
                        <div class="chart-title">
                            <span>离卡券过期剩余日期分布</span>
                            <span class="time-title">时间范围：2021-05-7~2021-07-01</span>
                        </div>
                    </div>      
                    <div class="Chart-Title" style="font-size: 30px;font-weight: bold">2000个</div>
                    <div class="Chart-Description" style="color: rgba(0,0,0,0.45)">卡券总数</div>
                    <div id="CouponsDistribution" style="width:85%;height:210px"></div>
                </a-card>       
            </a-col>
            <a-col :span="12">
                <a-card class="tab-plan-row2">
                    <a-radio-group :size="$globalSize" class="float-right" default-value="a"  @change="value => changeCharts(value, 'Couponclassification')">
                        <a-radio-button value="a"><a-icon type="bar-chart" /></a-radio-button>
                        <a-radio-button value="b"><a-icon type="pie-chart" /></a-radio-button>
                    </a-radio-group>
                    <div class="chart-title">已领取指定卡券分类占比</div>
                    <div id="Couponclassification" style="width:100%;height:230px"></div>
                </a-card>
            </a-col>
        </a-row> 
    </div>
</template>
<script>
import util from "@/utils";
import { histogramChart, horizontalHistogramChart ,pieChart} from "@/utils/myCharts.js"
export default {
    name: 'MarketingActivitylabel',
    data() {
        return{
            util,
            couponsDistributionData: {
                data: {"7~15天":81,"15~30天":4074,"30~90天":9237,"<7天":42},
                legend: ["<7天","7~15天","15~30天","30~90天"],
            },
            couponsDistributionPieData: {
                name: '卡券过期日期',
                legend: ["<7天","7~15天","15~30天","30~90天"],
                data: [
                        {value: 50, name: '<7天'},
                        {value: 10, name: '7~15天'},
                        {value: 50, name: '15~30天'},
                        {value: 10, name: '30~90天'}
                    ]
            },
            CouponclassificationData: {
                datax: ['BOX', 'GGSQ', 'DMKQ', 'DMKQ', 'LSHD', 'WXSC', 'DXJQ'],
                datay: [120, 200, 150, 80, 70, 110, 130]
            },
            CouponclassificationPieData: {
                name: '卡券',
                legend: ['BOX', 'GGSQ', 'DMKQ','LSHD', 'WXSC', 'DXJQ'],
                data: [
                        {value: 50, name: 'BOX'},
                        {value: 10, name: 'GGSQ'},
                        {value: 50, name: 'DMKQ'},
                        {value: 10, name: 'LSHD'},
                        {value: 40, name: 'WXSC'},
                        {value: 40, name: 'DXJQ'}
                    ]
            }
        }
    },
    mounted() {
        this.initMarketingActivitiesCharts()
    },
    methods: {
        initMarketingActivitiesCharts() {
            horizontalHistogramChart('CouponsDistribution',this.couponsDistributionData)
            histogramChart('Couponclassification',this.CouponclassificationData)
        },
        changeCharts(targetValue,targetId) {
            let id = targetId;
            let type = targetValue.target.value;
            if(id === 'CouponsDistribution') { //离卡券过期剩余日期分布
                if(type === 'b') {
                    pieChart(id,this.couponsDistributionPieData)
                }else {
                    horizontalHistogramChart(id,this.couponsDistributionData)
                }
            }else if(id === 'Couponclassification') { //已领取指定卡券分类占比
                    if(type === 'b') {
                    pieChart(id,this.CouponclassificationPieData)
                }else {
                    histogramChart(id,this.CouponclassificationData)
                }
            }  
        }

    }
}
</script>
<style lang="less" scoped>
    .tab-plan-row2 {
        height: 340px;

        .chart-title {
            font-size: 13px;
            font-weight: bold;
            text-align: left;
            color: rgba(0, 0, 0, .8);

            .time-title {
                padding-left: 5%;
                font-weight: normal;
                color: rgba(0, 0, 0, .6);
            }
        }

        .float-right{
            float: right;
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
