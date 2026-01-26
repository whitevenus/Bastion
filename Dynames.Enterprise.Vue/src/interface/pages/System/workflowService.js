import { workflowAPI } from "../../basic/path";
import RequestModel from "../../basic/requestConfig";

export default {
  // 获取策略列表
  getStrategyList(vue, query) {
    return new Promise((resolve, reject) => {
      let requestModel = new RequestModel({
        method: 'get',
        url: workflowAPI.getScheduleList,
        data: query.data ? query.data : {},
        params: query.params ? query.params : {}
      }),
      request = requestModel.defaultConfig();
      vue.axios(request).then(function (result) {
        resolve(result);
      }).catch(function (error) {
        reject(error);
      });
    });
  },

  // 禁用策略
  disableStrategy(vue, query) {
    return new Promise((resolve, reject) => {
      let requestModel = new RequestModel({
        method: 'post',
        url: workflowAPI.disableWorkFlow,
        data: query.data ? query.data : {},
        params: query.params ? query.params : {}
      }),
      request = requestModel.defaultConfig();
      vue.axios(request).then(function (result) {
        resolve(result);
      }).catch(function (error) {
        reject(error);
      });
    });
  },

  // 启用策略
  enableStrategy(vue, query) {
    return new Promise((resolve, reject) => {
      let requestModel = new RequestModel({
        method: 'post',
        url: workflowAPI.enableWorkFlow,
        data: query.data ? query.data : {},
        params: query.params ? query.params : {}
      }),
      request = requestModel.defaultConfig();
      vue.axios(request).then(function (result) {
        resolve(result);
      }).catch(function (error) {
        reject(error);
      });
    });
  }
};

