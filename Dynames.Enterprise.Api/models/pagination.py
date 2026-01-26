from dataclasses import dataclass
@dataclass
class Pagination:
    def __init__(self, curPage, pageSize, data):
        self.curPage = curPage
        self.pageSize = pageSize
        self.data = data
      