from missions import MissionBase
from utils.files import FileUtils


class Mission04Pt2(MissionBase):
    def run(self):
        lines = FileUtils.readLines("data/m4/input.txt")

        invalid_sum = 0
        freq_map: dict[str, int] = {}

        for line in lines:
            split_idx = line.rfind("|") + 1
            tokens = line[:split_idx]
            checksum = int(line[split_idx:])

            expected_checksum = 0
            for c in tokens:
                expected_checksum ^= ord(c)

            if expected_checksum != checksum:
                first_idx = line.find("|") + 1
                commands_str = line[first_idx:split_idx-1]

                for i in range(0, len(commands_str), 2):
                    command = commands_str[i:i+2]
                    freq = freq_map.get(command, 0)
                    freq_map[command] = freq + 1

        sorted_cmds = sorted(
            freq_map.keys(), key=lambda key: freq_map[key], reverse=True)

        count_product = freq_map[sorted_cmds[0]] * freq_map[sorted_cmds[1]]
        print(f"Count product: {count_product}")
