import axios from 'axios'
import { ElMessage } from 'element-plus'

// 从环境变量获取 API 前缀，默认 /api/v1
const apiPrefix = import.meta.env.VITE_API_PREFIX || '/api/v1'

const request = axios.create({
  baseURL: apiPrefix,
  timeout: 10000
})

// 请求拦截器
request.interceptors.request.use(
  (config) => {
    // 后续可在此添加 token 等认证信息
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// 响应拦截器
request.interceptors.response.use(
  (response) => {
    const { data } = response
    // 根据后端响应格式处理
    // 格式: { code: 200, msg: "...", data: {...}, success: true }
    if (data.success || data.code === 200) {
      return data.data
    }
    // 业务错误
    ElMessage.error(data.msg || '请求失败')
    return Promise.reject(new Error(data.msg || '请求失败'))
  },
  (error) => {
    // HTTP 错误处理
    const { response } = error
    if (response) {
      const { status, data } = response
      const errorMessage = data?.msg || data?.message || data?.error || `请求失败: ${status}`
      ElMessage.error(errorMessage)
    } else {
      ElMessage.error('网络错误，请检查网络连接')
    }
    return Promise.reject(error)
  }
)

export default request

