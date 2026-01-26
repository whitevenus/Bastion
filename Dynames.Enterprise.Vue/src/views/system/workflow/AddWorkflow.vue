<template>
  <div>
    <a-page-header style="width: 105%; margin-left: -20px" title="">
      <template slot="tags">
        <a-breadcrumb>
          <a-breadcrumb-item href="">
            <a-icon type="setting" />
            <span>系统设置</span>
          </a-breadcrumb-item>
          <a-breadcrumb-item href="">
            <a-icon type="apartment" />
            <span>流程画布</span>
          </a-breadcrumb-item>
        </a-breadcrumb>
      </template>
    </a-page-header>
    <div class="page-title" style="margin-bottom: 20px">
      流程画布
    </div>

    <a-card>
      <div class="toolbar">
        <a-space wrap>
          <a-button @click="goBack" icon="arrow-left">返回</a-button>
          <!--<a-button @click="viewData" icon="eye">查看数据</a-button>-->
          <a-button @click="getSnapshot" icon="camera">生成图片</a-button>
          <a-button @click="createUserGroup" icon="user-add">创建人群</a-button>
          <a-button @click="executeWorkflow" icon="play-circle">立即执行</a-button>
          <a-button type="primary" @click="saveWorkflow" icon="save">保存</a-button>
        </a-space>
      </div>
      <div class="logic-flow-content">
        <logic-flow
          ref="logicFlowRef"
          :data="graphData"
          :plugins="enabledPlugins"
          @ready="onLogicFlowReady"
          @node-click="onNodeClick"
          @node-add="onNodeAdd"
          @edge-click="onEdgeClick"
          @blank-click="onBlankClick"
        />
      </div>
    </a-card>

    <!-- 查看数据弹窗 -->
    <a-modal
      title="查看数据"
      :visible="dataViewVisible"
      width="800px"
      :footer="null"
      @cancel="closeDataView"
    >
      <div class="data-view-content">
        <pre class="data-json">{{ formattedData }}</pre>
      </div>
    </a-modal>
    <!-- 策略信息弹窗 -->
    <strategy-push-drawer
      ref="strategyPushDrawerRef"
      title="开始"
      :hiddenCancelButton="true"
      @confirm="onStrategyConfirm"
    />
    <!-- 投放类型弹窗 -->
    <ActionDrawer
      :strategyAction="strategyAction"
      ref="actionMgtRef"
      :mode="actionMode"
      :editData="actionMgtEditData"
      :startNodeStrategyType="startNodeStrategyType"
      :ifUsecaseSegment="1"
      @confirm="onActionConfirm"
    />
    <!-- 人群节点弹窗 -->
    <UserGroupDrawer
      ref="userGroupDrawerRef"
      @confirm="onUserGroupConfirm"
    />
  </div>
</template>

<script>
import LogicFlow from './components/logicFlow.vue';
import ActionDrawer from './components/ActionDrawer.vue';
import StrategyPushDrawer from "./components/StrategyPushDrawer.vue";
import UserGroupDrawer from "./components/UserGroupDrawer.vue";

export default {
  name: 'AddWorkflow',
  components: {
    LogicFlow,
    ActionDrawer,
    StrategyPushDrawer,
    UserGroupDrawer,
  },
  data() {
    return {
      lf: null,
      selectedInfo: null,
      graphData: {
        nodes: [],
        edges: []
      },
      isInitializingStartNode: true,
      editingNodeId: null,
      enabledPlugins: ['DndPanel', 'Control', 'Menu', 'MiniMap', 'Snapshot'],
      nodeIdCounter: 4,
      // 数据查看弹窗相关
      dataViewVisible: false,
      formattedData: '',
      // 投放
      strategyAction: {
        strategy_id: null,
        action_type: 1,
        action_name: "塞券",
        channel_id: "2",
        channel_name: "Email",
        detail_id: null,
        detail_name: "",
        push_time: "",
      },
      actionMode: 'add',
      actionMgtEditData: {},
      startNodeStrategyType: null, // 开始节点的投放周期类型
    };
  },
  methods: {
    goBack() {
      // 返回到工作流列表页
      this.$router.push('/system/workflow');
    },
    onLogicFlowReady(lf) {
      this.lf = lf;
      console.log('LogicFlow 初始化完成', lf);
    },
    onNodeClick({ data }) {
      this.handleNodeAction(data);
    },
    onNodeAdd({ data }) {
      console.log('节点拖拽添加:', data);
    },
    handleNodeAction(data) {
      this.selectedInfo = {
        type: 'node',
        data: data,
      };
      console.log('处理节点动作:', data);

      // 根据节点类型判断
      this.editingNodeId = data.id;
      if (data.type === 'start') {
        // 开始节点，打开编辑抽屉
        if (data.properties && data.properties.strategy_name) {
          this.$refs.strategyPushDrawerRef.show(data.properties || {}, 'edit');
        } else {
          this.$refs.strategyPushDrawerRef.show(null, 'add');
        }
      } else if (data.type === 'user') {
        // 人群节点，打开人群选择抽屉
        const props = data.properties || {};
        this.$nextTick(() => {
          this.$refs.userGroupDrawerRef &&
            this.$refs.userGroupDrawerRef.show({
              segment_id: props.segment_id,
              segment_name: props.segment_name,
              user_total_count: props.user_total_count,
            });
        });
      } else if (['1', '2', '4', '5', '6', '8'].includes(data.type)) {
        // 其他行为节点，打开 Action 弹窗
        this.actionMode = (data.properties && data.properties.action_type) ? 'edit' : 'add';
        this.actionMgtEditData = data.properties || {};
        // 获取开始节点的投放周期类型
        const startNode = this.lf.getGraphData().nodes.find(node => node.type === 'start');
        this.startNodeStrategyType = startNode && startNode.properties ? startNode.properties.strategy_type : null;
        this.$nextTick(() => {
          this.$refs.actionMgtRef.showModal(this.actionMode, data);
        });
      }
    },
    onEdgeClick(data) {
      this.selectedInfo = {
        type: 'edge',
        data: data
      };
      console.log('连线点击:', data);
    },
    onBlankClick() {
      this.selectedInfo = null;
      console.log('空白区域点击');
    },
    viewData() {
      if (!this.lf) return;
      const data = this.lf.getGraphData();
      this.formattedData = JSON.stringify(data, null, 2);
      this.dataViewVisible = true;
    },
    closeDataView() {
      this.dataViewVisible = false;
    },
    // 生成快照
    getSnapshot() {
      if (!this.lf) return;

      try {
        // 检查是否有 Snapshot 插件
        if (this.lf.extension && this.lf.extension.snapshot) {
          const snapshot = this.lf.getSnapshot();

          // 创建下载链接
          const link = document.createElement('a');
          link.href = snapshot;
          link.download = `logicflow-snapshot-${Date.now()}.png`;
          document.body.appendChild(link);
          link.click();
          document.body.removeChild(link);

          this.$message.success('快照生成成功');
        } else {
          // 如果没有 Snapshot 插件，使用 canvas 方式生成
          const canvas = this.lf.getCanvasElement();
          if (canvas) {
            const dataURL = canvas.toDataURL('image/png');
            const link = document.createElement('a');
            link.href = dataURL;
            link.download = `logicflow-snapshot-${Date.now()}.png`;
            document.body.appendChild(link);
            link.click();
            document.body.removeChild(link);
            this.$message.success('快照生成成功');
          } else {
            this.$message.warning('无法生成快照');
          }
        }
      } catch (error) {
        console.error('生成快照失败:', error);
        this.$message.error('生成快照失败');
      }
    },
    // 创建人群
    createUserGroup() {
      // 在新标签页中打开创建人群页面
      //this.$router.push('/audience/addUserGroup');
      const route = this.$router.resolve({ path: '/audience/addUserGroup' });
      window.open(route.href, '_blank');
    },
    // 立即执行工作流
    executeWorkflow() {
      if (!this.lf) {
        this.$message.warning('流程画布未初始化');
        return;
      }

      const graphData = this.lf.getGraphData();

      // 检查是否有开始节点
      const startNode = graphData.nodes.find(node => node.type === 'start');
      if (!startNode) {
        this.$message.warning('请先添加开始节点');
        return;
      }

      // 检查开始节点是否配置完整
      if (!startNode.properties || !startNode.properties.strategy_name) {
        this.$message.warning('请先配置开始节点的策略信息');
        return;
      }

      // 检查是否有行为节点
      const actionNodes = graphData.nodes.filter(node =>
        ['duanxin', 'email', 'quan', 'wechat', 'gongzhong', 'dingyue'].includes(node.type) ||
        (node.properties && node.properties.action_type)
      );

      if (actionNodes.length === 0) {
        this.$message.warning('请至少添加一个行为节点');
        return;
      }

      // 检查行为节点是否都配置完整
      const unconfiguredNodes = actionNodes.filter(node =>
        !node.properties || !node.properties.action_type
      );

      if (unconfiguredNodes.length > 0) {
        this.$message.warning('请完成所有行为节点的配置');
        return;
      }

      // 执行工作流
      this.$message.success('工作流执行成功！');
      console.log('执行工作流数据:', graphData);
    },
    // 保存工作流
    saveWorkflow() {
      this.$message.info('功能开发中，敬请期待');
    },
    // 处理策略抽屉确认事件
    onStrategyConfirm(properties) {
      const drawerRef = this.$refs.strategyPushDrawerRef;
      if (this.editingNodeId) {
        // 更新现有节点属性
        this.lf.setProperties(this.editingNodeId, properties);
        this.editingNodeId = null;
        this.$message.success('节点信息已更新');
        drawerRef.visible = false;
        drawerRef.loading = false;
      }
    },
    // 处理Action弹窗确认事件
    onActionConfirm(payload) {
      if (this.editingNodeId) {
        this.lf.setProperties(this.editingNodeId, payload);
        this.editingNodeId = null;
        this.$message.success('信息已绑定到节点');
      }
    },
    // 处理人群弹窗确认事件
    onUserGroupConfirm(properties) {
      if (!this.lf || !this.editingNodeId) return;

      // 通过 setProperties 写入节点属性
      this.lf.setProperties(this.editingNodeId, properties);
      // 如果有策略名称，更新节点展示文本
      if (properties.segment_name) {
        this.lf.updateText(this.editingNodeId, `${properties.segment_name}(${properties.user_total_count})`);
      }

      this.editingNodeId = null;
      this.$message.success('人群已绑定到节点');
    }
  }
};
</script>

<style scoped lang="less">
.page-title {
  font-size: 20px;
  font-weight: bold;
}

.toolbar {
  margin-bottom: 10px;
}

.logic-flow-content {
  width: 100%;
  height: calc(100vh - 350px);
  border: 1px solid #d9d9d9;
  border-radius: 4px;
  overflow: hidden;
  position: relative;
  background: #fff;
}

.data-view-content {
  .data-json {
    margin: 0;
    padding: 16px;
    background: #f5f5f5;
    border: 1px solid #d9d9d9;
    border-radius: 4px;
    font-size: 12px;
    font-family: 'Monaco', 'Menlo', 'Ubuntu Mono', 'Consolas', 'source-code-pro', monospace;
    line-height: 1.6;
    max-height: 500px;
    overflow: auto;
    white-space: pre-wrap;
    word-wrap: break-word;
  }
}
</style>

