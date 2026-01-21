from datetime import datetime
from typing import List, Optional
from app.service.domain.named_entity import NamedEntity, NamedEntityInContext




class Flow(NamedEntity):
    tags: Optional[List[str]] = ["General"]
    lock: bool = False
    type: str
    timestamp: Optional[datetime] = None
    deploy_timestamp: Optional[datetime] = None
    file_name: Optional[str] = None

    def arrange_nodes(self):
        if self.flowGraph is not None:
            targets = {edge.target for edge in self.flowGraph.edges}
            starting_nodes = [node for node in self.flowGraph.nodes if node.id not in targets]

            start_at = [0, 0]
            for starting_node in starting_nodes:
                node_to_distance_map = self.flowGraph.traverse_graph_for_distances(start_at_id=starting_node.id)

                for node_id in node_to_distance_map:
                    node = self.flowGraph.get_node_by_id(node_id)
                    node.position.y = start_at[1] + 150 * node_to_distance_map[node_id]

                distance_to_nodes_map = {}
                for node_id in node_to_distance_map:
                    if node_to_distance_map[node_id] not in distance_to_nodes_map:
                        distance_to_nodes_map[node_to_distance_map[node_id]] = []
                    distance_to_nodes_map[node_to_distance_map[node_id]].append(node_id)

                for node_ids in distance_to_nodes_map.values():
                    nodes = [self.flowGraph.get_node_by_id(node_id) for node_id in node_ids]
                    row_center = start_at[0] - 200 * len(nodes) + 250
                    for node in nodes:
                        node.position.x = row_center - node.data.metadata.width // 2
                        row_center += node.data.metadata.width

                start_at[0] += len(max(distance_to_nodes_map.values(), key=len)) * 200

    # def get_empty_workflow_record(self, type: str) -> 'FlowRecord':

    #     return FlowRecord(
    #         id=self.id,
    #         timestamp=now_in_utc(),
    #         description=self.description,
    #         name=self.name,
    #         tags=self.tags,
    #         lock=self.lock,
    #         type=type
    #     )

    # @staticmethod
    # def from_workflow_record(record: 'FlowRecord') -> Optional['Flow']:

    #     if 'type' not in record.draft:
    #         record.draft['type'] = record.type

    #     flow = Flow(**record.draft)
    #     flow.deploy_timestamp = record.deploy_timestamp
    #     flow.timestamp = record.timestamp
    #     flow.file_name = record.file_name
    #     flow.id = record.id

    #     if not flow.timestamp:
    #         flow.timestamp = now_in_utc()

    #     return flow

    # @staticmethod
    # def new(id: str = None) -> 'Flow':
    #     return Flow(
    #         id=str(uuid.uuid4()) if id is None else id,
    #         timestamp=now_in_utc(),
    #         name="Empty",
    #         wf_schema=FlowSchema(version=str(tracardi.version)),
    #         flowGraph=FlowGraphData(nodes=[], edges=[]),
    #         type='collection'
    #     )

    # @staticmethod
    # def build(name: str, description: str = None, id=None, lock=False, tags=None, type='collection') -> 'Flow':
    #     if tags is None:
    #         tags = ["General"]

    #     return Flow(
    #         id=str(uuid.uuid4()) if id is None else id,
    #         timestamp=now_in_utc(),
    #         name=name,
    #         wf_schema=FlowSchema(version=str(tracardi.version)),
    #         description=description,
    #         tags=tags,
    #         lock=lock,
    #         flowGraph=FlowGraphData(
    #             nodes=[],
    #             edges=[]
    #         ),
    #         type=type
    #     )

    # def __add__(self, edge_bundle: EdgeBundle):
    #     if edge_bundle.source not in self.flowGraph.nodes:
    #         self.flowGraph.nodes.append(edge_bundle.source)
    #     if edge_bundle.target not in self.flowGraph.nodes:
    #         self.flowGraph.nodes.append(edge_bundle.target)

    #     if edge_bundle.edge not in self.flowGraph.edges:
    #         self.flowGraph.edges.append(edge_bundle.edge)
    #     else:
    #         logger.warning("Edge {}->{} already exists".format(edge_bundle.edge.source, edge_bundle.edge.target))

    #     return self

class FlowRecord(NamedEntityInContext):
    """流程数据库记录模型"""
    description: Optional[str] = None
    tags: Optional[List[str]] = ["General"]
    type: str = 'schedule_once'
    draft: Optional[dict] = {}
    status: str = 'draft'  # draft/published/archived
    lock: bool = False
    
    # 审计字段
    created_at: Optional[datetime] = None
    created_by: Optional[str] = None
    updated_at: Optional[datetime] = None
    updated_by: Optional[str] = None
    published_at: Optional[datetime] = None

    def get_empty_workflow(self, id) -> 'Flow':
        return Flow.build(id=id,
                          name=self.name,
                          description=self.description,
                          tags=self.tags,
                          lock=self.lock)