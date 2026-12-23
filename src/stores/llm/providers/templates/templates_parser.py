import os 

class TemplateParser:

    def __init__(self, language: str | None = None, default_language = 'en'):

        self.current_path = os.path.dirname()