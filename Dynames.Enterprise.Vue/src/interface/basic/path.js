const addUserGroup = {
    tagFilters: '/dynames/v1/label/getLabelFilterOptions',
    loadPopulationSize: '/dynames/v1/segment/getSegmentPackageCount',
    addUserGroup: '/dynames/v1/segment/createSegmentPackage',
    getUserRole: '/api/v2/userGroup/getUserRole',
    getDisabledTags: '/api/v2/userGroup/getDisabledTags',
    shareUserGroup: '/api/v2/userGroup/shareUserGroup',
    getDimTagValue: '/dynames/v1/segment/getDimTagValue',

};
const editItemUserGroup = {
    updateSubUserGroup:'/api/v2/userGroup/updateSubUserGroup',
    delSubPopulation:'/api/v2/userGroup/delSubPopulation',
    copyItemUserGroup:'/api/v2/userGroup/copyCombineUserGroup',

};
const reportLog = {
    getTodayPushRecord:'/api/task/record/getTodayPushRecord',
    getNextdayPushRecord:'/api/task/record/getNextdayPushRecord',
    getGroupJobAction:'/api/job/today/getGroupJobAction',
    getTodayPushRecordStrategy: '/api/task/record/getTodayPushRecordStrategy',
    getNextdayPushRecordStrategy: '/api/task/record/getNextdayPushRecordStrategy'

}

// 数据分析=>用户画像
const userProfile = {
    getUserProfile: '/api/userProfile/getUserProfile',
    getUserIdList: '/api/userProfile/getUserIdList',
    // getUserProfileBuyTab: '/api/userProfile/getUserProfileBuyTab',
}

const userGroupList = {
    userGroupList: '/dynames/v1/segment/getSegmentPackageList',
    userGroupListOption: '/dynames/v1/segment/getSegmentPackageOptionList',
    getGroupType: '/api/v2/userGroup/getGroupType',
    exportUserGroup: '/api/v2/userGroup/exportUserGroup',
    delPopulation: '/dynames/v1/segment/delSegmentPackage',
    disableUserGroup: '/dynames/v1/segment/disableSegmentPackage',
    // randomUserGroup: '/api/userGroup/randomUserGroup',
    // authorityButton: '/api/v2/userGroup/authorityButton',
    // batchDisable: '/api/userGroup/batchDisable',
    sync3party: '/dynames/v1/segment/sync3party',

    systemManagementButton: '/api/userManagement/queryMenuTab',
    uploadGroupApi:'/api/v2/userGroup/uploadGroup',
    uploadUserGroup:'/dynames/v1/segment/uploadSegmentPackage',
    checkPeopleApi:'/dynames/v1/segment/checkPeople',
    userGroupItemList: '/api/v2/userGroup/userGroupItemList',
    copyAudience: '/dynames/v1/segment/CopySegment',
    exportSegments: '/dynames/v1/segment/exportSegments',
    getSegmentTree: '/dynames/v1/segment/getSegmentTree'
}

const tagsOverview = {
    getTagMapTree: '/api/tag/queryOverviewTags',
}

// 其他设置 => 日志事件
const logEvent = {
    getLogDataApi: '/api/setting/logEvent/getLogData',
    getLogType: '/api/setting/logEvent/getLogType',
}

const tagManagement = {
    queryTagLevel: '/api/tag/queryTagLevel',
    updTag: '/dynames/v1/label/updLabel',
    getFavorTag: '/api/tag/getFavorTag',
    updFavorTag: '/api/tag/updFavorTag',
    batchUpdTag: '/api/tag/batchUpdTag',
    // getTagTreeMenu: '/api/tag/getTagTreeMenu',
    getTagsByLevel: '/dynames/v1/label/getLabelListByLevel',
    queryRoleTags: '/api/tag/queryRoleTags',
    getFitlerMyTagTree: '/dynames/v1/label/getLabelTreeOptions',
    getChartByDim: '/api/tag/getChartByDim',
    searchTagVal: '/dynames/v1/segment/searchTagVal',
    getTagsByName: '/dynames/v1/label/searchLabelValue',
    createLabel: '/dynames/v1/label/CreateLabel',
    updateLabel: '/dynames/v1/label/UpdateLabel',
    importLabels: '/dynames/v1/label/ImportLabels',
    createRuleLabel: '/dynames/v1/label/CreateRuleLabel',
    updateRuleLabel: '/dynames/v1/label/UpdateRuleLabel',
    CopyRuleLabel: '/dynames/v1/label/CopyRuleLabel',
    downloadImportTemplate: '/dynames/v1/label/DownloadImportTemplate'
}
const userList = {
    addUser: '/dynames/v1/user/createUser',
    disableUser: '/dynames/v1/user/disableUser',
    updUser: '/dynames/v1/user/updUser',
    queryAllUser: '/dynames/v1/user/getAllUserList',
    queryRoles: '/dynames/v1/role/getRoleSelectOption',
    getUser: '/api/userManagement/getUser',
    updPwd: "/dynames/v1/user/updatePassword",
    updTimezone: "/dynames/v1/tenant/updateTimeZone",
}
//角色管理
const roleManagement = {
    getRoleApi:'/dynames/v1/role/getAllRoleList',
    getRoleById:'/dynames/v1/role/getRoleById',
    getResourcesOption: '/dynames/v1/resource/getResourcesOption',
    getButtonsOption: '/dynames/v1/resource/getButtonsOption',

    delRoleApi:'/dynames/v1/role/delRole',
    addRoleApi:'/dynames/v1/role/createRole',
    editRoleApi:'/dynames/v1/role/updRole',
    getRoleSelectOption: '/api/role/getRoleSelectOption',
    getOpHis: '/api/role/getOpHis',
    getConfigType: '/api/userManagement/getConfigType',
    getConfigInfo: '/api/userManagement/getConfigInfo',
    addConfig: '/api/userManagement/addConfig',
}

const tagAuthorityManagement = {
    getAllUserTagAuthority: '/api/tag/getAllUserTag',
    getTreeOptions: '/api/tag/getTreeOptions',
    getSubmitRecordList:'/dynames/v1/label/GetLabelDimensionRecord',
    updTagAuthorityByUserId: '/api/tagAuthority/updTagAuthorityByUserId',
    applyTagAuthority: '/api/tag/applyTag',
    getApplyLogs: '/api/tagAuthority/getApplyLogs',
    getRoleSelectOption: '/api/tagAuthority/getRoleSelectOption',
    getBrandOptions: '/api/tagAuthority/getBrandChannels',
    getTagsByChannel: '/api/tagAuthority/getTagsByChannel',
    getApplyRecord: '/api/tagAuthority/getApplyRecord',
    enableDisableTagAuthority:'/api/tag/enableDisableTag',
    addTagAuthority:'/api/tag/addNewTag',
    getCheckedTreeOptions: '/api/tag/getCheckedTreeOptions',
}


const menuButtonManagement = {
    queryUserList: '/api/button/queryUserList',
    applyButtonAuthority: '/api/button/applyButtonAuthority',
    applyButton: '/api/button/applyButton',
}

const login = {
    // loginApi:'https://sso.jnby.com:8443/cas/login?service=http://127.0.0.1:9090/api/userManagement/login'
    isLoginAnother:'/dynames/v1/authority/validateToken',
    loginApi:'/dynames/v1/authority/login',
    demoLogin:'/dynames/v1/demoLogin',
    singleSignOn:'/dynames/v1/authority/msSsoLogin',
    updUserStyle:'/api/userManagement/updUserStyle',
    getMenu:'/dynames/v1/resource/getUserMenu',
    loginOutApi:'/api/userManagement/loginOut'
}

// 系统设置=>系统管理=>资源菜单
const sourceMenuManagement = {
    getAllMenu: '/api/menu/getAllMenu',
    updMenu: '/api/menu/updMenu'
}

// 数据分析 => 人群看板
const userAnalysis = {
    getOption: '/api/userGroupAnalysis/getOption',// 下拉人群列表
    queryCharsById: '/api/userGroupAnalysis/queryCharsById',// group_id=人群id;tab=区分哪个板块的数据 get方法
}
// 其他设置 => AIP设置
const ChannelApply = {
    getAppList: '/api/app/getAppList',
    createApp: '/api/app/createApp',
    getAppIdAndKey: '/api/app/getAppIdAndKey',
    updApp: '/api/app/updApp',
    updChannel: '/api/app/updChannel',
    enableDisableApp: '/api/app/enableDisableApp',
    getApiExample:'/api/app/getApiExample',
    getApiChannel:'/api/app/getApiChannel',
    getAllApiChannel:'/api/app/getAllApiChannel',
    getApiPercent:'/api/app/getApiPercent',
}

const homeSetting = {
    getHomeSettingUserGroup: '/api/systemManage/getHomeSettingUserGroup',
    updateGroupUser: '/api/systemManage/updateGroupUser',
    getUserGroupNow: '/api/systemManage/getUserGroupNow'
}

//数据分析 => 大盘看板
const homeAnalysis = {
    getCharts: '/api/index/getCharts', //大盘看板
    getSelectOpts: '/api/index/getSelectOpts', //大盘看板下拉选项
    getDataFreshTime: '/api/index/getDataFreshTime',
}
const areaAuthorityManagement={
    getAreaTree:'/api/areaAuthority/getAreaTree',
    applyAreaAuthority:'/api/areaAuthority/applyAreaAuthority',
    getRoleAreaAuthority:'/api/areaAuthority/getRoleAreaAuthority',
}
// 运营看板
const operationAnalysis = {
    getOpNewUserCharts: '/api/operationAnalysis/getOpNewUserCharts',
    getOpRepeatByCharts: '/api/operationAnalysis/getOpRepeatByCharts',
}

const launchStrategy = {
    getStrategyList: '/dynames/v1/strategy/getStrategyList',
    saveStrategy: '/api/strategy/saveStrategy',
    getStrategyTypeTree: '/dynames/v1/strategy/getStrategyTypeTree',
    getStrategyParentType: '/api/strategy/getStrategyParentType',
    getStrategyType: '/api/strategy/getStrategyType',
    addStrategyType: '/api/strategy/addStrategyType',
    getStrategyConfigList: '/api/strategy/getStrategyConfigList',
    getGlobalConfig: '/api/strategy/getGlobalConfig',
    delStrategyById: '/api/strategy/stopStrategyById',
    delStrategyActionById: '/dynames/v1/strategy/delStrategyActionById',
    deleteStrategyById:'/api/strategy/deleteStrategyById',// 删除策略
    saveStrategyConfig: '/api/strategy/saveStrategyConfig',
    saveStrategyAction: '/dynames/v1/strategy/createStrategyAction',
    saveGlobalStrategyConfig: '/api/strategy/saveGlobalStrategyConfig',
    searchStrategyJoinConfigList: '/api/strategy/searchStrategyJoinConfigList',
    // checkModifyDeadline: '/api/strategy/checkModifyDeadline', //操作权限
    changeOrderApi: '/api/strategy/changeOrder', //操作权限
    // checkPriorityModifyStatus: '/api/strategy/checkPriorityModifyStatus',
    saveStrategyOrderList: '/api/strategy/saveStrategyOrderList',
    export4Excel: '/api/strategy/export4Excel',
    recoveryStrategy: '/api/strategy/recoveryStrategy', // 恢复策略的
    delStrategyBack: '/api/strategy/delStrategyBack', // 徹底刪除接口
    rankStrategyPriority: '/api/strategy/rankStrategyPriority',// 优先级排序
    getDistGroupList:'/api/strategy/getDistGroup2',// 策略重排下拉选项
    getStrategyAction: '/dynames/v1/strategy/getAllStrategyActionList', // 策略行为查询
    createStrategy: '/dynames/v1/strategy/createStrategy', //策略新增（智能优惠券）
    updStrategy: '/dynames/v1/strategy/updStrategy', //策略新增（智能优惠券）
    delStrategyById: '/dynames/v1/strategy/delStrategyById', //策略新增（智能优惠券）
    getSupplier: '',
    getEmail: '',
    CopyStrategyStrategy: '/dynames/v1/strategy/CopyStrategy',
    getSmartSmsStrategyList: '/dynames/v1/strategy/getAllStrategyNamesAndIds',
    uploadStrategyExcel: '/dynames/v1/strategy/importSmartSmsStrategyFromExcel',
    createSmartSmsStrategy: '/dynames/v1/strategy/createSmartSmsStrategy',
    exportStrategyList: '/dynames/v1/strategy/exportStrategies',
    uploadStrategyList: '/dynames/v1/strategy/importStrategies',
    downloadImportTemplate: '/dynames/v1/strategy/downloadImportTemplate',
}
const ContentListService = {
    getEmailTemplateOptions:'/dynames/v1/content/getEmailTemplateOptions',
    getCouponOptions:'/dynames/v1/content/getCouponOptions',
    getCouponOptionTypes:'/dynames/v1/content/getCouponOptionTypes',
    getSsbTemplateOptions:'/dynames/v1/content/getWechatTemplateOptions',
    getOfficialAccountTemplateOptions: '/dynames/v1/content/template',
    getContentList:'/dynames/v1/content/getContentList',
    getAllContentList:'/dynames/v1/content/getContentOptionList',
    addContent:'/dynames/v1/content/createContent',
    addEmailContent:'/dynames/v1/content/createEmailContent',
    delContent:'/dynames/v1/content/delContent',
    updContent:'/dynames/v1/content/updContent',
    updEmailContent:'/dynames/v1/content/updContent',
    getContentById:'/dynames/v1/content/getContentById',
    updWecomMedia:'/dynames/v1/content/updWecomMedia',

    // getSmsSignList:'/api/content/getSmsSignList',
    submitReview:'/api/content/submitReview',
    submitReviews:'/api/content/submitReviews',
    getMiniProgList:'/api/content/getMiniProgList',
    contentIsUse:'/api/content/isUse',
    // getList:'/api/content/getList',

    getContentDictList: '/api/content/getContentDictList',
    saveContentDict: '/api/content/saveContentDict',
    //getSMSList: '/dynames/v1/content/getContentOptionList',
    getWeComSender: '/api/strategy/getWeComSender',
    getExpandContentList: '/api/content/getExpandContentList',
    // tag
    getContentTagList: '/api/content/getContentTagDTO',
    getContentTagByPid: '/api/content/getContentTagByPid',
    addContentTag: '/api/content/addContentTag',
    updateContentTag: '/api/content/updateContentTag',
    deleteContentTag: '/api/content/deleteContentTag',
}

// 运营看板
const coupon = {
    getCouponList: '/dynames/v1/coupon/getCouponList',
    getCouponOpt: '/dynames/v1/coupon/getCouponOptionList',
    createCoupon: '/dynames/v1/coupon/createCoupon',
    updateCoupon: '/dynames/v1/coupon/updateCoupon',
    updateCouponStatus: '/dynames/v1/coupon/toggleCouponStatus',
}
const wecom = {
    getWecomMediaList: '/dynames/v1/content/getWecomMediaList',
    getWecomMediaOptions: '/dynames/v1/content/getWecomMediaOptions',
    deleteWecomMedia: '/dynames/v1/content/deleteWecomMedia',
    addWecomMedia: '/dynames/v1/content/addWecomMedia',
}
const  strategyGroupJob = {
    // getGroupJob :'/api/job/getGroupJob',
    pushResult :'/api/job/pushResult',
    resetPushResult :'/api/job/resetPushResult',
    updateTagDataVersion :'/api/strategy/updateTagDataVersion',
    getGroupJobByDate: '/api/job/getGroupJobByDate',
    getGroupJobDateByDate: ' /api/job/getGroupJobDateByDate',
    setAutoPushResultTime: '/api/job/setAutoPushResultTime',
    runFilter: '/api/job/runFilter',
    runSqlAlgo: '/api/job/runSqlAlgo',
    runSyncStrategy2Hive: '/api/job/runSyncStrategy2Hive',
    setAutoRawDataTime: '/api/job/setAutoRawDataTime',
    getDayPushIndex: '/api/job/getDayPushIndex',
    getGroupJobMonthStatus: '/api/job/getGroupJobMonthStatus',
    getMonthPushIndex: '/api/job/getMonthPushIndex',
    getTodayPushRecordInfo: '/api/task/record/getTodayPushRecordInfo',
    getNextdayPushRecordInfo: '/api/task/record/getNextdayPushRecordInfo'
}

const ruleManagement = {
    getFilterRuleList: '/api/rule/getFilterRuleList',
    saveFilterRuleDefaultConfig: '/api/rule/saveFilterRuleDefaultConfig',
    getFilterRuleDefaultConfigSelected: '/api/rule/getFilterRuleGroup',
    addFilterRule: '/api/rule/addFilterRule',
    updFilterRule: '/api/rule/updFilterRule',
    delFilterRule: '/api/rule/delFilterRule',
    // getFilterRuleGroupList: '/api/rule/getFilterRuleGroupList',
    addFilterRuleGroup: '/api/rule/addFilterRuleGroup',
    updFilterRuleGroup: '/api/rule/updFilterRuleGroup',
    delFilterRuleGroupById: '/api/rule/delFilterRuleGroupById',
}

const addUserGroupV2 = {
    loadPopulationSize:'/dynames/v1/segment/getSegmentPackageCount',
    addUserGroup: '/dynames/v1/segment/createSegmentPackage',
    addCombineUserGroup: '/api/v2/userGroup/addCombineUserGroup',
    randomNumber: '/api/v2/userGroup/randomNumber',
}

// 自定义人群
const customGroupV2 = {
    addCustomGroup: '/api/v2/userGroup/addCustomGroup', // 保存人群接口 post
    loadCustomSize: '/api/v2/userGroup/loadCustomSize', // 查询人群数量接口 get
    // queryUserGroupInfo: '/api/v2/userGroup/queryUserGroupInfo', // 查询人群信息 get
}

const resultApi = {
    getOption:'/api/resDash/analData/getOptions',
    getOptionsByLevel: '/api/resDash/analData/getOptionsByLevel',
    getAnal:'/api/resDash/analData/getAnalData',
    getAnalDatasCompare:'/api/resDash/analData/getAnalDatasCompare'
}

// BI
const resultDashboard = {
    getCityMapping: '/api/charts/getCityMapping',
    getChannelMapping: '/api/charts/getChannelMapping',
    getCustomers: '/api/charts/getCustomers',
    get4Charts: '/api/charts/get4Charts',
    getRCharts: '/api/charts/getRCharts',
    getStrategyType: '/api/charts/getStrategyType',
    getCouponType: '/api/charts/getCouponType',
    getStratDetailTab: '/api/charts/getStratDetailTab',
    getStrategyDailyCharts: '/api/charts/getStrategyDailyCharts',
}

const strategyManagementApiV2 = {
    getStrategyParentTypeV2:'/dynames/v1/strategy/getCategoryTree',
    getTypeDataByLevelApi:'/dynames/v1/strategy/getCategoryListByParent',
    getParentOptionApi:'/dynames/v1/strategy/getCategoryDict',
    checkIdApi:'/api/strategy/checkId',
    checkNameApi:'/api/strategy/checkName',
    addTypeApi:'/dynames/v1/strategy/postCategory',
    updateTypeApi:'/dynames/v1/strategy/updateCategoryListByTenant',
    delTypeApi:'/dynames/v1/strategy/delCategoryById/',
}
const blackWhiteList = {
    // 重构后
    getBlackWhiteList:'/dynames/v1/unSubscribe/getUnSubscribeList',
    addBlackWhiteList:'/dynames/v1/unSubscribe/createUnSubscribe',
    addByExcel:'dynames/v1/unSubscribe/batchImportFromExcel',
    deleteByExcel:'dynames/v1/unSubscribe/delImportFromExcel',
    editBlackWhiteList:'/dynames/v1/unSubscribe/updateUnSubscribe',
    deleteBlackWhiteList:'/dynames/v1/unSubscribe/delUnSubscribe',
    downloadTemplateExcel:'/dynames/v1/unSubscribe/downloadUploadTemplate',
    downloadErrorExcel:'/dynames/v1/unSubscribe/getErrorByExcel',
    uploadFile:'/dynames/v1/unSubscribe/uploadUnSubscribeFile',
    exportList:'/api/lists/exportExcel',

    // 重构前
    getStrategyWhiteList: '/api/strategy/getStrategyWhiteList', // 获取黑白名单列表
    addStrategyWhiteList: '/api/strategy/addStrategyWhiteList', // 添加黑白名单
    delStrategyWhiteList: '/api/strategy/delStrategyWhiteList', // 删除黑白名单
    updateStrategyWhiteList: '/api/strategy/updateStrategyWhiteList', // 更新黑黑名单
    getStrategyWhiteListGroup: '/api/strategy/getStrategyWhiteListGroup', // 获取分组
    addStrategyWhiteListGroup: '/api/strategy/addStrategyWhiteListGroup', // 新增分组
    getstrategyNameJoinConfig: '/api/strategy/getstrategyNameJoinConfig', // 策略下拉查询
}
const customizedRemoval = {
    getDistGroup: '/api/strategy/getDistGroup', //分组列表
    getDistStrategyMain: '/api/strategy/getDistStrategyMain', // 策略列表
    updateDistGroup: '/api/strategy/updateDistGroup', // 更新分组
    addDistGroup: '/api/strategy/addDistGroup', // 新增分组
    deleteDistGroupById: '/api/strategy/deleteDistGroupById', // 删除分组
}
const couponTag = {
    getCouponTagApi:'/api/coupon/getCouponTagDTO',
    getCouponTagByPidApi:'/api/coupon/getCouponTagByPid',
    addCouponTag: '/api/coupon/addCouponTag',
    updateCouponTag: '/api/coupon/updateCouponTag',
    deleteCouponTag: '/api/coupon/deleteCouponTag',
}
const robotTask = {
    getQwRobotList :'/api/strategy/getQwRobot',
    addQwRobot: '/api/strategy/addQwRobot',
    updateQwRobot: '/api/strategy/updateQwRobot',
    deleteQwRobot: '/api/strategy/deleteQwRobot'
}

const autoProduct = {
    productLevel3List :'/api/ai/getProductLevel3List',

}

// 智能启停
const intellControl = {
    getMetaList: '/api/ai/startStop/getMetaList',
    saveModel: '/api/ai/startStop/saveModel',
    getModelList: '/api/ai/startStop/getModel',
    delModel: '/api/ai/startStop/delModel',
    getUnusedStrategyIds: '/api/ai/startStop/getUnusedStrategyIds',
}

// 我的标签
const myTags = {
    getFavTagsByLevel: '/api/tag/getFavTagsByLevel',
    getFavTagsByName: '/api/tag/getFavTagsByName',
    updateFavTag: '/api/tag/updateFavTag',
}

// 素材上传
const materialUpload={
    getWeChatMiniProgramName:'/api/content/getWeChatMiniProgramName',
    getWechatOATemplateList:'/api/content/getWechatOATemplateList',
    uploadMaterial:'/api/cms/upload/uploadFile',
    getMaterialList:'/api/cms/upload/getUploadFiles',
    getCategoryList:'/api/cms/level/getTreeData',
    delSingleMaterial:'/api/cms/upload/delSingleMaterial',
    updUploadFiles:'/api/cms/upload/updUploadFiles',
    submit:'/api/cms/upload/submit',
    getTagsList:'/api/cms/tag/getTreeData',
    uploadAvatar:'/api/cms/upload/uploadAvatar',
    uploadAttachments:'/api/content/uploadAttachments',
    addLevel:'/api/cms/level/add',
    addTag:'/api/cms/tag/addTag',
    getTagMaxSort:'/api/cms/tag/getTagMaxSort'
}

const materialLibrary={
    getTableData:'/api/cms/material/mgt/getTableData',
    del:'/api/cms/material/mgt/del',
    update:'/api/cms/material/mgt/update',
    getExtTypes:'/api/cms/material/mgt/getExtTypes',
    downloadZip:'/api/cms/material/mgt/downloadZip',
    getDownloadZip:'/api/cms/material/mgt/getDownloadZip',
    editMaterialText:'/api/cms/material/mgt/editMaterialText',
    addTextMaterial:'/api/cms/material/mgt/addTextMaterial',
    getChannelList:'/api/cms/material/mgt/getTextChannel',
}

const materialDetail = {
    getItemInfo:'/api/cms/material/mgt/getItemInfo',
    getLevelData:'/api/cms/level/getLevelData',
    update:'/api/cms/level/update',
    del:'/api/cms/level/delete',
}

const materialTagManagement = {
    getTagData:'/api/cms/tag/getTagData',
    delTag:'/api/cms/tag/delTag',
    delTagLevel:'/api/cms/tag/delTagLevel',
    addTagLevel:'/api/cms/tag/addTagLevel',
    editTagLevel:'/api/cms/tag/updateTagLv',
    updateTag:'/api/cms/tag/updateTag',
}


const intelligentAll = {
    saveMsgToLib:'/api/aigc/saveMsgToLib',
    saveImgToLib:'/api/aigc/saveImgToLib',
    getStrategyContent:'/api/aigc/getStrategyContent',
    createCopywrite:'/api/aigc/generateMsg',
    generateImg:'/api/aigc/generateImg',
    getUrlByBase64:'/api/aigc/getUrlByBase64',
    saveEditedImg:'/api/aigc/saveEditedImg',
    getHistRecords:'/api/aigc/getHistRecords',
    setFavour:'/api/aigc/setFavour',
}


const statMemberBehavior={
    getDimensRegion: "/api/statMemberBehavior/getDimensRegion",
    queryMemberLevelSale: "/api/statMemberBehavior/queryMemberLevelSale",
    queryMemberSummary: "/api/statMemberBehavior/queryMemberSummary",
    queryMemberCardData: "/api/statMemberBehavior/queryMemberCardData",
    getBIMemberMaxDate: "/api/statMemberBehavior/getBIMemberMaxDate"
}
const statStrategyEffect={
    getDimensStrategyType: "/api/statStrategyEffect/getDimensStrategyType",
    fetchBIStrategyMaxDate: "/api/statStrategyEffect/fetchBIStrategyMaxDate",
    queryStrategySummary: "/api/statStrategyEffect/queryStrategySummary",
    queryStrategyDetail: "/api/statStrategyEffect/queryStrategyDetail"
}
const workflowAPI = {
    getJobinfoList:'/api/workflow/getJobinfoList',
    addSchedule:'/api/workflow/addSchedule',
    updateWorkFlow:'/api/workflow/updateWorkFlow',
    disableWorkFlow:'/api/workflow/disableWorkFlow',
    enableWorkFlow:'/api/workflow/enableWorkFlow',
    addJob:'/api/workflow/addJob',
    addTask:'/api/workflow/addTask',
    getScheduleList:'/api/workflow/getScheduleList',
    getScheduleInsList :'/api/workflow/getScheduleInsList',
    getJobInsList:'/api/workflow/getJobInsList',
    getJobTypeList:'/api/workflow/getJobTypeList',
    getJobListByType:'/api/workflow/getJobListByType',
    getScheduleWorkflow:'/api/workflow/getScheduleWorkflow',
    saveWorkFlow:'/api/workflow/saveWorkFlow'
}

// 消息通道
const tenant = {
    getTenantInfo: '/dynames/v1/tenant/getTenantInfo',
    updateWechatSubscription: '/dynames/v1/tenant/updateWechatSubscription',
    updateWechatOfficial: '/dynames/v1/tenant/updateWechatOfficial',
}

// 转化效果看板
const conversionEffect = {
    getKpiData: '/dynames/v1/conversion/getKpiData',
    getTableData: '/dynames/v1/conversion/getTableData',
    getChannelOptions: '/dynames/v1/conversion/getChannelOptions',
}

// 操作日志接口
const operationLog = {
    getLogList: '/dynames/v1/system/operationLog/list',
    getLogDetail: '/dynames/v1/system/operationLog/detail',
    getLogTypes: '/dynames/v1/system/operationLog/types',
    exportLog: '/dynames/v1/system/operationLog/export',
    recordLog: '/dynames/v1/system/operationLog/record'
}

// 安全审计接口
const securityAudit = {
    getAuditList: '/dynames/v1/system/securityAudit/list',
    getAuditDetail: '/dynames/v1/system/securityAudit/detail',
    updateAuditStatus: '/dynames/v1/system/securityAudit/update',
    getEventTypes: '/dynames/v1/system/securityAudit/eventTypes',
    getAlertRules: '/dynames/v1/system/securityAudit/alertRules',
    createAlertRule: '/dynames/v1/system/securityAudit/alertRule/create',
    updateAlertRule: '/dynames/v1/system/securityAudit/alertRule/update',
    recordAuditLog: '/dynames/v1/system/securityAudit/record'
}

// 渠道路由接口
const channelRoute = {
    getRouteList: '/dynames/v1/system/channelRoute/list',
    createRoute: '/dynames/v1/system/channelRoute/create',
    updateRoute: '/dynames/v1/system/channelRoute/update',
    deleteRoute: '/dynames/v1/system/channelRoute/delete',
    testRoute: '/dynames/v1/system/channelRoute/test',
    getChannelHealth: '/dynames/v1/system/channelRoute/health'
}

// 积分规则接口
const integralRule = {
    integralRuleList: '/api/integralRule/list',
    integralRule: '/api/integralRule',
    ruleDetail: '/api/integralRule/',
    editRule: '/api/integralRule/',
    pauseRule: '/api/integralRule/',
    coffeeMachineType: '/api/integralRule/coffeeMachineType',
    baseConfig: '/api/integralRule/baseConfig',
    saveBaseConfig: '/api/integralRule/baseConfig',
    categoryRuleCondition: '/api/integralRule/categoryRuleCondition'
}

export {
    strategyManagementApiV2,
    strategyGroupJob,
    ContentListService,
    launchStrategy,
    coupon,
    operationAnalysis,
    userAnalysis,
    login,
    addUserGroup,
    userProfile,
    roleManagement,
    tagsOverview,
    tagManagement,
    userList,
    userGroupList,
    logEvent,
    tagAuthorityManagement,
    menuButtonManagement,
    sourceMenuManagement,
    homeSetting,
    homeAnalysis,
    areaAuthorityManagement,
    ChannelApply,
    ruleManagement,
    addUserGroupV2,
    customGroupV2,
    resultApi,
    resultDashboard,
    blackWhiteList,
    customizedRemoval,
    couponTag,
    robotTask,
    autoProduct,
    intellControl,
    myTags,
    materialUpload,
    materialLibrary,
    materialDetail,
    materialTagManagement,

    intelligentAll,
    reportLog,
    statMemberBehavior,
    statStrategyEffect,
    workflowAPI,
    editItemUserGroup,
    wecom,
    tenant,
    conversionEffect,
    operationLog,
    securityAudit,
    channelRoute,
    integralRule

}
