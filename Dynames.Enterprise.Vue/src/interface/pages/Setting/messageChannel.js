import { tenant } from "../../basic/path";
import RequestModel from "../../basic/requestConfig";

// 获取配置信息（包含两个开关）
export function getWechatMessageSwitches(vue, query) {
  return new Promise((resolve) => {
    let requestModel = new RequestModel({
      method: 'get',
      url: tenant.getTenantInfo,
      data: query && query.data ? query.data : {},
      params: query && query.params ? query.params : {}
    }), request = requestModel.defaultConfig();
    vue.axios(request).then(function (result) {
      resolve(result);
    })
  })
}

// 更新：是否使用微信订阅号模版消息API
export function updateWechatSubscription(vue, query) {
  return new Promise((resolve) => {
    let requestModel = new RequestModel({
      method: 'post',
      url: tenant.updateWechatSubscription,
      data: query && query.data ? query.data : {},
      params: query && query.params ? query.params : {},
      headers: { 'Content-Type': 'application/json;charset=UTF-8' }
    }), request = requestModel.defaultConfig();
    vue.axios(request).then(function (result) {
      resolve(result);
    })
  })
}

// 更新：是否使用微信公众号模版消息API
export function updateWechatOfficial(vue, query) {
  return new Promise((resolve) => {
    let requestModel = new RequestModel({
      method: 'post',
      url: tenant.updateWechatOfficial,
      data: query && query.data ? query.data : {},
      params: query && query.params ? query.params : {},
      headers: { 'Content-Type': 'application/json;charset=UTF-8' }
    }), request = requestModel.defaultConfig();
    vue.axios(request).then(function (result) {
      resolve(result);
    })
  })
}

export default {
  getWechatMessageSwitches,
  updateWechatSubscription,
  updateWechatOfficial,
}

