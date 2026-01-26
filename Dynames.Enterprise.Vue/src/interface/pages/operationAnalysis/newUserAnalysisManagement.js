import {operationAnalysis} from "../../basic/path"
import RequestModel from "../../basic/requestConfig";

export default {
    getOpNewUserCharts(vue, query) {
        return new Promise((resolve, reject) => {
            let requestModel = new RequestModel({
                    method: 'get',
                    url: operationAnalysis.getOpNewUserCharts,
                    data: query.data ? query.data : {},
                    params: query.params ? query.params : {}
                }),
                request = requestModel.defaultConfig();
            vue.axios(request).then(function (result) {
                resolve(result);
            })
        });
    },
}
