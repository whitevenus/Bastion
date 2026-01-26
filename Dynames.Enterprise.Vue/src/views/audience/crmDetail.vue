<template>
    <div>
        <a-page-header style="width: 105%; margin-left: -20px" title="">
            <template slot="tags">
                <a-breadcrumb>
                    <a-breadcrumb-item href="">
                        <a-icon type="pie-chart" />
                        <span>{{ $t("message.userGroupList.audience") }}</span>
                    </a-breadcrumb-item>
                    <a-breadcrumb-item href="">
                        <a-icon type="usergroup-add" />
                        <span>CRM人群</span>
                    </a-breadcrumb-item>
                </a-breadcrumb>
            </template>
        </a-page-header>
        <div class="page-title">CRM人群</div>
        <a-spin :spinning="spinning">
            <a-card style="margin-top: 30px">
                <div style="font-size: 20px;
  font-weight: 600;
  margin-left: 10px;
  color: rgba(0, 0, 0, .85);">{{ title }}</div>
                <a-table :columns="columns" :dataSource="data" :pagination="false">
                    <template slot="memberId" slot-scope="text">
                        <span style="color: var(--main-color);cursor:pointer">{{ text }}</span>
                    </template>
                </a-table>
            </a-card>
        </a-spin>
    </div>
</template>


<script>
export default {
    data() {
        return {
            columns: [
                {
                    title: '会员ID',
                    dataIndex: 'memberId',
                    scopedSlots: { customRender: 'memberId' },
                },
                {
                    title: '手机号',
                    dataIndex: 'phone',
                },
            ],
            data: this.generateMockData(),
            title: '',
            spinning: false,
        };
    },
    mounted() {
        this.title = this.$route.params.group_name
    },
    methods: {
        generateMockData() {
            this.spinning = true;
            const data = [];
            const usedPhones = new Set();
            // 常见有效的手机号段
            const validPrefixes = ['130', '131', '132', '133', '134', '135', '136', '137', '138', '139', 
                                  '150', '151', '152', '153', '155', '156', '157', '158', '159',
                                  '180', '181', '182', '183', '184', '185', '186', '187', '188', '189'];

            for (let i = 0; i < 30; i++) {
                let phone;
                do {
                    // 随机选择有效号段
                    const prefix = validPrefixes[Math.floor(Math.random() * validPrefixes.length)];
                    // 生成后8位随机数
                    const suffix = Math.floor(Math.random() * 90000000 + 10000000).toString();
                    phone = prefix + suffix;
                    // 将手机号中间四位替换为*
                    phone = phone.substring(0, 3) + '****' + phone.substring(7);
                } while (usedPhones.has(phone));

                usedPhones.add(phone);

                data.push({
                    key: i,
                    memberId: Math.floor(Math.random() * 9000000 + 1000000).toString(),
                    phone,
                });
            }
            setTimeout(() => {
                this.spinning = false;
            }, 1000)
            return data;
        },
    },
};
</script>