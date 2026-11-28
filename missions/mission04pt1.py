from missions import MissionBase
from utils.files import FileUtils


class Mission04Pt1(MissionBase):
    def run(self):
        lines = FileUtils.readLines("data/m4/test.txt")
        for line in lines:
            print(line)
