import { operationLog } from '@/interface/basic/path';
import RequestModel from '@/interface/basic/requestConfig';

/**
 * 获取操作日志列表
 * @param {Object} vue - Vue实例
 * @param {Object} query - 查询参数
 * @param {Object} query.params - URL参数
 * @param {String} query.params.tenantId - 租户ID（必填）
 * @param {Number} query.params.page - 页码，默认1
 * @param {Number} query.params.pageSize - 每页数量，默认10
 * @param {String} query.params.operationType - 操作类型
 * @param {String} query.params.operationObject - 操作对象
 * @param {Number} query.params.userId - 操作人ID
 * @param {String} query.params.userName - 操作人姓名
 * @param {String} query.params.startTime - 开始时间（格式：YYYY-MM-DD HH:mm:ss）
 * @param {String} query.params.endTime - 结束时间（格式：YYYY-MM-DD HH:mm:ss）
 * @param {Boolean} query.params.success - 操作结果（true成功，false失败）
 */
export default {
  getOperationLogList(vue, query) {
    return new Promise((resolve, reject) => {
      let requestModel = new RequestModel({
        method: 'get',
        url: operationLog.getLogList,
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
   * 获取操作日志详情
   * @param {Object} vue - Vue实例
   * @param {Object} query - 查询参数
   * @param {Object} query.params - URL参数
   * @param {Number} query.params.logId - 日志ID（必填）
   * @param {String} query.params.tenantId - 租户ID（必填）
   */
  getOperationLogDetail(vue, query) {
    return new Promise((resolve, reject) => {
      let requestModel = new RequestModel({
        method: 'get',
        url: operationLog.getLogDetail,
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
   * 获取操作类型列表
   * @param {Object} vue - Vue实例
   * @param {Object} query - 查询参数
   * @param {Object} query.params - URL参数
   * @param {String} query.params.tenantId - 租户ID（必填）
   */
  getOperationTypes(vue, query) {
    return new Promise((resolve, reject) => {
      let requestModel = new RequestModel({
        method: 'get',
        url: operationLog.getLogTypes,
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
   * 导出操作日志
   * @param {Object} vue - Vue实例
   * @param {Object} query - 查询参数（同列表查询参数）
   */
  exportOperationLog(vue, query) {
    return new Promise((resolve, reject) => {
      let requestModel = new RequestModel({
        method: 'get',
        url: operationLog.exportLog,
        params: query.params || {},
        responseType: 'blob' // 文件下载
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
   * 记录操作日志（内部接口，供其他服务调用）
   * @param {Object} vue - Vue实例
   * @param {Object} query - 日志数据
   * @param {Object} query.data - 请求体数据
   */
  recordOperationLog(vue, query) {
    return new Promise((resolve, reject) => {
      let requestModel = new RequestModel({
        method: 'post',
        url: operationLog.recordLog,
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

