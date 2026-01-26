import {couponTag} from "../../basic/path"
import RequestModel from "../../basic/requestConfig";

export default {
    getCouponTagDTOEvent(vue, query) {
        return new Promise((resolve, reject) => {
            let requestModel = new RequestModel({
                method: 'get',
                url: couponTag.getCouponTagApi,
                data: query.data ? query.data : {},
                params: query.params ? query.params : {}
            }),
            request = requestModel.defaultConfig();
            vue.axios(request).then(function (result) {
                resolve(result);
            })
        });
    },
    getCouponTagDTOByIdEvent(vue, query) {
        return new Promise((resolve, reject) => {
            let requestModel = new RequestModel({
                method: 'get',
                url: couponTag.getCouponTagByPidApi,
                data: query.data ? query.data : {},
                params: query.params ? query.params : {}
            }),
            request = requestModel.defaultConfig();
            vue.axios(request).then(function (result) {
                resolve(result);
            })
        });
    },
    addCouponTag(vue, query) {
        return new Promise((resolve, reject) => {
            let requestModel = new RequestModel({
                method: 'post',
                url: couponTag.addCouponTag,
                data: query.data ? query.data : {},
                params: query.params ? query.params : {},
                headers: {
                    'Content-Type': 'application/json;charset=UTF-8'
                }
            }),
            request = requestModel.defaultConfig();
            vue.axios(request).then(function (result) {
                resolve(result);
            })
        });
    },
    updateCouponTag(vue, query) {
        return new Promise((resolve, reject) => {
            let requestModel = new RequestModel({
                method: 'post',
                url: couponTag.updateCouponTag,
                data: query.data ? query.data : {},
                params: query.params ? query.params : {},
                headers: {
                    'Content-Type': 'application/json;charset=UTF-8'
                }
            }),
            request = requestModel.defaultConfig();
            vue.axios(request).then(function (result) {
                resolve(result);
            })
        }); 
    },
    deleteCouponTag(vue, query) {
        return new Promise((resolve, reject) => {
            let requestModel = new RequestModel({
                method: 'get',
                url: couponTag.deleteCouponTag,
                data: query.data ? query.data : {},
                params: query.params ? query.params : {}
            }),
            request = requestModel.defaultConfig();
            vue.axios(request).then(function (result) {
                resolve(result);
            })
        });
    }
}
