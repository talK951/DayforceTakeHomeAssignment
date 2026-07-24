import uuid


class LogManager:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self) -> None:
        if hasattr(self, "logs"):
            return
        self.logs = {}

    def log(self, correlation_id, message) -> None:
        if correlation_id not in self.logs:
            self.logs[correlation_id] = []
        self.logs[correlation_id].append(message)

    def get_logs(self) -> dict:
        return self.logs

    def get_correlation_id(self) -> str:
        return str(uuid.uuid4())