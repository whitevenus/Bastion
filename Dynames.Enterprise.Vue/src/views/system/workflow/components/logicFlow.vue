<template>
  <div class="logic-flow-container">
    <div ref="container" class="logic-flow-wrapper"></div>
  </div>
</template>

<script>
import LogicFlow from '@logicflow/core';
import { RectNode, RectNodeModel, h } from '@logicflow/core';
import { DndPanel, Control, Menu, MiniMap, Snapshot } from '@logicflow/extension';
import "@logicflow/core/lib/style/index.css";
import '@logicflow/extension/lib/style/index.css'
//import registerPolyline from './registerPolyline';
// 导入本地图片资源
import startIcon from '@/assets/icon/start.png';
import endIcon from '@/assets/icon/end.png';
import emailIcon from '@/assets/icon/email.png';
import duanxinIcon from '@/assets/icon/duanxin.png';
import wechatIcon from '@/assets/icon/wechat.png';
import dingyueIcon from '@/assets/icon/dingyue.png';
import gongzhongIcon from '@/assets/icon/gongzhong.png';
import quanIcon from '@/assets/icon/quan.png';
import userIcon from '@/assets/icon/user.png';

// 自定义图片节点基类
class CustomImageNodeModel extends RectNodeModel {
  setAttributes() {
    const { width, height, radius } = this.properties || {};
    if (width) {
      this.width = width;
    }
    if (height) {
      this.height = height;
    }
    if (radius) {
      this.radius = radius;
    }
  }
}

class CustomImageNode extends RectNode {
  getImageHref() {
    return '';
  }
  getShape() {
    const { model } = this.props;
    const { x, y, width, height, radius } = model;
    const style = model.getNodeStyle();
    const href = this.getImageHref();
    return h('g', {}, [
      //h('rect', {
      //  ...style,
      //  x: x - width / 2,
      //  y: y - height / 2,
      //  width,
      //  height,
      //  rx: radius,
      //  ry: radius,
      //}),
      h('image', {
         ...style,
        href,
        width,
        height,
        x: x - width / 2,
        y: y - height / 2,
        preserveAspectRatio: 'none meet',
      }),
    ]);
  }
}

// 通用节点模型，支持通过 properties 设置默认文本
class NodeModel extends CustomImageNodeModel {
  constructor(data, graphModel) {
    super(data, graphModel);
  }

  initNodeData(data) {
    super.initNodeData(data);
    this.width = 50;
    this.height = 50;
    this.radius = 5;
    // 设置文本位置在节点下方
    this.text.x = data.x || this.x || 0;
    this.text.y = (data.y || this.y || 0) + this.height / 2 + 12; // 节点高度的一半 + 15px 间距
  }

  setAttributes() {
    super.setAttributes();
    // 确保尺寸设置
    if (!this.width) this.width = 50;
    if (!this.height) this.height = 50;
    if (!this.radius) this.radius = 5;
  }
}

class StartNodeView extends CustomImageNode {
  getImageHref() {
    return startIcon;
  }
}

const StartNode = {
  type: 'start',
  view: StartNodeView,
  model: NodeModel,
};


class EndNodeView extends CustomImageNode {
  getImageHref() {
    return endIcon;
  }
}

const EndNode = {
  type: 'end',
  view: EndNodeView,
  model: NodeModel,
};

class EmailNodeView extends CustomImageNode {
  getImageHref() {
    return emailIcon;
  }
}

const EmailNode = {
  type: '2',
  view: EmailNodeView,
  model: NodeModel,
};

// 短信节点
class DuanxinNodeView extends CustomImageNode {
  getImageHref() {
    return duanxinIcon;
  }
}

const DuanxinNode = {
  type: '1',
  view: DuanxinNodeView,
  model: NodeModel,
};

// 塞券节点
class QuanNodeView extends CustomImageNode {
  getImageHref() {
    return quanIcon;
  }
}

const QuanNode = {
  type: '4',
  view: QuanNodeView,
  model: NodeModel,
};

// 企业微信节点
class WechatNodeView extends CustomImageNode {
  getImageHref() {
    return wechatIcon;
  }
}

const WechatNode = {
  type: '5',
  view: WechatNodeView,
  model: NodeModel,
};

// 公众号节点
class GongzhongNodeView extends CustomImageNode {
  getImageHref() {
    return gongzhongIcon;
  }
}

const GongzhongNode = {
  type: '8',
  view: GongzhongNodeView,
  model: NodeModel,
};

// 订阅号节点
class DingyueNodeView extends CustomImageNode {
  getImageHref() {
    return dingyueIcon;
  }
}

const DingyueNode = {
  type: '6',
  view: DingyueNodeView,
  model: NodeModel,
};

// 异常节点
class ErrorNodeView extends CustomImageNode {
  getImageHref() {
    return userIcon;
  }
}

const UserNode = {
  type: 'user',
  view: ErrorNodeView,
  model: NodeModel,
};


export default {
  name: 'LogicFlowComponent',
  props: {
    data: {
      type: Object,
      default: () => ({})
    },
    plugins: {
      type: Array,
      default: () => ['DndPanel', 'Control', 'Menu', 'MiniMap', 'Snapshot']
    }
  },
  data() {
    return {
      lf: null
    };
  },
  mounted() {
    this.$nextTick(() => {
      this.initLogicFlow();
    });
  },
  beforeDestroy() {
    if (this.lf) {
      // 清理插件和事件监听
      this.lf.off('node:click');
      this.lf.off('edge:click');
      this.lf.off('blank:click');
      this.lf.off('connection:not-allowed');
      this.lf = null;
    }
  },
  watch: {
    data: {
      handler(newData) {
        if (this.lf && newData) {
          this.lf.render(newData);
        }
      },
      deep: true
    }
  },
  methods: {
    initLogicFlow() {
      if (!this.$refs.container) {
        console.error('LogicFlow container not found');
        return;
      }

      // 插件映射
      const pluginMap = {
        DndPanel,
        Control,
        Menu,
        MiniMap,
        Snapshot
      };

      // 根据 props 中的 plugins 配置加载插件
      const enabledPlugins = this.plugins
        .filter(name => pluginMap[name])
        .map(name => pluginMap[name]);

      const defaultOptions = {
        width: '100%',
        container: this.$refs.container,
        grid: {
          size: 10,
          visible: true
        },
        background: {
          backgroundColor: '#f7f9ff'
        },
        keyboard: {
          enabled: true
        },
        style: {
          rect: {
            rx: 5,
            ry: 5,
            strokeWidth: 2,
            fill: '#f5f5f5',
            stroke: '#666',
          },
          circle: {
            r: 30,
            strokeWidth: 2,
            fill: '#f5f5f5',
            stroke: '#666',
          },
          ellipse: {
            fill: '#dae8fc',
            stroke: '#6c8ebf',
          },
          polygon: {
            fill: '#d5e8d4',
            stroke: '#82b366',
          },
          diamond: {
            fill: '#ffe6cc',
            stroke: '#d79b00',
          },
          text: {
            color: '#b85450',
            fontSize: 12,
          },
        },
        plugins: enabledPlugins,
      };

      this.lf = new LogicFlow(defaultOptions);

      // 注册自定义节点
      this.lf.register(StartNode);
      this.lf.register(EndNode);
      this.lf.register(EmailNode);
      this.lf.register(DuanxinNode);
      this.lf.register(QuanNode);
      this.lf.register(WechatNode);
      this.lf.register(GongzhongNode);
      this.lf.register(DingyueNode);
      this.lf.register(UserNode);
      //registerPolyline(this.lf);
      // 配置插件
      this.$nextTick(() => {
        // 配置拖拽面板（如果启用了 DndPanel）
        if (this.plugins.includes('DndPanel') && this.lf && this.lf.extension && this.lf.extension.dndPanel) {
          // 当前 LogicFlow DndPanel 只支持一维数组，这里用“分组标题 + 普通节点”的方式模拟分组
          this.lf.extension.dndPanel.setPatternItems([
            // 系统组
            {
              label: '系统',
              className: 'lf-dnd-group-title',
              disabled: true,
            },
            {
              type: 'start',
              label: '开始',
              text: '开始',
              icon: startIcon,
            },
            {
              type: 'end',
              label: '结束',
              text: '结束',
              icon: endIcon,
            },
            {
              type: 'user',
              label: '人群',
              text: '人群',
              icon: userIcon,
              action: 1,
            },
            // 权益组
            {
              label: '权益',
              className: 'lf-dnd-group-title',
              disabled: true,
            },
            {
              type: '4',
              label: '塞券',
              text: '塞券',
              icon: quanIcon,
            },

            // 渠道组
            {
              label: '渠道',
              className: 'lf-dnd-group-title',
              disabled: true,
            },
            {
              type: '1',
              label: '短信',
              text: '短信',
              icon: duanxinIcon,
            },
            {
              type: '5',
              label: '企业微信1v1',
              text: '企业微信1v1',
              icon: wechatIcon,
            },
            {
              type: '2',
              label: '邮件',
              text: '邮件',
              icon: emailIcon,
            },
            {
              type: '8',
              label: '公众号消息',
              text: '公众号消息',
              icon: gongzhongIcon,
            },
            {
              type: '6',
              label: '订阅号消息',
              text: '订阅号消息',
              icon: dingyueIcon,
            },
          ]);
        }

        // 配置小地图（如果启用了 MiniMap）
        if (this.plugins.includes('MiniMap') && this.lf && this.lf.extension && this.lf.extension.miniMap) {
          // MiniMap 会自动显示在右下角，可以配置样式
          console.log('MiniMap 已启用');
        }

        // 配置快照（如果启用了 Snapshot）
        if (this.plugins.includes('Snapshot') && this.lf && this.lf.extension && this.lf.extension.snapshot) {
          // Snapshot 插件已启用，可以通过 lf.getSnapshot() 获取快照
          console.log('Snapshot 已启用');
        }
      });

      // 如果有初始数据，则渲染
      if (this.data && (this.data.nodes || this.data.edges)) {
        this.lf.render(this.data);
      }

      // 注册事件监听
      this.lf.on('node:click', (data) => {
        this.$emit('node-click', data);
      });

      this.lf.on('edge:click', (data) => {
        this.$emit('edge-click', data);
      });

      this.lf.on('blank:click', () => {
        this.$emit('blank-click');
      });

      this.lf.on('node:dnd-add', (data) => {
        this.$emit('node-add', data);
      });

      this.lf.on('connection:not-allowed', (data) => {
        this.$emit('connection-not-allowed', data);
      });

      // 将 lf 实例暴露给父组件
      this.$emit('ready', this.lf);
    },
  }
};
</script>

<style scoped lang="less">
.logic-flow-container {
  width: 100%;
  height: 100%;
}

.logic-flow-wrapper {
  width: 100%;
  height: 100%;
  min-height: 500px;
}
/deep/ .lf-dnd-shape {
  background-size: contain;
}

// 拖拽面板两列布局
/deep/ .lf-dndpanel {
  display: flex;
  flex-wrap: wrap;
  padding: 8px 4px 18px;
  width: 130px;
}

/deep/ .lf-dndpanel .lf-dnd-item {
  width: 50%;
  box-sizing: border-box;
  font-size: 12px;
  margin-top: 3px;
}

// 分组标题：独占一行，仅显示文字
/deep/ .lf-dndpanel .lf-dnd-item.lf-dnd-group-title {
  width: 100%;
  cursor: default;
  font-size: 14px;
}

/deep/ .lf-dndpanel .lf-dnd-item.lf-dnd-group-title .lf-dnd-shape {
  display: none;
}

/deep/ .lf-dndpanel .lf-dnd-item.lf-dnd-group-title .lf-dnd-text {
  padding: 10px 10px 6px;
  text-align: left;
  font-weight: 600;
  color: #666;
  border-bottom: 1px solid #ccc;
  margin-bottom: 6px;
}
</style>

