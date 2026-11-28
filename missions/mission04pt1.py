from missions import MissionBase
from utils.files import FileUtils


class Mission04Pt1(MissionBase):
    def run(self):
        lines = FileUtils.readLines("data/m4/input.txt")

        invalid_sum = 0

        for line in lines:
            split_idx = line.rfind("|") + 1
            tokens = line[:split_idx]
            checksum = int(line[split_idx:])

            expected_checksum = 0
            for c in tokens:
                expected_checksum ^= ord(c)

            if expected_checksum != checksum:
                invalid_sum += checksum

        print(f"Sum of invalid checksums: {invalid_sum}")
