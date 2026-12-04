import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from benchmark import harness
from benchmark.methods import BASELINE_METHODS, METHODS


def parse_arguments(arguments):
    settings = {"methods": [], "windows": ["A", "B"], "scope": "main", "targets": [], "runs": harness.RUNS}
    for argument in arguments:
        if argument.startswith("--methods="):
            for name in argument[len("--methods="):].split(","):
                settings["methods"].append(name)
        elif argument.startswith("--windows="):
            settings["windows"] = argument[len("--windows="):].split(",")
        elif argument.startswith("--scope="):
            settings["scope"] = argument[len("--scope="):]
        elif argument.startswith("--targets="):
            for value in argument[len("--targets="):].split(","):
                settings["targets"].append(float(value))
        else:
            raise ValueError("unknown argument: " + argument)
    return settings


def main(arguments):
    settings = parse_arguments(arguments)
    started = time.time()
    if settings["scope"] == "main":
        methods = settings["methods"]
        if len(methods) == 0:
            for name in METHODS:
                methods.append(name)
        for window in settings["windows"]:
            n_sensors = harness.window_data("temperature", window)["reports"].shape[1]
            for name in methods:
                harness.run_set(name, window, harness.DEFAULT_TARGET, harness.scenario_configs(n_sensors), settings["runs"])
    elif settings["scope"] == "operating":
        methods = settings["methods"]
        if len(methods) == 0:
            for name in BASELINE_METHODS:
                methods.append(name)
        targets = settings["targets"]
        if len(targets) == 0:
            for target in harness.OPERATING_TARGETS:
                if target != harness.DEFAULT_TARGET:
                    targets.append(target)
        for name in methods:
            for target in targets:
                harness.run_set(name, "A", target, harness.operating_configs(), settings["runs"])
    else:
        raise ValueError("scope must be 'main' or 'operating'")
    print("run_benchmark total time (s):", round(time.time() - started, 1))


if __name__ == "__main__":
    main(sys.argv[1:])
