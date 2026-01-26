import { securityAudit } from '@/interface/basic/path';
import RequestModel from '@/interface/basic/requestConfig';

export default {
  /**
   * 获取安全审计日志列表
   * @param {Object} vue - Vue实例
   * @param {Object} query - 查询参数
   * @param {Object} query.params - URL参数
   */
  getSecurityAuditList(vue, query) {
    return new Promise((resolve, reject) => {
      let requestModel = new RequestModel({
        method: 'get',
        url: securityAudit.getAuditList,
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
   * 获取安全审计日志详情
   * @param {Object} vue - Vue实例
   * @param {Object} query - 查询参数
   * @param {Object} query.params - URL参数
   */
  getSecurityAuditDetail(vue, query) {
    return new Promise((resolve, reject) => {
      let requestModel = new RequestModel({
        method: 'get',
        url: securityAudit.getAuditDetail,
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
   * 更新安全审计日志处理状态
   * @param {Object} vue - Vue实例
   * @param {Object} query - 更新数据
   * @param {Object} query.data - 请求体数据
   */
  updateSecurityAuditStatus(vue, query) {
    return new Promise((resolve, reject) => {
      let requestModel = new RequestModel({
        method: 'post',
        url: securityAudit.updateAuditStatus,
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
   * 获取事件类型列表
   * @param {Object} vue - Vue实例
   * @param {Object} query - 查询参数
   * @param {Object} query.params - URL参数
   */
  getEventTypes(vue, query) {
    return new Promise((resolve, reject) => {
      let requestModel = new RequestModel({
        method: 'get',
        url: securityAudit.getEventTypes,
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
   * 获取安全告警规则列表
   * @param {Object} vue - Vue实例
   * @param {Object} query - 查询参数
   * @param {Object} query.params - URL参数
   */
  getAlertRules(vue, query) {
    return new Promise((resolve, reject) => {
      let requestModel = new RequestModel({
        method: 'get',
        url: securityAudit.getAlertRules,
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
   * 创建安全告警规则
   * @param {Object} vue - Vue实例
   * @param {Object} query - 规则数据
   * @param {Object} query.data - 请求体数据
   */
  createAlertRule(vue, query) {
    return new Promise((resolve, reject) => {
      let requestModel = new RequestModel({
        method: 'post',
        url: securityAudit.createAlertRule,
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
   * 更新安全告警规则
   * @param {Object} vue - Vue实例
   * @param {Object} query - 规则数据
   * @param {Object} query.data - 请求体数据
   */
  updateAlertRule(vue, query) {
    return new Promise((resolve, reject) => {
      let requestModel = new RequestModel({
        method: 'post',
        url: securityAudit.updateAlertRule,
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
   * 记录安全审计日志（内部接口）
   * @param {Object} vue - Vue实例
   * @param {Object} query - 审计日志数据
   * @param {Object} query.data - 请求体数据
   */
  recordSecurityAuditLog(vue, query) {
    return new Promise((resolve, reject) => {
      let requestModel = new RequestModel({
        method: 'post',
        url: securityAudit.recordAuditLog,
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
  }
}

