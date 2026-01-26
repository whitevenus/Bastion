import { channelRoute } from '@/interface/basic/path';
import RequestModel from '@/interface/basic/requestConfig';

export default {
  /**
   * 获取渠道路由列表
   * @param {Object} vue - Vue实例
   * @param {Object} query - 查询参数
   * @param {Object} query.params - URL参数
   */
  getChannelRouteList(vue, query) {
    return new Promise((resolve, reject) => {
      let requestModel = new RequestModel({
        method: 'get',
        url: channelRoute.getRouteList,
        params: query.params || {}
      });
      let request = requestModel.defaultConfig();
      vue.axios(request).then(function (result) {
        resolve(result);
      }).catch(function (error) {
        reject(error);
      });
    });
  },

  /**
   * 创建渠道路由
   * @param {Object} vue - Vue实例
   * @param {Object} query - 路由数据
   * @param {Object} query.data - 请求体数据
   */
  createChannelRoute(vue, query) {
    return new Promise((resolve, reject) => {
      let requestModel = new RequestModel({
        method: 'post',
        url: channelRoute.createRoute,
        data: query.data || {},
        headers: {
          'Content-Type': 'application/json;charset=UTF-8'
        }
      });
      let request = requestModel.defaultConfig();
      vue.axios(request).then(function (result) {
        resolve(result);
      }).catch(function (error) {
        reject(error);
      });
    });
  },

  /**
   * 更新渠道路由
   * @param {Object} vue - Vue实例
   * @param {Object} query - 路由数据
   * @param {Object} query.data - 请求体数据
   */
  updateChannelRoute(vue, query) {
    return new Promise((resolve, reject) => {
      let requestModel = new RequestModel({
        method: 'post',
        url: channelRoute.updateRoute,
        data: query.data || {},
        headers: {
          'Content-Type': 'application/json;charset=UTF-8'
        }
      });
      let request = requestModel.defaultConfig();
      vue.axios(request).then(function (result) {
        resolve(result);
      }).catch(function (error) {
        reject(error);
      });
    });
  },

  /**
   * 删除渠道路由
   * @param {Object} vue - Vue实例
   * @param {Object} query - 删除参数
   * @param {Object} query.data - 请求体数据
   */
  deleteChannelRoute(vue, query) {
    return new Promise((resolve, reject) => {
      let requestModel = new RequestModel({
        method: 'post',
        url: channelRoute.deleteRoute,
        data: query.data || {},
        headers: {
          'Content-Type': 'application/json;charset=UTF-8'
        }
      });
      let request = requestModel.defaultConfig();
      vue.axios(request).then(function (result) {
        resolve(result);
      }).catch(function (error) {
        reject(error);
      });
    });
  },

  /**
   * 测试渠道路由
   * @param {Object} vue - Vue实例
   * @param {Object} query - 测试参数
   * @param {Object} query.data - 请求体数据
   */
  testChannelRoute(vue, query) {
    return new Promise((resolve, reject) => {
      let requestModel = new RequestModel({
        method: 'post',
        url: channelRoute.testRoute,
        data: query.data || {},
        headers: {
          'Content-Type': 'application/json;charset=UTF-8'
        }
      });
      let request = requestModel.defaultConfig();
      vue.axios(request).then(function (result) {
        resolve(result);
      }).catch(function (error) {
        reject(error);
      });
    });
  },

  /**
   * 检查渠道健康状态
   * @param {Object} vue - Vue实例
   * @param {Object} query - 查询参数
   * @param {Object} query.params - URL参数
   */
  checkChannelHealth(vue, query) {
    return new Promise((resolve, reject) => {
      let requestModel = new RequestModel({
        method: 'get',
        url: channelRoute.getChannelHealth,
        params: query.params || {}
      });
      let request = requestModel.defaultConfig();
      vue.axios(request).then(function (result) {
        resolve(result);
      }).catch(function (error) {
        reject(error);
      });
    });
  }
}

