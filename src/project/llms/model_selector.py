from backbone.routing import ModelRouter
from project.config.settings import get_settings


class ModelSelector:
    def __init__(self):
        self.settings = get_settings()
        self.router = ModelRouter(self.settings)
