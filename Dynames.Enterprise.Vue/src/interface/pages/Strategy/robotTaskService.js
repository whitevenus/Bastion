import { robotTask } from "../../basic/path"
import RequestModel from "../../basic/requestConfig";


export default {
    getQwRobotList(vue, query) {
        return new Promise((resolve, reject) => {
            let requestModel = new RequestModel({
                method: 'get',
                url: robotTask.getQwRobotList,
                data: query.data ? query.data : {},
                params: query.params ? query.params : {}
            }),
            request = requestModel.defaultConfig();
            vue.axios(request).then(function (result) {
                resolve(result);
            })
        });
    },
    addQwRobot(vue, query) {
        return new Promise((resolve, reject) => {
            let requestModel = new RequestModel({
                method: 'post',
                url: robotTask.addQwRobot,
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
    updateQwRobot(vue, query) {
        return new Promise((resolve, reject) => {
            let requestModel = new RequestModel({
                method: 'post',
                url: robotTask.updateQwRobot,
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
    deleteQwRobot(vue, query) {
        return new Promise((resolve, reject) => {
            let requestModel = new RequestModel({
                method: 'get',
                url: robotTask.deleteQwRobot,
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
