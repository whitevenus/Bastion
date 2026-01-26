import {statMemberBehavior,statStrategyEffect} from "../../basic/path";
import RequestModel from "../../basic/requestConfig";
import axios from "axios"
function baseRequest(method, url, query) {
    return new Promise((resolve, reject) => {
        let requestModel = new RequestModel({
                method: method,
                url: url,
                data: query.data ? query.data : {},
                params: query.params ? query.params : {},
                headers: { 'Content-Type': 'application/json;charset=UTF-8' }
            }),
            request = requestModel.defaultConfig();
        axios(request).then(function (result) {
            resolve(result)
        })
    })
}
export const statMemberBehaviorApi={
    getDimensRegion(query) {
        return baseRequest('get', statMemberBehavior.getDimensRegion, query)
    },
    queryMemberLevelSale(query) {
        return baseRequest('post', statMemberBehavior.queryMemberLevelSale, query)
    },
    queryMemberSummary(query) {
        return baseRequest('post', statMemberBehavior.queryMemberSummary, query)
    },
    queryMemberCardData(query) {
        return baseRequest('post', statMemberBehavior.queryMemberCardData, query)
    },
    getBIMemberMaxDate(query) {
        return baseRequest('get', statMemberBehavior.getBIMemberMaxDate, query)
    }
}
export const statStrategyEffectApi={
    getDimensStrategyType(query) {
        return baseRequest('get', statStrategyEffect.getDimensStrategyType, query)
    },
    fetchBIStrategyMaxDate(query) {
        return baseRequest('get', statStrategyEffect.fetchBIStrategyMaxDate, query)
    },
    queryStrategySummary(query) {
        return baseRequest('post', statStrategyEffect.queryStrategySummary, query)
    },
    queryStrategyDetail(query) {
        return baseRequest('post', statStrategyEffect.queryStrategyDetail, query)
    }
}
