<template>
    <div>
        <a-row type="flex">
            <a-col :span="6">
                <a-card class="border-radious-5 tab-plan-row">
                    <span class="chart-title">小孩生日月</span>
                    <a-radio-group :size="$globalSize" class="float-right" default-value="a"  @change="value => changeCharts(value, 'childBirthdaycharts')">
                        <a-radio-button value="a"><a-icon type="bar-chart" /></a-radio-button>
                        <a-radio-button value="b"><a-icon type="pie-chart" /></a-radio-button>
                    </a-radio-group>
                    <div id="childBirthdaycharts" style="width:85%;height:170px"></div>
                </a-card>
            </a-col>
            <a-col :span="6">
                <a-card class="border-radious-5 tab-plan-row">
                    <span class="chart-title">大人生日月</span>
                    <a-radio-group :size="$globalSize" class="float-right" default-value="a"  @change="value => changeCharts(value, 'adultBirthdaycharts')">
                        <a-radio-button value="a"><a-icon type="bar-chart" /></a-radio-button>
                        <a-radio-button value="b"><a-icon type="pie-chart" /></a-radio-button>
                    </a-radio-group>
                    <div id="adultBirthdaycharts" style="width:85%;height:170px"></div>
                </a-card>
            </a-col>
            <a-col :span="6">
                <a-card class="border-radious-5 tab-plan-row">
                    <span class="chart-title">用户性别</span>
                    <a-radio-group :size="$globalSize" class="float-right" default-value="a"  @change="value => changeCharts(value, 'userSexcharts')">
                        <a-radio-button value="a"><a-icon type="bar-chart" /></a-radio-button>
                        <a-radio-button value="b"><a-icon type="pie-chart" /></a-radio-button>
                    </a-radio-group>
                    <div id="userSexcharts" style="width:85%;height:170px"></div>
                </a-card>
            </a-col>
            <a-col :span="6">
                <a-card class="border-radious-5 tab-plan-row">
                    <a-radio-group :size="$globalSize" class="float-right" default-value="a"  @change="value => changeCharts(value, 'followBrandcharts')">
                        <a-radio-button value="a"><a-icon type="bar-chart" /></a-radio-button>
                        <a-radio-button value="b"><a-icon type="pie-chart" /></a-radio-button>
                    </a-radio-group>
                    <div class="chart-title">关注品牌公众号</div>
                    <div id="followBrandcharts" style="width:85%;height:170px"></div>
                </a-card>
            </a-col>
        </a-row>
        <div style="height:10px;"></div>
        <a-row type="flex">
            <a-col :span="6">
                <a-card class="bordered tab-plan-row">
                    <a-radio-group :size="$globalSize" class="float-right" default-value="a"  @change="value => changeCharts(value, 'groupIdcharts')">
                        <a-radio-button value="a"><a-icon type="bar-chart" /></a-radio-button>
                        <a-radio-button value="b"><a-icon type="pie-chart" /></a-radio-button>
                    </a-radio-group>
                    <div class="chart-title">集团卡号</div>
                    <div id="groupIdcharts" style="width:85%;height:170px"></div>
                </a-card>
            </a-col>
            <a-col :span="6">
                <a-card class="bordered tab-plan-row">
                    <a-radio-group :size="$globalSize" class="float-right" default-value="a"  @change="value => changeCharts(value, 'memberGradecharts')">
                        <a-radio-button value="a"><a-icon type="bar-chart" /></a-radio-button>
                        <a-radio-button value="b"><a-icon type="pie-chart" /></a-radio-button>
                    </a-radio-group>
                    <div class="chart-title">会员等级</div>
                    <div id="memberGradecharts" style="width:85%;height:170px"></div>
                </a-card>
            </a-col>
            <a-col :span="6">
                <a-card bordered class="tab-plan-row">
                    <a-radio-group :size="$globalSize" class="float-right" default-value="a"  @change="value => changeCharts(value, 'memberTypecharts')">
                        <a-radio-button value="a"><a-icon type="bar-chart" /></a-radio-button>
                        <a-radio-button value="b"><a-icon type="pie-chart" /></a-radio-button>
                    </a-radio-group>
                    <div class="chart-title">会员类型</div>
                    <div id="memberTypecharts" style="width:85%;height:170px"></div>
                </a-card>
            </a-col>
            <a-col :span="6">
                <a-card class="border-radious-5 tab-plan-row">
                    <a-radio-group :size="$globalSize" class="float-right" default-value="a"  @change="value => changeCharts(value, 'openIdcharts')">
                        <a-radio-button value="a"><a-icon type="bar-chart" /></a-radio-button>
                        <a-radio-button value="b"><a-icon type="pie-chart" /></a-radio-button>
                    </a-radio-group>
                    <div class="chart-title">微信OPENID</div>
                    <div id="openIdcharts" style="width:85%;height:170px"></div>
                </a-card>
            </a-col>
        </a-row>
        <div style="height:10px;"></div>
        <a-row type="flex">
            <a-col :span="6">
                <a-card class="border-radious-5 tab-plan-row">
                    <span class="chart-title">会员卡号</span>
                    <a-radio-group :size="$globalSize" class="float-right" default-value="a"  @change="value => changeCharts(value, 'vipIdcharts')">
                        <a-radio-button value="a"><a-icon type="bar-chart" /></a-radio-button>
                        <a-radio-button value="b"><a-icon type="pie-chart" /></a-radio-button>
                    </a-radio-group>
                    <div id="vipIdcharts" style="width:85%;height:170px"></div>
                </a-card>
            </a-col>
            <a-col :span="6">
                <a-card class="border-radious-5 tab-plan-row">
                    <a-radio-group :size="$globalSize" class="float-right" default-value="a"  @change="value => changeCharts(value, 'cardPointLeftcharts')">
                        <a-radio-button value="a"><a-icon type="bar-chart" /></a-radio-button>
                        <a-radio-button value="b"><a-icon type="pie-chart" /></a-radio-button>
                    </a-radio-group>
                    <div class="chart-title">即将过期积分</div>
                    <div id="cardPointLeftcharts" style="width:85%;height:170px"></div>
                </a-card>
            </a-col>
            <a-col :span="6">
                <a-card class="border-radious-5 tab-plan-row">
                    <a-radio-group :size="$globalSize" class="float-right" default-value="a"  @change="value => changeCharts(value, 'cardPointscharts')">
                        <a-radio-button value="a"><a-icon type="bar-chart" /></a-radio-button>
                        <a-radio-button value="b"><a-icon type="pie-chart" /></a-radio-button>
                    </a-radio-group>
                    <div class="chart-title">当前积分余额</div>
                    <div id="cardPointscharts" style="width:85%;height:170px"></div>
                </a-card>
            </a-col>
            <a-col :span="6">
                <a-card class="border-radious-5 tab-plan-row">
                    <a-radio-group :size="$globalSize" class="float-right" default-value="a"  @change="value => changeCharts(value, 'cardStatusRankingchart')">
                        <a-radio-button value="a"><a-icon type="bar-chart" /></a-radio-button>
                        <a-radio-button value="b"><a-icon type="pie-chart" /></a-radio-button>
                    </a-radio-group>
                    <div class="chart-title">会员积分排名</div>
                    <div id="cardStatusRankingchart" style="width:85%;height:170px"></div>
                </a-card>
            </a-col>
        </a-row>
        <div style="height:10px;"></div>
        <a-row type="flex">
            <a-col :span="6">
                <a-card class="border-radious-5 tab-plan-row">
                    <span class="chart-title">用户常住城市名</span>
                    <a-radio-group :size="$globalSize" class="float-right" default-value="a"  @change="value => changeCharts(value, 'citycharts')">
                        <a-radio-button value="a"><a-icon type="bar-chart" /></a-radio-button>
                        <a-radio-button value="b"><a-icon type="pie-chart" /></a-radio-button>
                    </a-radio-group>
                    <div id="citycharts" style="width:85%;height:170px"></div>
                </a-card>       
            </a-col>
            <a-col :span="6">
                <a-card class="border-radious-5 tab-plan-row">
                    <a-radio-group :size="$globalSize" class="float-right" default-value="a"  @change="value => changeCharts(value, 'proviencecharts')">
                        <a-radio-button value="a"><a-icon type="bar-chart" /></a-radio-button>
                        <a-radio-button value="b"><a-icon type="pie-chart" /></a-radio-button>
                    </a-radio-group>
                    <div class="chart-title">用户常住省份</div>
                    <div id="proviencecharts" style="width:85%;height:170px"></div>
                </a-card>
            </a-col>
            <a-col :span="6">
                <a-card class="border-radious-5 tab-plan-row">
                    <a-radio-group :size="$globalSize" class="float-right" default-value="a"  @change="value => changeCharts(value, 'belongingDepartmentcharts')">
                        <a-radio-button value="a"><a-icon type="bar-chart" /></a-radio-button>
                        <a-radio-button value="b"><a-icon type="pie-chart" /></a-radio-button>
                    </a-radio-group>
                    <div class="chart-title">所属服务区部</div>
                    <div id="belongingDepartmentcharts" style="width:85%;height:170px"></div>
                </a-card>
            </a-col>
            <a-col :span="6">
                <a-card class="border-radious-5 tab-plan-row">
                    <a-radio-group :size="$globalSize" class="float-right" default-value="a"  @change="value => changeCharts(value, 'belongingDistrictcharts')">
                        <a-radio-button value="a"><a-icon type="bar-chart" /></a-radio-button>
                        <a-radio-button value="b"><a-icon type="pie-chart" /></a-radio-button>
                    </a-radio-group>
                    <div class="chart-title">所属销售难大区</div>
                    <div id="belongingDistrictcharts" style="width:85%;height:170px"></div>
                </a-card>
            </a-col>
        </a-row>
        <div style="height:10px;"></div>
        <a-row type="flex">
            <a-col :span="6">
                <a-card class="border-radious-5 tab-plan-row">
                    <span class="chart-title">区域权限</span>
                    <a-radio-group :size="$globalSize" class="float-right" default-value="a"  @change="value => changeCharts(value, 'authorityOfDistrictcharts')">
                        <a-radio-button value="a"><a-icon type="bar-chart" /></a-radio-button>
                        <a-radio-button value="b"><a-icon type="pie-chart" /></a-radio-button>
                    </a-radio-group>
                    <div id="authorityOfDistrictcharts" style="width:85%;height:170px"></div>
                </a-card>       
            </a-col>
            <a-col :span="6">
                <a-card class="border-radious-5 tab-plan-row">
                    <a-radio-group :size="$globalSize" class="float-right" default-value="a"  @change="value => changeCharts(value, 'authorityOfChannelscharts')">
                        <a-radio-button value="a"><a-icon type="bar-chart" /></a-radio-button>
                        <a-radio-button value="b"><a-icon type="pie-chart" /></a-radio-button>
                    </a-radio-group>
                    <div class="chart-title">渠道权限</div>
                    <div id="authorityOfChannelscharts" style="width:85%;height:170px"></div>
                </a-card>
            </a-col>
            <a-col :span="6">
                <a-card class="border-radious-5 tab-plan-row">
                    <a-radio-group :size="$globalSize" class="float-right" default-value="a"  @change="value => changeCharts(value, 'authorityOfBrandscharts')">
                        <a-radio-button value="a"><a-icon type="bar-chart" /></a-radio-button>
                        <a-radio-button value="b"><a-icon type="pie-chart" /></a-radio-button>
                    </a-radio-group>
                    <div class="chart-title">品牌权限</div>
                    <div id="authorityOfBrandscharts" style="width:85%;height:170px"></div>
                </a-card>
            </a-col>
            <a-col :span="6">
                <a-card class="border-radious-5 tab-plan-row">
                    <a-radio-group :size="$globalSize" class="float-right" default-value="a"  @change="value => changeCharts(value, 'authorityOfOutletscharts')">
                        <a-radio-button value="a"><a-icon type="bar-chart" /></a-radio-button>
                        <a-radio-button value="b"><a-icon type="pie-chart" /></a-radio-button>
                    </a-radio-group>
                    <div class="chart-title">所属销售难大区</div>
                    <div id="authorityOfOutletscharts" style="width:85%;height:170px"></div>
                </a-card>
            </a-col>
        </a-row>
    </div>
</template>
<script>
import util from "@/utils";
import { histogramChart, horizontalHistogramChart ,pieChart} from "@/utils/myCharts.js"
export default {
    name: 'MemberLabel',
    data() {
        return {
            util,
            childBirthdayData: {
                datax: [ '1','2','3','4','5','6','7','8','9','10','11','12'],
                datay: [23,30,20,20,70,70,10,8,10,1,30,20],
            },
            userSexData: {
                legend: [ "男", "女", "未知"],
                data: {"男": 200,"女": 300,"未知": 100}
            },
            followBrandData: {
                legend: [ "关注", "未关注", "未知"],
                data: {"关注": 300,"未关注": 100,"未知": 10}
            },
            groupIdData: {
                datax: [ '集团1','集团2','集团3','集团4','集团5'],
                datay: [23,30,20,20,70],
            },
            memberGradData: {
                datax: [ 'JNBY','JNBY金卡2','JNBY金卡3','JNBY金卡4','JNBY金卡5','JNBY金卡6'],
                datay: [23,30,20,20,70,10],
            },
            memberTypeData: {
                datax: [ 'JNBY','Less','jnby by JNBY','速写','蓬马','POMME DE TERRE'],
                datay: [23,30,20,20,70,10],
            },
            openIdData: {
                datax: [ 'id1','id2','id3','id4','id5','id6'],
                datay: [23,30,20,20,70,10],
            },
            vipIdData: {
            datax: [ '卡号1','卡号d2','卡号3','卡号4','卡号5','卡号6'],
            datay: [23,30,20,20,70,10], 
            },
            cardPointLeftData: {
                legend: [ "0~1000", "1000~2000", "2000~3000","3000+"],
                data: {"0~1000": 200,"1000~2000": 300,"2000~3000": 100,"3000+": 100}
            },
            cardPointsData: {
                legend: [ "0~1000", "1000~2000", "2000~3000","3000+"],
                data: {"0~1000": 200,"1000~2000": 300,"2000~3000": 100,"3000+": 100}
            },
            cardStatusRankingData: {
                legend: [ "0~20%", "20%~40%", "40%~80%","80%~100%"],
                data: {"0~20%": 200,"20%~40%": 300,"40%~80%": 100,"80%~100%": 100}
            },
            cityData:{
            datax: [ '上海','北京','深圳','杭州','苏州','南京','西安'],
            datay: [83,70,60,50,40,30,20],
            },
            provienceData: {
            datax: [ '上海','北京','广州','浙江','陕西','江苏','湖北'],
            datay: [83,70,60,50,40,30,20],
            },
            belongingDepartmentData: {
            datax: [ '区部1','区部2','区部3','区部4','区部5','区部6','区部7','区部8','区部9','区部10'],
            datay: [100,90,83,70,60,50,40,30,20,10] 
            },
            belongingDistrictData: {
            datax: [ '区域1','区域2','区域3','区域4','区域5','区域6','区域7','区域8','区域9','区域10'],
            datay: [100,90,83,70,60,50,40,30,20,10] 
            },
            authorityOfDistrictData: {
            datax: [ '总部','A-直营','直营','经销','公司','海外经销','线上经销','经销内购'],
            datay: [100,90,83,70,60,50,40,30] 
            },
            authorityOfChannelsData: {
            datax: ['JNBY','Less','jnby by JNBY','速写','蓬马','POMME DE TERRE'],
            datay: [100,90,83,70,60,50] 
            },
            authorityOfBrandsData: {
            datax: ['JNBY','Less','jnby by JNBY','速写','蓬马','POMME DE TERRE'],
            datay: [100,90,83,70,60,50]
            },
            authorityOfOutletsData: {
                legend: [ "奥莱", "非奥莱"],
                data: {"奥莱": 200,"非奥莱": 300 }
            },
            pieChartData: {
                legend: [ '01','02','03','04','05','06'],
                data: [
                        {value: 50, name: '01'},
                        {value: 10, name: '02'},
                        {value: 50, name: '03'},
                        {value: 10, name: '04'},
                        {value: 50, name: '05'},
                        {value: 10, name: '06'},
                    ]
            }
        }
    },
    mounted() {
        this.initVipCharts()
    },
    methods:{
        initVipCharts() {
            histogramChart('childBirthdaycharts',this.childBirthdayData)
            histogramChart('adultBirthdaycharts',this.childBirthdayData)
            horizontalHistogramChart('userSexcharts',this.userSexData)
            horizontalHistogramChart('followBrandcharts',this.followBrandData)
            histogramChart('groupIdcharts',this.groupIdData)
            histogramChart('memberGradecharts',this.memberGradData)
            histogramChart('memberTypecharts',this.memberTypeData)
            histogramChart('openIdcharts',this.openIdData)
            histogramChart('vipIdcharts',this.vipIdData)
            horizontalHistogramChart('cardPointLeftcharts',this.cardPointLeftData)
            horizontalHistogramChart('cardPointscharts',this.cardPointsData)
            horizontalHistogramChart('cardStatusRankingchart',this.cardStatusRankingData)
            histogramChart('citycharts',this.cityData)
            histogramChart('proviencecharts',this.provienceData)
            histogramChart('belongingDepartmentcharts',this.belongingDepartmentData)
            histogramChart('belongingDistrictcharts',this.belongingDistrictData)
            histogramChart('authorityOfDistrictcharts',this.authorityOfDistrictData)
            histogramChart('authorityOfChannelscharts',this.authorityOfChannelsData)
            histogramChart('authorityOfBrandscharts',this.authorityOfBrandsData)
            horizontalHistogramChart('authorityOfOutletscharts',this.authorityOfOutletsData)
        },
        changeCharts(targetValue,targetId) {
            let id = targetId;
            let type = targetValue.target.value;
            if(id === 'childBirthdaycharts') { //小孩生日月
                if(type === 'b') {
                    pieChart(id,this.pieChartData)
                }else {
                    histogramChart(id,this.childBirthdayData)
                }
            }else if(id === 'adultBirthdaycharts') { //大人生日月
                    if(type === 'b') {
                    pieChart(id,this.pieChartData)
                }else {
                    histogramChart(id,this.childBirthdayData)
                }
            }else if(id === 'userSexcharts') { //用户性别
                    if(type === 'b') {
                    pieChart(id,this.pieChartData)
                }else {
                    horizontalHistogramChart(id,this.userSexData)
                }
            }else if(id === 'followBrandcharts') { //是否关注品牌公众号
                if(type === 'b') {
                    pieChart(id,this.pieChartData)
                }else {
                    horizontalHistogramChart(id,this.followBrandData)
                }
            }else {
                if(type === 'b') {
                    pieChart(id,this.pieChartData)
                }
            }  
        },
    }
}
</script>
<style lang="less" scoped>
    .tab-plan-row {
        height: 250px;

        .float-right{
            float: right;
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
