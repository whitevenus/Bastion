import { resultDashboard } from "../../basic/path"
import RequestModel from "../../basic/requestConfig";

export default {
  getCityMapping(vue, query) {
    return new Promise((resolve, reject) => {
      let requestModel = new RequestModel({
        method: 'get',
        url: resultDashboard.getCityMapping,
        data: query.data ? query.data : {},
        params: query.params ? query.params : {}
      }),
      request = requestModel.defaultConfig();
      vue.axios(request).then(function (result) {
        resolve(result);
      })
    })
  },
  getChannelMapping(vue, query) {
    return new Promise((resolve, reject) => {
      let requestModel = new RequestModel({
        method: 'get',
        url: resultDashboard.getChannelMapping,
        data: query.data ? query.data : {},
        params: query.params ? query.params : {}
      }),
      request = requestModel.defaultConfig();
      vue.axios(request).then(function (result) {
        resolve(result);
      })
    })
  },
  getCustomers(vue, query) {
    return new Promise((resolve, reject) => {
      let requestModel = new RequestModel({
        method: 'get',
        url: resultDashboard.getCustomers,
        data: query.data ? query.data : {},
        params: query.params ? query.params : {}
      }),
      request = requestModel.defaultConfig();
      vue.axios(request).then(function (result) {
        resolve(result);
      })
    })
  },
  get4Charts(vue, query) {
    return new Promise((resolve, reject)=> {
      let requestModel = new RequestModel({
        method: 'get',
        url: resultDashboard.get4Charts,
        data: query.data ? query.data : {},
        params: query.params ? query.params : {}
      }),
      request = requestModel.defaultConfig();
      vue.axios(request).then(function (result) {
        resolve(result)
      })
    })
  },
  getRCharts(vue, query) {
    return new Promise((resolve, reject)=> {
      let requestModel = new RequestModel({
        method: 'get',
        url: resultDashboard.getRCharts,
        data: query.data ? query.data : {},
        params: query.params ? query.params : {}
      }),
      request = requestModel.defaultConfig();
      vue.axios(request).then(function (result) {
        resolve(result)
      })
    })
  },
  getStrategyType(vue, query) {
    return new Promise((resolve, reject)=> {
      let requestModel = new RequestModel({
        method: 'get',
        url: resultDashboard.getStrategyType,
        data: query.data ? query.data : {},
        params: query.params ? query.params : {}
      }),
      request = requestModel.defaultConfig();
      vue.axios(request).then(function (result) {
        resolve(result)
      })
    })
  },
  getCouponType(vue, query) {
    return new Promise((resolve, reject)=> {
      let requestModel = new RequestModel({
        method: 'get',
        url: resultDashboard.getCouponType,
        data: query.data ? query.data : {},
        params: query.params ? query.params : {}
      }),
      request = requestModel.defaultConfig();
      vue.axios(request).then(function (result) {
        resolve(result)
      })
    })
  },
  getStratDetailTab(vue, query) {
    return new Promise((resolve, reject)=> {
      let requestModel = new RequestModel({
        method: 'get',
        url: resultDashboard.getStratDetailTab,
        data: query.data ? query.data : {},
        params: query.params ? query.params : {}
      }),
      request = requestModel.defaultConfig();
      vue.axios(request).then(function (result) {
        resolve(result)
      })
    })
  },
  getStrategyDailyCharts(vue, query) {
    return new Promise((resolve, reject)=> {
      let requestModel = new RequestModel({
        method: 'get',
        url: resultDashboard.getStrategyDailyCharts,
        data: query.data ? query.data : {},
        params: query.params ? query.params : {}
      }),
      request = requestModel.defaultConfig();
      vue.axios(request).then(function (result) {
        resolve(result)
      })
    })
  },
}