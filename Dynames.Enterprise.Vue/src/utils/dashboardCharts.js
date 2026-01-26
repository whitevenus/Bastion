// 效果看板图表 Dynames2.2.0
import echarts from "echarts";
import util from "@/utils.js";

/**
 * AreaLineChart
 * @param {*} id
 * @param {*颜色类型判断} colorType
 * @param {*数据} result
 * @param {*} interval  默认为0，当x轴超出此数量时隔天显示.
 */
const AreaLineChart = (id, colorType, result, interval = 0) => {
    let AreaColor = colorType === 'type1' ? ["rgba(255, 147, 100, 0)", '#FF9364'] : ["rgba(254, 189, 56, 0)", '#FEBD38'];
    let xDataNew = [];
    let data = [];
    let xData = [];
    result.length && result.forEach(element => {
        data.push(element.value)
        xData.push(element.name)
        xDataNew.push(element.name.slice(5))
    });
    let myChart = echarts.init(document.getElementById(id))
    let option = {
        grid: {
            left: '2%',
            right: '5%',
            top: '10%',
            bottom: '5%',
            containLabel: true
        },
        legend: {
            show: false,
        },
        tooltip: {
            trigger: 'axis',
            axisPointer: {
                type: 'line',
            },
            formatter: function(params) {
                return xData[params[0].dataIndex] + '<br/>' + params[0].marker + util.showThousandNumber(params[0].data)
            },
        },
        xAxis: {
            type: 'category',
            boundaryGap: false, //顶头显示
            axisLine: {
                show: false,
            },
            axisTick: {
                show: false,
            },
            splitLine: {
                show: false,
            },
            axisLabel: {
                fontSize: 12,
                interval: interval ? xData.length > interval ? 1 : 0 : interval,
                color: 'rgba(0, 0, 0, 0.90)'
            },
            data: xDataNew,
        },
        yAxis: {
            name: '',
            type: 'value',
            axisLine: {
                show: false,
            },
            splitLine: {
                show: false,
            },
            axisTick: {
                show: false,
            },
            axisLabel: {
                show: true,
                fontSize: 12,
                color: 'rgba(0, 0, 0, 0.40)',
                formatter: function (v) {
                    if (v >= 1000000) {
                        return util.showThousandNumber(v / 1000000) + 'M'
                    } else if (v >= 1000) {
                        return util.showThousandNumber(v / 1000) + 'K'
                    } else {
                        return v
                    }
                }
            },
            boundaryGap: false,
        },
        series: [{
            name: '',
            type: 'line',
            smooth: false,
            itemStyle: {
                normal: {
                    color: AreaColor[1],
                    areaStyle: {
                        opacity: 1,
                        color: new echarts.graphic.LinearGradient(0, 1, 0, 0, [
                            {offset: 0.1, color: AreaColor[0]},
                            {offset: 1, color: AreaColor[1]},
                        ]),
                    },
                },
            },
            data,
        },],
    }
    myChart.setOption(option, true);
    myChart.resize();
    window.addEventListener('resize', function () {
        myChart.resize()
    })
}

/**
 * AreaSmoothLineChart
 * @param {*} id
 * @param {*颜色类型判断} colorType
 * @param {*数据} result
 */
const AreaSmoothLineChart = (id, colorType, result,interval = 0) => {
    let AreaColor = []
    if (colorType === 'type1') {
        AreaColor = ["rgba(239, 140, 58, 0)", 'rgba(239, 140, 58, 0.30)', 'rgba(254, 189, 56, 1)']
    } else {
        AreaColor = ["rgba(254, 189, 56, 0)", 'rgba(254, 189, 0.30)', 'rgba(254, 189, 56, 1)']
    }
    let data = [];
    let xData = [];
    let xDataNew = [];
    if (result.length > 0) {
        result.forEach(element => {
            data.push(element.value)
            xData.push(element.name)
            xDataNew.push(element.name.slice(5))
        });
    }
    let myChart = echarts.init(document.getElementById(id))
    let option = {
        grid: {
            left: '2%',
            right: '7%',
            top: '10%',
            bottom: '5%',
            containLabel: true
        },
        legend: {
            show: false,
        },
        tooltip: {
            trigger: 'axis',
            axisPointer: {
                type: 'line',
            },
            formatter: function(params) {
                return xData[params[0].dataIndex] + '<br/>' + params[0].marker + util.showThousandNumber(params[0].data)
            },
        },
        xAxis: {
            type: 'category',
            boundaryGap: false, //顶头显示
            axisLine: {
                show: false,
            },
            axisTick: {
                show: false,
            },
            splitLine: {
                show: false,
            },
            axisLabel: {
                fontSize: 12,
                interval: interval ? xDataNew.length > interval ? 1 : 0 : interval,
                color: 'rgba(0, 0, 0, 0.90)'
            },
            data: xDataNew,
        },
        yAxis: {
            name: '',
            type: 'value',
            axisLine: {
                show: false,
            },
            splitLine: {
                show: false,
                lineStyle: {
                    color: '#E7E7E7'
                }
            },
            axisTick: {
                show: false,
            },
            axisLabel: {
                show: true,
                fontSize: 12,
                color: 'rgba(0, 0, 0, 0.40)',
                formatter: function (v) {
                    if (v >= 1000000) {
                        return util.showThousandNumber(v / 1000000) + 'M'
                    } else if (v >= 1000) {
                        return util.showThousandNumber(v / 1000) + 'K'
                    } else {
                        return v
                    }
                }
            },
            boundaryGap: false,
        },
        series: [{
            name: '',
            type: 'line',
            smooth: true,
            itemStyle: {
                normal: {
                    color: AreaColor[2],
                    areaStyle: {
                        opacity: 1,
                        color: new echarts.graphic.LinearGradient(0, 1, 0, 0, [
                            {offset: 0.1, color: AreaColor[0]},
                            {offset: 1, color: AreaColor[1]},
                        ]),
                    },
                },
            },
            data,
        },],
    }
    myChart.setOption(option, true);
    myChart.resize();
    window.addEventListener('resize', function () {
        myChart.resize()
    })
}

/**
 * AreaSmoothChart
 * @param {*} id
 * @param {*颜色类型判断} colorType
 * @param {*数据} result
 */
const AreaSmoothChart = (id, colorType, result) => {
    let AreaColor = []
    if (colorType === 'orange') {
        AreaColor = ["rgba(239, 140, 58, 0)", 'rgba(239, 140, 58, 0.30)', '#EF8C3A']
    } else if (colorType === 'yellow') {
        AreaColor = ["rgba(254, 189, 56, 0)", 'rgba(254, 189, 56, 0.30)', '#FEBD38']
    } else if (colorType === 'blue') {
        AreaColor = ["rgba(79, 186, 240, 0)", 'rgba(79, 186, 240, 0.30)', '#4FBAF0']
    } else {
        AreaColor = ["rgba(176, 159, 255, 0)", 'rgba(176, 159, 255, 0.30)', '#B09FFF']
    }
    let data = [];
    let xData = [];
    if (result.length > 0) {
        result.forEach(element => {
            data.push(element.value)
            xData.push(element.name)
        })
    }
    let myChart = echarts.init(document.getElementById(id))
    let option = {
        grid: {
            left: '0',
            right: '0',
            top: '5%',
            bottom: '0',
        },
        legend: {
            show: false,
        },
        tooltip: {
            trigger: 'axis',
            axisPointer: {
                type: 'line',
            },
        },
        xAxis: {
            type: 'category',
            boundaryGap: false, //顶头显示
            axisLine: {
                show: false,
            },
            axisTick: {
                show: false,
            },
            splitLine: {
                show: false,
            },
            axisLabel: {
                show: false,
            },
            data: xData,
        },
        yAxis: {
            name: '',
            type: 'value',
            axisLine: {
                show: false,
            },
            splitLine: {
                show: false,
            },
            axisTick: {
                show: false,
            },
            axisLabel: {
                show: false
            },
            boundaryGap: false,
        },
        series: [{
            name: '',
            type: 'line',
            smooth: true,
            itemStyle: {
                normal: {
                    color: AreaColor[2],
                    areaStyle: {
                        opacity: 1,
                        color: new echarts.graphic.LinearGradient(0, 1, 0, 0, [
                            {offset: 0.1, color: AreaColor[0]},
                            {offset: 1, color: AreaColor[1]},
                        ]),
                    }
                },
            },
            data,
        },],
    }
    myChart.setOption(option, true);
    myChart.resize();
    window.addEventListener('resize', function () {
        myChart.resize()
    })
}

/**
 * PieChart 饼图
 * @param {*} id
 * @param {*显示的data} showData
 * @param {*} fn  处理showData的方法
 * @param {*} total 显示的数据总数，如果不传则按传入数据自动计算
 * @param {*} title 显示的标题，如果不传则按传入数据自动计算
 */
const PieChart = (id, showData, fn = undefined, total = undefined, title) => {
    let sum = showData[0].value;

    for (let i = 0; i < showData.length; i++) {
        let item = showData[i];
        sum = sum + item['value'];
    }

    fn instanceof Function && (showData = fn(showData))
    total && (sum = total)

    let myChart = echarts.init(document.getElementById(id))
    let option = {
        // color: ["#FD6434", "#4FBAF0", "#FFD572"],
        color: [
            {
                type: 'linear',
                x: 0,
                y: 0,
                x2: 0,
                y2: 1,
                colorStops: [
                    {offset: 0, color: '#EF8C3A'},
                    {offset: 1, color: '#FD6434'}
                ],
            },
            {
                type: 'linear',
                x: 0,
                y: 0,
                x2: 0,
                y2: 1,
                colorStops: [
                    {offset: 0, color: '#7AD3FF'},
                    {offset: 1, color: '#4FBAF0'}
                ],
            },
            {
                type: 'linear',
                x: 0,
                y: 0,
                x2: 0,
                y2: 1,
                colorStops: [
                    {offset: 0, color: '#FEBD38'},
                    {offset: 1, color: '#FFD572'}
                ],
            },
        ],

        tooltip: {
            show: true,
            trigger: 'item',
            formatter: "{b}: {c} ({d}%)"
        },
        title: {
            zlevel: 0,
            text: title || '策略数量共',
            subtext: sum + '条',
            top: '28%',
            left: '48%',
            textAlign: 'center',
            itemGap: 16,
            textStyle: {
                color: 'rgba(0, 0, 0, 0.50)',
                fontSize: 14
            },
            subtextStyle: {
                fontSize: 22,
                color: '#000',
                fontWeight: 'bold'
            },
        },
        grid: {
            top: 20,
            // bottom: 150,
            // left: 0,
            // right: '10%'
        },
        legend: {
            show: false,
            top: 'bottom',
            type: 'scroll',
            orient: 'horizontal',
            align: 'left',
            icon: "circle",
            itemWidth: 10,
            itemHeight: 10,
            itemGap: 30,
            // textStyle: {
            //     color: "#fff",
            //     fontSize: 16
            // },
            formatter: (name) => {
                let thisItem;
                for (let i = 0; i < showData.length; i++) {
                    if (showData[i].name === name) {
                        thisItem = showData[i];
                    }
                }
                return (
                    // {name|' + item.name + '} "{name|" + name + "}  \n {percent|"
                    "{name|" + name + "} " + "\n" + "{name|" + thisItem.value + '条' + "} " + "{percent|" + ((thisItem.value /
                        sum) * 100).toFixed(0) + "%}"
                );
            },
            textStyle: {
                color: "#beceff",
                rich: {
                    name: {
                        color: '#E6EFFF',
                        fontSize: 16,
                        lineHeight: 20
                    },
                    percent: {
                        color: '#E6EFFF',
                        fontSize: 16,
                        lineHeight: 20
                    }
                }
            },
        },
        series: [
            // 主要展示层的
            {
                name: '',
                radius: ['55%', '72%'],
                center: ['50%', '40%'],
                type: 'pie',
                hoverOffset: 0,
                // itemStyle: {
                //     borderRadius: 6,
                //     borderColor: '#fff',
                //     borderWidth: 3
                // },
                label: {
                    show: false,
                    color: '#eeeeee',
                    fontSize: 14
                },
                labelLine: {
                    normal: {
                        show: false,
                        lineStyle: {
                            color: '#d3d3d3'
                        },
                        align: 'right'
                    },
                    color: "#000",
                    emphasis: {
                        show: false
                    }
                },
                data: showData
            }
        ]
    }
    myChart.setOption(option, true);
    myChart.resize();
    window.addEventListener('resize', function () {
        myChart.resize()
    })
}

/**
 * HorizontalHistogramChart
 * @param {*} id
 * @param {*data} category
 */
const HorizontalHistogramChart = (id, category) => {
    let total = 0;
    let datas = [];
    if (category.length > 0) {
        category.forEach(item => {
            datas.push(item.value);
            total += item.value;
        });
    }

    const ydata = category.map((v) => v.name);
    let myChart = echarts.init(document.getElementById(id))
    let option = {
        grid: {
            left: '8%',
            top: '1%',
            right: '8%',
            bottom: '12%',
        },
        xAxis: {
            splitLine: {
                show: false,
            },
            axisLine: {
                show: false,
            },
            axisLabel: {
                show: false,
            },
            axisTick: {
                show: false,
            },
        },
        yAxis: [
            {
                type: 'category',
                inverse: true,
                data: ydata,
                axisLine: {
                    show: false,
                },
                axisTick: {
                    show: false,
                },
                axisLabel: {
                    show: true,
                    textStyle: {
                        verticalAlign: 'bottom',
                        color: 'rgba(0, 0, 0, 0.90)',
                        fontSize: 14,
                        align: 'left',
                        padding: [0, 0, 24, 0],
                    },
                    formatter: (name, index) => {
                        const id = index + 1;
                        return `{icon${id}|} ${name}`
                    },
                    rich: {
                        icon1: {
                            width: 12,
                            height: 12,
                            borderRadius: 12,
                            align: 'center',
                            backgroundColor: '#FD6434'
                        },
                        icon2: {
                            width: 12,
                            height: 12,
                            borderRadius: 12,
                            align: 'center',
                            backgroundColor: '#4FBAF0'
                        },
                        icon3: {
                            width: 12,
                            height: 12,
                            borderRadius: 12,
                            align: 'center',
                            backgroundColor: '#FEBD38'
                        }
                    }
                },
                offset: 0,
            },
        ],
        series: [
            {
                // 内
                type: 'bar',
                barWidth: 20,
                barCateGoryGap: 20,
                itemStyle: {
                    normal: {
                        barBorderRadius: 10,
                        color: function (params) {
                            let color;
                            if (params.dataIndex == 0) {
                                color = {
                                    type: 'linear',
                                    x: 0,
                                    y: 0,
                                    x2: 1,
                                    y2: 0,
                                    colorStops: [
                                        {offset: 0, color: '#FD6434'},
                                        {offset: 1, color: '#EF8C3A'},
                                    ],
                                };
                            } else if (params.dataIndex == 1) {
                                color = {
                                    type: 'linear',
                                    x: 0,
                                    y: 0,
                                    x2: 1,
                                    y2: 0,
                                    colorStops: [
                                        {offset: 0, color: '#4FBAF0'},
                                        {offset: 1, color: '#7AD3FF'},
                                    ]
                                };
                            } else if (params.dataIndex == 2) {
                                color = {
                                    type: 'linear',
                                    x: 0,
                                    y: 0,
                                    x2: 1,
                                    y2: 0,
                                    colorStops: [
                                        {offset: 0, color: '#FFD572'},
                                        {offset: 1, color: '#FEBD38'},
                                    ]
                                };
                            } else {
                                color = {
                                    type: 'linear',
                                    x: 0,
                                    y: 0,
                                    x2: 1,
                                    y2: 0,
                                    colorStops: [
                                        {offset: 0, color: '#299CD4'},
                                        {offset: 1, color: '#299CD4'},
                                    ]
                                };
                            }
                            return color;
                        },
                    },
                },
                data: category,
                z: 2,
                animationEasing: 'elasticOut',
            },
            {
                // 外边框
                type: 'pictorialBar',
                symbol: 'rect',
                symbolBoundingData: total,
                itemStyle: {
                    barBorderRadius: 10,
                    normal: {
                        color: 'none',
                    }
                },
                label: {
                    normal: {
                        // padding: [0,10,0,-28],
                        padding: [0, 10, 0, 10],
                        formatter: (params) => {
                            // var text ='{d| '  + params.data + '}{f|   ' + (params.data / total) * 100 + '%}';
                            return params.data;
                        },
                        position: 'right',
                        distance: 1, // 向右偏移位置
                        show: true,
                        textStyle: {
                            color: 'rgba(0, 0, 0, 0.90)',
                            fontSize: 12
                        },
                    },
                },
                data: datas,
                z: 0,
            },
            {
                name: '外框',
                type: 'bar',
                barCateGoryGap: 20,
                silent: true,
                barGap: '-100%',
                data: [total, total, total],
                barWidth: 20,
                itemStyle: {
                    normal: {
                        color: '#F3F3F3',
                        barBorderColor: '#F3F3F3',
                        barBorderWidth: 0.1,
                        barBorderRadius: 10,
                        label: {
                            show: false,
                            position: 'top',
                        }
                    }
                },
                z: 0,
            }
        ],
    }
    myChart.setOption(option, true);
    myChart.resize();
    window.addEventListener('resize', function () {
        myChart.resize()
    })
}

export {
    AreaLineChart,
    AreaSmoothLineChart,
    AreaSmoothChart,
    PieChart,
    HorizontalHistogramChart
}