import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from experiments import e1_whitewashing
from experiments import e2_fpr_volatility
from experiments import e3_flash_crash
from experiments import e4_beta_sensitivity
from experiments import e5_scalability
from experiments import e6_coordinated
from experiments import make_figures
from experiments import summarize


def main():
    start = time.time()
    experiments = [e1_whitewashing, e2_fpr_volatility, e3_flash_crash, e4_beta_sensitivity, e5_scalability, e6_coordinated]
    for module in experiments:
        module.main()
        print("")
    summarize.main()
    print("")
    make_figures.main()
    print("")
    print("run_all total time (s):", round(time.time() - start, 1))


if __name__ == "__main__":
    main()
