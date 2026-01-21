from typing import List, Optional


def split_list(value: Optional[str]) -> List[str]:
    """
    将逗号分隔的字符串转换为列表
    
    :param value: 逗号分隔的字符串
    :return: 字符串列表
    """
    if not value:
        return []
    return [item.strip() for item in value.split(",") if item.strip()]

