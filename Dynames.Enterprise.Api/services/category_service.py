from lib.db.pg_orm import postgres_utils
from loguru import logger
from models.entity.strategy.strategy_type_entity import StrategyTypeEntity
from models.entity.strategy.strategy_entity import StrategyEntity
from datetime import datetime
from models.response import RespData



class CategoryService:
    def __init__(self):
        self.conn=postgres_utils

    def get_category_list(self):
        """
        获取分类树结构（不分页，返回全部树）。
        """
        # 查询所有分类
        all_categories = self.conn.filter(StrategyTypeEntity, [])
        # 构建 id->node 映射
        id_node_map = {}
        for cat in all_categories:
            node = {
                "id": cat.Id,
                "label": cat.LevelName,
                "level": cat.level,
                "parent_id": cat.ParentId,
                "children": []
            }
            id_node_map[cat.Id] = node
        # 递归组装树结构
        def build_tree(parent_id):
            children = []
            for node in id_node_map.values():
                if node["parent_id"] == parent_id:
                    node["children"] = build_tree(node["id"])
                    children.append(node)
            return children
        # 根节点 parent_id 可能为 None 或 0
        tree = build_tree(None)
        return RespData().success(tree)
    
    def post_category(self, LevelName, TenantId, ParentId=None, level=1):
        """
        新增分类。如果ParentId不为None，需判断其是否存在。
        """
        # 判断ParentId是否存在
        if ParentId is not None:
            parent = self.conn.filter(StrategyTypeEntity, [StrategyTypeEntity.Id == ParentId])
            if not parent:
                logger.error(f"ParentId {ParentId} 不存在，无法添加分类")
                return RespData().fail(errorCode='500', errorMessage=f"ParentId {ParentId} 不存在，无法添加分类")
        # 获取当前时间
        now = datetime.now()
        # 构造新分类实体
        new_category = StrategyTypeEntity(
            LevelName=LevelName,
            TenantId=TenantId,
            ParentId=ParentId,
            level=level,
            CreatedAt=now
        )
        self.conn.insert(new_category)
        logger.info(f"成功添加分类: {LevelName}")
        return RespData().success("添加分类成功")
    
    def get_category_tree(self, TenantId=None):
        """
        获取所有分类树结构，支持无限层级嵌套，ParentId为父节点ID。
        """
        # 查询所有分类（不加TenantId过滤）
        all_categories = self.conn.filter(StrategyTypeEntity, [],order_by=[StrategyTypeEntity.Id.asc()])
        # 构建 id->node 映射
        id_node_map = {}
        for cat in all_categories:
            node = {
                "id": cat.Id,
                "label": cat.LevelName,
                "level": cat.level,
                "parent_id": cat.ParentId,
                "children": []
            }
            id_node_map[cat.Id] = node
        # 递归组装树结构
        def build_tree(parent_id):
            children = []
            for node in id_node_map.values():
                if node["parent_id"] == parent_id:
                    node["children"] = build_tree(node["id"])
                    children.append(node)
            return children
        # 根节点 parent_id 可能为 None 或 0
        tree = build_tree(None) + build_tree(0)
        return RespData().success(tree)
    
    def get_category_list_by_parent(self, parent_id=None, page=1, page_size=10):
        """
        获取指定父分类下的子分类列表，并分页返回。
        :param parent_id: 父分类ID，None表示根节点
        :param page: 页码，从1开始
        :param page_size: 每页数量
        :return: RespData，包含分页数据
        """
        filters = []
        if parent_id is None:
            filters.append(StrategyTypeEntity.ParentId == None)
        else:
            filters.append(StrategyTypeEntity.ParentId == parent_id)
        # 使用 filter_paged 进行分页查询
        page_data = self.conn.filter_paged(
            StrategyTypeEntity,
            page=page,
            page_size=page_size,
            order_by=[StrategyTypeEntity.Id.asc()],
            filters=filters
        )
        total = self.conn.count(StrategyTypeEntity, filters)
        result = [
            {
                "id": cat.Id,
                'TenantId': cat.TenantId,
                "label": cat.LevelName,
                "level": cat.level,
                "parent_id": cat.ParentId
            }
            for cat in page_data
        ]
        return RespData().success({
            "total": total,
            "page": page,
            "page_size": page_size,
            "data": result
        })
    

    def update_category(self, category_id, LevelName=None, TenantId=None, ParentId=None, level=None):
        """
        更新分类信息。
        :param category_id: ID              
        :param LevelName: 分类名称
        :param TenantId: 分类ID
        :param ParentId: 父ID
        :param level: 分类层级
        :return: RespData，包含操作结果
        """
        # 查询分类是否存在
        category = self.conn.filter(StrategyTypeEntity, [StrategyTypeEntity.Id == category_id])
        if not category:
            logger.error(f"分类ID {category_id} 不存在，无法更新")
            return RespData().fail(errorCode='404', errorMessage=f"分类ID {category_id} 不存在，无法更新")
        category = category[0]
        print()
        # 更新分类属性
        if LevelName is not None:
            category.LevelName = LevelName  
        if TenantId is not None:
            category.TenantId = TenantId
        if ParentId is not None:
            # 检查ParentId是否存在
            parent = self.conn.filter(StrategyTypeEntity, [StrategyTypeEntity.Id == ParentId])
            if not parent:
                logger.error(f"ParentId {ParentId} 不存在，无法更新分类")
                return RespData().fail(errorCode='500', errorMessage=f"ParentId {ParentId} 不存在，无法更新分类")
            category.ParentId = ParentId
        if level is not None:
            category.level = level  
        # 更新分类
        self.conn.update(category)
        logger.info(f"成功更新分类ID {category_id}")
        return RespData().success("更新分类成功")


    def delete_category(self, category_id):
        """
        删除分类。
        :param category_id: 分类ID
        :return: RespData，包含操作结果
        """
        # 查询分类是否存在
        category = self.conn.filter(StrategyTypeEntity, [StrategyTypeEntity.Id == category_id])
        if not category:
            logger.error(f"分类ID {category_id} 不存在，无法删除")
            return RespData().fail(errorCode='404', errorMessage=f"分类ID {category_id} 不存在，无法删除")
        category = category[0]
        
        # 检查是否有其他分类将此分类作为父分类
        child_categories = self.conn.filter(StrategyTypeEntity, [StrategyTypeEntity.ParentId == category_id])
        if child_categories:
            logger.error(f"分类ID {category_id} 下有子分类，无法删除")
            return RespData().fail(errorCode='400', errorMessage=f"分类ID {category_id} 下有子分类，请先删除或移动子分类")
        
        # 检查是否有其他数据引用此分类作为父分类
        referenced_strategies = self.conn.filter(StrategyEntity, [StrategyEntity.StrategyTypeId == category_id])
        if referenced_strategies:
            logger.error(f"分类ID {category_id} 被策略引用，无法删除")
            return RespData().fail(errorCode='400', errorMessage=f"分类ID {category_id} 被策略引用，请先修改相关策略")
        
        # 删除分类
        self.conn.delete(category)
        logger.info(f"成功删除分类ID {category_id}")
        return RespData().success("删除分类成功")