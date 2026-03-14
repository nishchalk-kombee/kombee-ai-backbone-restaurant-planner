from restaurant.ingestion import MenuIngestionService


class PDFLoader:
    def __init__(self) -> None:
        self.ingestion = MenuIngestionService()

    def load(self, file_bytes: bytes, filename: str = "menu.pdf") -> str:
        return self.ingestion.extract_menu_text(file_bytes=file_bytes, filename=filename)
