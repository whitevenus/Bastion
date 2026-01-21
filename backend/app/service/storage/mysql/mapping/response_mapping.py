from typing import Optional
from app.service.storage.mysql.utils.select_result import SelectResult
from app.utils.response_util import ResponseUtil


def get_grouped_result(
    label: str, 
    records: SelectResult, 
    mapping, 
    total: Optional[int] = None
):
    """
    将查询结果分组并映射，使用 ResponseUtil 统一返回格式
    
    :param label: 分组标签
    :param records: 查询结果
    :param mapping: 映射函数
    :param total: 总数（可选，如果不提供则使用 records.count()）
    :return: ResponseUtil 响应对象
    """
    result = list(records.map_to_objects(mapping))
    total_count = total if isinstance(total, int) else records.count()
    
    if not result:
        return ResponseUtil.success(
            msg="查询成功",
            data={
                "total": 0,
                "grouped": None
            }
        )

    return ResponseUtil.success(
        msg="查询成功",
        data={
            "total": total_count,
            "grouped": {
                label: result
            }
        }
    )

