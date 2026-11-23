from missions import MissionBase
from utils.files import FileUtils


class Mission01Pt2(MissionBase):
    def run(self):
        lines = FileUtils.readLines("data/m1/test.txt")
        for line in lines:
            print(line)
