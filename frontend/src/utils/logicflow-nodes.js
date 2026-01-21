import { RectNode, RectNodeModel, h } from '@logicflow/core'

// ==================== 进入设置节点 ====================

class EntrySettingsView extends RectNode {
  getShape() {
    const { model } = this.props
    const { x, y, width, height } = model
    const { configured, flowTypeLabel } = model.properties || {}
    
    // 节点主色
    const primaryColor = configured ? '#67C23A' : '#909399'
    const bgColor = configured ? '#f0fff4' : '#fafafa'
    
    return h('g', {}, [
      // 外层阴影效果
      h('rect', {
        x: x - width / 2 + 2,
        y: y - height / 2 + 2,
        width,
        height,
        rx: 12,
        ry: 12,
        fill: 'rgba(0,0,0,0.05)'
      }),
      // 节点主体
      h('rect', {
        x: x - width / 2,
        y: y - height / 2,
        width,
        height,
        rx: 12,
        ry: 12,
        fill: bgColor,
        stroke: primaryColor,
        strokeWidth: 2
      }),
      // 顶部渐变条
      h('rect', {
        x: x - width / 2,
        y: y - height / 2,
        width,
        height: 40,
        rx: 12,
        ry: 12,
        fill: configured 
          ? 'url(#entryGradientConfigured)' 
          : 'url(#entryGradientDefault)'
      }),
      // 遮盖底部圆角
      h('rect', {
        x: x - width / 2,
        y: y - height / 2 + 28,
        width,
        height: 12,
        fill: configured 
          ? '#67C23A'
          : '#a8abb2'
      }),
      // 图标背景
      h('circle', {
        cx: x - width / 2 + 24,
        cy: y - height / 2 + 20,
        r: 14,
        fill: 'rgba(255,255,255,0.3)'
      }),
      // 图标（简化的箭头图形）
      h('path', {
        d: `M${x - width / 2 + 18} ${y - height / 2 + 20} 
            l8 -6 l0 4 l6 0 l0 4 l-6 0 l0 4 z`,
        fill: '#fff'
      }),
      // 标题
      h('text', {
        x: x - width / 2 + 48,
        y: y - height / 2 + 25,
        fontSize: 14,
        fontWeight: 600,
        fill: '#fff'
      }, '进入设置'),
      // 配置状态图标
      configured && h('g', {
        transform: `translate(${x + width / 2 - 28}, ${y - height / 2 + 12})`
      }, [
        h('circle', {
          cx: 8,
          cy: 8,
          r: 10,
          fill: '#fff'
        }),
        h('path', {
          d: 'M4 8 l3 3 l6 -6',
          stroke: '#67C23A',
          strokeWidth: 2,
          fill: 'none',
          strokeLinecap: 'round',
          strokeLinejoin: 'round'
        })
      ]),
      // 内容区域
      h('g', {
        transform: `translate(${x - width / 2 + 16}, ${y - height / 2 + 52})`
      }, configured ? [
        // 已配置状态
        h('text', {
          x: 0,
          y: 0,
          fontSize: 12,
          fill: '#606266'
        }, `类型：${flowTypeLabel || '定时型-单次'}`),
        h('text', {
          x: 0,
          y: 20,
          fontSize: 12,
          fill: '#909399'
        }, '点击查看详细配置')
      ] : [
        // 未配置状态
        h('text', {
          x: 0,
          y: 0,
          fontSize: 12,
          fill: '#909399'
        }, '设置流程类型、进入时间'),
        h('text', {
          x: 0,
          y: 20,
          fontSize: 12,
          fill: '#909399'
        }, '以及受众用户')
      ]),
      // 底部输出连接点
      h('circle', {
        cx: x,
        cy: y + height / 2,
        r: 6,
        fill: '#fff',
        stroke: primaryColor,
        strokeWidth: 2
      }),
      // 渐变定义
      h('defs', {}, [
        h('linearGradient', {
          id: 'entryGradientConfigured',
          x1: '0%',
          y1: '0%',
          x2: '100%',
          y2: '0%'
        }, [
          h('stop', { offset: '0%', stopColor: '#67C23A' }),
          h('stop', { offset: '100%', stopColor: '#85ce61' })
        ]),
        h('linearGradient', {
          id: 'entryGradientDefault',
          x1: '0%',
          y1: '0%',
          x2: '100%',
          y2: '0%'
        }, [
          h('stop', { offset: '0%', stopColor: '#909399' }),
          h('stop', { offset: '100%', stopColor: '#a8abb2' })
        ])
      ])
    ])
  }
}

class EntrySettingsModel extends RectNodeModel {
  initNodeData(data) {
    super.initNodeData(data)
    this.width = 240
    this.height = 100
    this.text.editable = false
  }

  getNodeStyle() {
    const style = super.getNodeStyle()
    style.stroke = 'transparent'
    style.fill = 'transparent'
    return style
  }

  // 设置锚点 - 只有底部输出
  getDefaultAnchor() {
    const { x, y, width, height } = this
    return [
      {
        x,
        y: y + height / 2,
        id: 'bottom',
        type: 'output'
      }
    ]
  }

  // 进入设置节点不能作为连接目标
  getConnectedTargetRules() {
    const rules = super.getConnectedTargetRules()
    rules.push({
      message: '进入设置节点不能作为连接的目标',
      validate: () => false
    })
    return rules
  }
}

// ==================== 延时设置节点 ====================

class DelaySettingsView extends RectNode {
  getShape() {
    const { model } = this.props
    const { x, y, width, height } = model
    const { configured, actionType, delayValue, delayUnit } = model.properties || {}
    
    const primaryColor = configured ? '#E6A23C' : '#909399'
    const bgColor = configured ? '#fdf6ec' : '#fafafa'
    
    // 获取延时描述
    let delayText = '点击配置延时规则'
    if (configured) {
      if (actionType === 'immediate') {
        delayText = '立即发送'
      } else if (actionType === 'no_send') {
        delayText = '不发送'
      } else {
        const unitMap = { minute: '分钟', hour: '小时', day: '天' }
        delayText = `延迟 ${delayValue || 15} ${unitMap[delayUnit] || '分钟'} 后发送`
      }
    }
    
    return h('g', {}, [
      // 外层阴影
      h('rect', {
        x: x - width / 2 + 2,
        y: y - height / 2 + 2,
        width,
        height,
        rx: 12,
        ry: 12,
        fill: 'rgba(0,0,0,0.05)'
      }),
      // 节点主体
      h('rect', {
        x: x - width / 2,
        y: y - height / 2,
        width,
        height,
        rx: 12,
        ry: 12,
        fill: bgColor,
        stroke: primaryColor,
        strokeWidth: 2
      }),
      // 顶部渐变条
      h('rect', {
        x: x - width / 2,
        y: y - height / 2,
        width,
        height: 40,
        rx: 12,
        ry: 12,
        fill: configured ? 'url(#delayGradientConfigured)' : 'url(#delayGradientDefault)'
      }),
      h('rect', {
        x: x - width / 2,
        y: y - height / 2 + 28,
        width,
        height: 12,
        fill: configured ? '#E6A23C' : '#a8abb2'
      }),
      // 图标背景
      h('circle', {
        cx: x - width / 2 + 24,
        cy: y - height / 2 + 20,
        r: 14,
        fill: 'rgba(255,255,255,0.3)'
      }),
      // 时钟图标
      h('circle', {
        cx: x - width / 2 + 24,
        cy: y - height / 2 + 20,
        r: 8,
        fill: 'none',
        stroke: '#fff',
        strokeWidth: 2
      }),
      h('path', {
        d: `M${x - width / 2 + 24} ${y - height / 2 + 15} v5 h4`,
        stroke: '#fff',
        strokeWidth: 2,
        fill: 'none',
        strokeLinecap: 'round'
      }),
      // 标题
      h('text', {
        x: x - width / 2 + 48,
        y: y - height / 2 + 25,
        fontSize: 14,
        fontWeight: 600,
        fill: '#fff'
      }, '延时设置'),
      // 配置状态图标
      configured && h('g', {
        transform: `translate(${x + width / 2 - 28}, ${y - height / 2 + 12})`
      }, [
        h('circle', { cx: 8, cy: 8, r: 10, fill: '#fff' }),
        h('path', {
          d: 'M4 8 l3 3 l6 -6',
          stroke: '#E6A23C',
          strokeWidth: 2,
          fill: 'none',
          strokeLinecap: 'round',
          strokeLinejoin: 'round'
        })
      ]),
      // 内容区域
      h('text', {
        x: x - width / 2 + 16,
        y: y - height / 2 + 60,
        fontSize: 12,
        fill: configured ? '#606266' : '#909399'
      }, delayText),
      // 顶部输入连接点
      h('circle', {
        cx: x,
        cy: y - height / 2,
        r: 6,
        fill: '#fff',
        stroke: primaryColor,
        strokeWidth: 2
      }),
      // 底部输出连接点
      h('circle', {
        cx: x,
        cy: y + height / 2,
        r: 6,
        fill: '#fff',
        stroke: primaryColor,
        strokeWidth: 2
      }),
      // 渐变定义
      h('defs', {}, [
        h('linearGradient', { id: 'delayGradientConfigured', x1: '0%', y1: '0%', x2: '100%', y2: '0%' }, [
          h('stop', { offset: '0%', stopColor: '#E6A23C' }),
          h('stop', { offset: '100%', stopColor: '#F5BA4F' })
        ]),
        h('linearGradient', { id: 'delayGradientDefault', x1: '0%', y1: '0%', x2: '100%', y2: '0%' }, [
          h('stop', { offset: '0%', stopColor: '#909399' }),
          h('stop', { offset: '100%', stopColor: '#a8abb2' })
        ])
      ])
    ])
  }
}

class DelaySettingsModel extends RectNodeModel {
  initNodeData(data) {
    super.initNodeData(data)
    this.width = 240
    this.height = 80
    this.text.editable = false
  }

  getNodeStyle() {
    const style = super.getNodeStyle()
    style.stroke = 'transparent'
    style.fill = 'transparent'
    return style
  }

  getDefaultAnchor() {
    const { x, y, height } = this
    return [
      { x, y: y - height / 2, id: 'top', type: 'input' },
      { x, y: y + height / 2, id: 'bottom', type: 'output' }
    ]
  }
}

// ==================== 短信通知节点 ====================

class SmsNotificationView extends RectNode {
  getShape() {
    const { model } = this.props
    const { x, y, width, height } = model
    const { configured, channel } = model.properties || {}
    
    const primaryColor = configured ? '#409EFF' : '#909399'
    const bgColor = configured ? '#ecf5ff' : '#fafafa'
    
    const channelMap = {
      aliyun: '阿里云短信',
      tencent: '腾讯云短信',
      mengwang: '梦网云短信',
      xiaomi: '小米推送'
    }
    const channelText = configured ? (channelMap[channel] || '短信通道') : '点击配置短信内容'
    
    return h('g', {}, [
      // 外层阴影
      h('rect', {
        x: x - width / 2 + 2,
        y: y - height / 2 + 2,
        width,
        height,
        rx: 12,
        ry: 12,
        fill: 'rgba(0,0,0,0.05)'
      }),
      // 节点主体
      h('rect', {
        x: x - width / 2,
        y: y - height / 2,
        width,
        height,
        rx: 12,
        ry: 12,
        fill: bgColor,
        stroke: primaryColor,
        strokeWidth: 2
      }),
      // 顶部渐变条
      h('rect', {
        x: x - width / 2,
        y: y - height / 2,
        width,
        height: 40,
        rx: 12,
        ry: 12,
        fill: configured ? 'url(#smsGradientConfigured)' : 'url(#smsGradientDefault)'
      }),
      h('rect', {
        x: x - width / 2,
        y: y - height / 2 + 28,
        width,
        height: 12,
        fill: configured ? '#409EFF' : '#a8abb2'
      }),
      // 图标背景
      h('circle', {
        cx: x - width / 2 + 24,
        cy: y - height / 2 + 20,
        r: 14,
        fill: 'rgba(255,255,255,0.3)'
      }),
      // 短信图标
      h('rect', {
        x: x - width / 2 + 16,
        y: y - height / 2 + 13,
        width: 16,
        height: 12,
        rx: 2,
        fill: 'none',
        stroke: '#fff',
        strokeWidth: 2
      }),
      h('path', {
        d: `M${x - width / 2 + 16} ${y - height / 2 + 15} l8 5 l8 -5`,
        stroke: '#fff',
        strokeWidth: 2,
        fill: 'none',
        strokeLinecap: 'round',
        strokeLinejoin: 'round'
      }),
      // 标题
      h('text', {
        x: x - width / 2 + 48,
        y: y - height / 2 + 25,
        fontSize: 14,
        fontWeight: 600,
        fill: '#fff'
      }, '短信通知'),
      // 配置状态图标
      configured && h('g', {
        transform: `translate(${x + width / 2 - 28}, ${y - height / 2 + 12})`
      }, [
        h('circle', { cx: 8, cy: 8, r: 10, fill: '#fff' }),
        h('path', {
          d: 'M4 8 l3 3 l6 -6',
          stroke: '#409EFF',
          strokeWidth: 2,
          fill: 'none',
          strokeLinecap: 'round',
          strokeLinejoin: 'round'
        })
      ]),
      // 内容区域
      h('text', {
        x: x - width / 2 + 16,
        y: y - height / 2 + 60,
        fontSize: 12,
        fill: configured ? '#606266' : '#909399'
      }, channelText),
      // 顶部输入连接点
      h('circle', {
        cx: x,
        cy: y - height / 2,
        r: 6,
        fill: '#fff',
        stroke: primaryColor,
        strokeWidth: 2
      }),
      // 底部输出连接点
      h('circle', {
        cx: x,
        cy: y + height / 2,
        r: 6,
        fill: '#fff',
        stroke: primaryColor,
        strokeWidth: 2
      }),
      // 渐变定义
      h('defs', {}, [
        h('linearGradient', { id: 'smsGradientConfigured', x1: '0%', y1: '0%', x2: '100%', y2: '0%' }, [
          h('stop', { offset: '0%', stopColor: '#409EFF' }),
          h('stop', { offset: '100%', stopColor: '#66b1ff' })
        ]),
        h('linearGradient', { id: 'smsGradientDefault', x1: '0%', y1: '0%', x2: '100%', y2: '0%' }, [
          h('stop', { offset: '0%', stopColor: '#909399' }),
          h('stop', { offset: '100%', stopColor: '#a8abb2' })
        ])
      ])
    ])
  }
}

class SmsNotificationModel extends RectNodeModel {
  initNodeData(data) {
    super.initNodeData(data)
    this.width = 240
    this.height = 80
    this.text.editable = false
  }

  getNodeStyle() {
    const style = super.getNodeStyle()
    style.stroke = 'transparent'
    style.fill = 'transparent'
    return style
  }

  getDefaultAnchor() {
    const { x, y, height } = this
    return [
      { x, y: y - height / 2, id: 'top', type: 'input' },
      { x, y: y + height / 2, id: 'bottom', type: 'output' }
    ]
  }
}

// ==================== 通用节点 ====================

class CustomNodeView extends RectNode {
  getShape() {
    const { model } = this.props
    const { x, y, width, height } = model
    const style = model.getNodeStyle()
    const nodeName = model.properties?.name || model.data?.metadata?.name || '节点'
    const summary = model.properties?.summary || ''
    
    return h('g', {}, [
      // 节点主体
      h('rect', {
        ...style,
        x: x - width / 2,
        y: y - height / 2,
        width,
        height,
        rx: 8,
        ry: 8
      }),
      // 顶部区域（图标 + 名称）
      h('g', {
        transform: `translate(${x - width / 2 + 10}, ${y - height / 2 + 15})`
      }, [
        // 图标占位
        h('rect', {
          x: 0,
          y: 0,
          width: 20,
          height: 20,
          fill: '#67C23A',
          rx: 4
        }),
        // 节点名称
        h('text', {
          x: 30,
          y: 15,
          fontSize: 14,
          fill: '#303133',
          fontWeight: 500
        }, nodeName)
      ]),
      // 中间状态摘要
      h('text', {
        x,
        y: y + 5,
        fontSize: 12,
        fill: '#909399',
        textAnchor: 'middle'
      }, summary),
      // 底部连接点（输出）
      h('circle', {
        cx: x,
        cy: y + height / 2 - 5,
        r: 5,
        fill: '#67C23A',
        stroke: '#fff',
        strokeWidth: 2
      })
    ])
  }
}

class CustomNodeModel extends RectNodeModel {
  initNodeData(data) {
    super.initNodeData(data)
    this.width = 200
    this.height = 100
    this.radius = 8
    
    // 设置连接点
    const anchors = []
    // 顶部输入点
    if (!this.properties?.isStart) {
      anchors.push({
        x: this.x,
        y: this.y - this.height / 2,
        id: 'top',
        type: 'input'
      })
    }
    // 底部输出点
    anchors.push({
      x: this.x,
      y: this.y + this.height / 2,
      id: 'bottom',
      type: 'output'
    })
    this.setAnchors(anchors)
  }

  getNodeStyle() {
    const style = super.getNodeStyle()
    style.stroke = '#67C23A'
    style.strokeWidth = 2
    style.fill = '#fff'
    return style
  }

  getConnectedTargetRules() {
    const rules = super.getConnectedTargetRules()
    if (this.properties?.isStart) {
      rules.push({
        message: '起始节点不能作为连接的目标',
        validate: (sourceNode, targetNode) => {
          return targetNode.id !== this.id
        }
      })
    }
    return rules
  }

  getConnectedSourceRules() {
    const rules = super.getConnectedSourceRules()
    rules.push({
      message: '一个输出锚点不允许直接连接多个下游节点',
      validate: (sourceNode, targetNode, sourceAnchor, targetAnchor) => {
        const graphData = this.graphModel?.graphData
        if (graphData && graphData.edges) {
          const existingEdges = graphData.edges.filter(
            edge => edge.sourceNodeId === sourceNode.id
          )
          if (existingEdges.length > 0) {
            const sourceType = sourceNode.properties?.type || sourceNode.type || ''
            const allowedTypes = ['condition-split', 'condition-segment']
            if (!allowedTypes.includes(sourceType)) {
              return false
            }
          }
        }
        return true
      }
    })
    return rules
  }
}

// ==================== 注册函数 ====================

// 注册进入设置节点
export function registerEntryNode(lf) {
  lf.register({
    type: 'entry-settings',
    view: EntrySettingsView,
    model: EntrySettingsModel
  })
}

// 注册延时设置节点
export function registerDelayNode(lf) {
  lf.register({
    type: 'delay-settings',
    view: DelaySettingsView,
    model: DelaySettingsModel
  })
}

// 注册短信通知节点
export function registerSmsNode(lf) {
  lf.register({
    type: 'sms-notification',
    view: SmsNotificationView,
    model: SmsNotificationModel
  })
}

// 注册所有自定义节点
export function registerAllNodes(lf) {
  registerEntryNode(lf)
  registerDelayNode(lf)
  registerSmsNode(lf)
}

// 创建自定义节点配置
export function createCustomNode() {
  return {
    type: 'flowNode',
    view: CustomNodeView,
    model: CustomNodeModel
  }
}

// 创建起始节点配置
export function createStartNode() {
  return {
    type: 'startNode',
    view: CustomNodeView,
    model: CustomNodeModel
  }
}
