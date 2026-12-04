import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from iot import calibrate_real
from iot import experiments
from iot import make_figures
from iot import prepare_data
from iot import summarize


def main():
    started = time.time()
    if not os.path.exists(os.path.join(prepare_data.PREPARED_DIR, "temperature.npz")):
        prepare_data.main()
    calibrate_real.main()
    experiments.main([], experiments.RUNS)
    summarize.main()
    make_figures.main()
    print("run_all total time (s):", round(time.time() - started, 1))


if __name__ == "__main__":
    main()
