import { userProfile } from "../../basic/path"
import RequestModel from "../../basic/requestConfig";

export default {
    getUserProfile(vue, query) {
        return new Promise((resolve, reject) => {
            let requestModel = new RequestModel({
                    method: 'get',
                    url: userProfile.getUserProfile,
                    data: query.data ? query.data : {},
                    params: query.params ? query.params : {}
                }),
                request = requestModel.defaultConfig();
            vue.axios(request).then(function(result) {
                resolve(result);
            })
        });
    },
    getUserIdList(vue, query) {
        return new Promise((resolve, reject) => {
            let requestModel = new RequestModel({
                    method: 'get',
                    url: userProfile.getUserIdList,
                    data: query.data ? query.data : {},
                    params: query.params ? query.params : {}
                }),
                request = requestModel.defaultConfig();
            vue.axios(request).then(function(result) {
                resolve(result);
            })
        });
    },
    // getUserProfileBuyTab(vue, query) {
    //     return new Promise((resolve, reject) => {
    //         let requestModel = new RequestModel({
    //                 method: 'get',
    //                 url: userProfile.getUserProfileBuyTab,
    //                 data: query.data ? query.data : {},
    //                 params: query.params ? query.params : {}
    //             }),
    //             request = requestModel.defaultConfig();
    //         vue.axios(request).then(function(result) {
    //             resolve(result);
    //         })
    //     });
    // },
    // disableUserGroup(vue, query) {
    //     return new Promise((resolve, reject) => {
    //         let requestModel = new RequestModel({
    //                 method: 'post',
    //                 url: userGroupList.disableUserGroup,
    //                 data: query.data ? query.data : {},
    //                 params: query.params ? query.params : {}
    //             }),
    //             request = requestModel.defaultConfig();
    //         vue.axios(request).then(function(result) {
    //             resolve(result);
    //         })
    //     });
    // },
}
