import request from '@/utils/request'

// 获取工作流列表
export function getFlowList() {
  return request({
    url: '/flows/entity',
    method: 'get'
  })
}

// 获取工作流详情
export function getFlowDetail(id) {
  return request({
    url: `/flow/${id}`,
    method: 'get'
  })
}

// 创建/更新工作流（保存草稿）
export function saveFlow(data) {
  // data: { id, name, description, type, tags, draft }
  return request({
    url: '/flow/flow/metadata',
    method: 'post',
    data
  })
}

// 发布工作流
export function publishFlow(id) {
  return request({
    url: `/flow/${id}/publish`,
    method: 'post'
  })
}

// 删除工作流
export function deleteFlow(id) {
  return request({
    url: `/flow/${id}`,
    method: 'delete'
  })
}

// 归档工作流
export function archiveFlow(id) {
  return request({
    url: `/flow/${id}/archive`,
    method: 'post'
  })
}

// 获取节点列表（Mock 数据，后续替换为真实接口）
export function fetchNodes() {
  // TODO: 替换为真实接口
  return Promise.resolve({
    data: [
      {
        id: 'trigger-schedule-once',
        type: 'trigger',
        name: '定时型-单次',
        icon: 'Clock',
        category: 'trigger'
      },
      {
        id: 'trigger-schedule-recurring',
        type: 'trigger',
        name: '定时型-循环',
        icon: 'Refresh',
        category: 'trigger'
      },
      {
        id: 'action-send-email',
        type: 'action',
        name: '发送邮件',
        icon: 'Message',
        category: 'action'
      },
      {
        id: 'action-send-sms',
        type: 'action',
        name: '发送短信',
        icon: 'Phone',
        category: 'action'
      },
      {
        id: 'condition-split',
        type: 'condition',
        name: 'A/B 分流',
        icon: 'Share',
        category: 'condition'
      },
      {
        id: 'condition-segment',
        type: 'condition',
        name: '分群判断',
        icon: 'User',
        category: 'condition'
      }
    ]
  })
}

// 获取短信通道列表
export function getSmsChannels() {
  return request({
    url: '/sms/channels',
    method: 'get'
  })
}

// 测试发送短信
export function testSendSms(data) {
  // data: { phone, content, channel }
  return request({
    url: '/sms/test',
    method: 'post',
    data
  })
}
