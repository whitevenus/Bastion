import { conversionEffect } from "../../basic/path";
import RequestModel from "../../basic/requestConfig";

export default {
  // 获取KPI数据
  getKpiData(vue, query) {
    return new Promise((resolve, reject) => {
      let requestModel = new RequestModel({
        method: 'get',
        url: conversionEffect.getKpiData,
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
  
  // 获取表格数据
  getTableData(vue, query) {
    return new Promise((resolve, reject) => {
      let requestModel = new RequestModel({
        method: 'get',
        url: conversionEffect.getTableData,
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
  
  // 获取渠道选项
  getChannelOptions(vue, query) {
    return new Promise((resolve, reject) => {
      let requestModel = new RequestModel({
        method: 'get',
        url: conversionEffect.getChannelOptions,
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

