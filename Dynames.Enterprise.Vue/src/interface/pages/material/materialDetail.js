import { materialDetail } from "../../basic/path"
import RequestModel from "../../basic/requestConfig";
export default {
    getItemInfo(vue, query) {
        return new Promise((resolve, reject) => {
            let requestModel = new RequestModel({
                method: 'get',
                url: materialDetail.getItemInfo,
                data: query.data ? query.data : {},
                params: query.params ? query.params : {},
            }),
                request = requestModel.defaultConfig();
            vue.axios(request).then(function (result) {
                resolve(result);
            })
        });
    },
    getLevelData(vue, query) {
        return new Promise((resolve, reject) => {
            let requestModel = new RequestModel({
                method: 'get',
                url: materialDetail.getLevelData,
                data: query.data ? query.data : {},
                params: query.params ? query.params : {},
                
            }),
                request = requestModel.defaultConfig();
            vue.axios(request).then(function (result) {
                resolve(result);
            })
        });
    },
    editLevel(vue, query) {
        return new Promise((resolve, reject) => {
            let requestModel = new RequestModel({
                    method: 'post',
                    url: materialDetail.update,
                    data: query.data ? query.data : {},
                    params: query.params ? query.params : {},
                    headers:{
                        'Content-Type':"application/json;charset=UTF-8"
                    }
                }),
                request = requestModel.defaultConfig();
                vue.axios(request).then(function (result) {
                    resolve(result);
                })
        });
    },
    del(vue, query) {
        return new Promise((resolve, reject) => {
            let requestModel = new RequestModel({
                    method: 'post',
                    url: materialDetail.del,
                    data: query.data ? query.data : {},
                    params: query.params ? query.params : {},
                    headers:{
                        'Content-Type':"application/json;charset=UTF-8"
                    }
                }),
                request = requestModel.defaultConfig();
                vue.axios(request).then(function (result) {
                    resolve(result);
                })
        });
    },
}
