

from pathlib import Path


class FileUtils:
    @classmethod
    def readLines(cls, path: str) -> list[str]:
        return Path(path).read_text("utf-8").splitlines()
