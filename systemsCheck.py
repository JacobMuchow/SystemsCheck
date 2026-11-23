import argparse
import importlib
import sys
import time

from missions import MissionBase


def load_mission(number: int, part: int) -> MissionBase:
    module_name = f"missions.mission{number:02d}pt{part}"
    class_name = f"Mission{number:02d}Pt{part}"

    try:
        module = importlib.import_module(module_name)
    except ModuleNotFoundError as e:
        if e.name != module_name:
            raise
        sys.exit(f"Mission {number} part {part} not found (expected module '{module_name}').")

    mission_cls = getattr(module, class_name, None)
    if mission_cls is None or not issubclass(mission_cls, MissionBase):
        sys.exit(f"'{module_name}' must define a class '{class_name}' that extends MissionBase.")

    return mission_cls()


def main() -> None:
    parser = argparse.ArgumentParser(description="Run a SystemsCheck mission.")
    parser.add_argument("mission", type=int, help="mission number to run (e.g. 1)")
    parser.add_argument("part", type=int, choices=[1, 2], help="part of the mission to run (1 or 2)")
    args = parser.parse_args()

    mission = load_mission(args.mission, args.part)

    start = time.perf_counter()
    mission.run()
    elapsed_ms = (time.perf_counter() - start) * 1000

    print(f"\nMission {args.mission} part {args.part} completed in {elapsed_ms:.3f} ms")


if __name__ == "__main__":
    main()
