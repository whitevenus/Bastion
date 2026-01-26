import {resultApi, tagManagement} from "../../basic/path"
import RequestModel from "../../basic/requestConfig";

export default {
    getOptionEvent(vue, query) {
        return new Promise((resolve, reject) => {
            let requestModel = new RequestModel({
                method: 'get',
                url: resultApi.getOption,
                data: query.data ? query.data : {},
                params: query.params ? query.params : {}
            }),
            request = requestModel.defaultConfig();
            vue.axios(request).then(function (result) {
                resolve(result);
            })
        });
    },
    getOptionsByLevel(vue, query) {
        return new Promise((resolve, reject) => {
            let requestModel = new RequestModel({
                method: 'get',
                url: resultApi.getOptionsByLevel,
                data: query.data ? query.data : {},
                params: query.params ? query.params : {}
            }),
            request = requestModel.defaultConfig();
            vue.axios(request).then(function (result) {
                resolve(result);
            })
        });
    },
    getAnalEvent(vue, query) {
        return new Promise((resolve, reject) => {
            let requestModel = new RequestModel({
                    method: 'post',
                    url: resultApi.getAnal,
                    data: query.data ? query.data : {},
                    params: query.params ? query.params : {},

                }),
                request = requestModel.tokenConfig();
            vue.axios(request).then(function (result) {
                resolve(result);
            })
        });
    },
    getAnalDatasCompare(vue, query) {
        return new Promise((resolve, reject) => {
            let requestModel = new RequestModel({
                    method: 'post',
                    url: resultApi.getAnalDatasCompare,
                    data: query.data ? query.data : {},
                    params: query.params ? query.params : {},

                }),
                request = requestModel.tokenConfig();
            vue.axios(request).then(function (result) {
                resolve(result);
            })
        });
    },

}
