import numpy as np


class MedianOnly:
    def __init__(self, name, options):
        self.name = name

    def calibrate(self, train_reports, train_available):
        self.n = train_reports.shape[1]

    def step(self, reports_t, available_t):
        values = []
        consensus_set = []
        for node in range(self.n):
            if available_t[node]:
                values.append(reports_t[node])
                consensus_set.append(node)
        if len(values) == 0:
            consensus = float("nan")
        else:
            consensus = float(np.median(values))
        output = {}
        output["trust"] = np.ones(self.n)
        output["flagged"] = np.zeros(self.n, dtype=bool)
        output["consensus_set"] = consensus_set
        output["consensus"] = consensus
        return output
