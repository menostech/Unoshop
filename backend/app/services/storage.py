class StorageService:
    def __init__(self, base_dir):
        self.base_dir = base_dir

    def ensure_dirs(self) -> None:
        (self.base_dir / "models").mkdir(parents=True, exist_ok=True)
        (self.base_dir / "materials").mkdir(parents=True, exist_ok=True)