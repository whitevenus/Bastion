import { wecom } from "../../basic/path";
import RequestModel from "../../basic/requestConfig";

export default {
    getWecomMediaList(vue, query) {
    return new Promise((resolve, reject) => {
      let requestModel = new RequestModel({
          method: "get",
          url: wecom.getWecomMediaList,
          data: query.data ? query.data : {},
          params: query.params ? query.params : {},
        }),
        request = requestModel.defaultConfig();
      vue.axios(request).then(function (result) {
        resolve(result);
      });
    });
  },
  getWecomMediaOptions(vue, query) {
    return new Promise((resolve, reject) => {
      let requestModel = new RequestModel({
          method: "get",
          url: wecom.getWecomMediaOptions,
          data: query.data ? query.data : {},
          params: query.params ? query.params : {},
        }),
        request = requestModel.defaultConfig();
      vue.axios(request).then(function (result) {
        resolve(result);
      });
    });
  },
  deleteWecomMedia(vue, query) {
    return new Promise((resolve, reject) => {
      let requestModel = new RequestModel({
          method: "get",
          url: wecom.deleteWecomMedia,
          data: query.data ? query.data : {},
          params: query.params ? query.params : {},
        }),
        request = requestModel.defaultConfig();
      vue.axios(request).then(function (result) {
        resolve(result);
      });
    });
  },
  addWecomMedia(vue, query) {
    return new Promise((resolve, reject) => {
      let requestModel = new RequestModel({
          method: "post",
          url: wecom.addWecomMedia,
          data: query.data ? query.data : {},
          params: query.params ? query.params : {},
          headers: {
            "Content-Type": "application/json;charset=UTF-8",
          },
        }),
        request = requestModel.defaultConfig();
      vue.axios(request).then(function (result) {
        resolve(result);
      });
    });
  },
};
