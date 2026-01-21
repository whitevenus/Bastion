class ConfigException(Exception):
    """
    自定义配置异常 ConfigException
    """

    def __init__(self, data: str | None = None, message: str | None = None):
        self.data = data
        self.message = message