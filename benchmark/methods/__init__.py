from benchmark.methods.dtd_methods import DtdMethod
from benchmark.methods.median_only import MedianOnly

BASELINE_METHODS = ["dtd_aewma_raw", "dtd_aewma_norm", "dtd_static_mean"]
BASELINE_METHODS_V2 = ["dtd_v2_aewma_raw", "dtd_v2_aewma_norm", "dtd_v2_static_mean", "dtd_v2_static_raw"]
BASELINE_SETS = {"v1": BASELINE_METHODS, "v2": BASELINE_METHODS_V2}
METHODS = {
    "dtd_aewma_raw": DtdMethod,
    "dtd_aewma_norm": DtdMethod,
    "dtd_static_mean": DtdMethod,
    "dtd_v2_aewma_raw": DtdMethod,
    "dtd_v2_aewma_norm": DtdMethod,
    "dtd_v2_static_mean": DtdMethod,
    "dtd_v2_static_raw": DtdMethod,
    "median_only": MedianOnly,
}


def make_method(name, options):
    if name not in METHODS:
        raise ValueError("unknown method: " + str(name) + "; register it in benchmark/methods/__init__.py")
    return METHODS[name](name, options)
