import { coupon } from "../../basic/path";
import RequestModel from "../../basic/requestConfig";

export default {
  getCouponList(vue, query) {
    return new Promise((resolve, reject) => {
      let requestModel = new RequestModel({
          method: "get",
          url: coupon.getCouponList,
          data: query.data ? query.data : {},
          params: query.params ? query.params : {},
        }),
        request = requestModel.defaultConfig();
      vue.axios(request).then(function (result) {
        resolve(result);
      });
    });
  },
  getCouponOpt(vue, query) {
    return new Promise((resolve, reject) => {
      let requestModel = new RequestModel({
          method: "get",
          url: coupon.getCouponOpt,
          data: query.data ? query.data : {},
          params: query.params ? query.params : {},
        }),
        request = requestModel.defaultConfig();
      vue.axios(request).then(function (result) {
        resolve(result);
      });
    });
  },
  createCoupon(vue, query) {
    return new Promise((resolve, reject) => {
      let requestModel = new RequestModel({
        method: "post",
        url: coupon.createCoupon,
        data: query.data ? query.data : {},
        params: query.params ? query.params : {},
        headers: {
          'Content-Type': 'application/json;charset=UTF-8'
        }
      }),
      request = requestModel.defaultConfig();
      vue.axios(request).then(function (result) {
        resolve(result);
      });
    });
  },
  updateCoupon(vue, query) {
    return new Promise((resolve, reject) => {
      let requestModel = new RequestModel({
        method: "post",
        url: coupon.updateCoupon,
        data: query.data ? query.data : {},
        params: query.params ? query.params : {},
        headers: {
          'Content-Type': 'application/json;charset=UTF-8'
        }
      }),
      request = requestModel.defaultConfig();
      vue.axios(request).then(function (result) {
        resolve(result);
      });
    });
  },
  updateCouponStatus(vue, query) {
    return new Promise((resolve, reject) => {
      let requestModel = new RequestModel({
        method: "post",
        url: coupon.updateCouponStatus,
        data: query.data ? query.data : {},
        params: query.params ? query.params : {},
        headers: {
          'Content-Type': 'application/json;charset=UTF-8'
        }
      }),
      request = requestModel.defaultConfig();
      vue.axios(request).then(function (result) {
        resolve(result);
      });
    });
  },
};
