import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from experiments import common
from experiments import summarize
from experiments.ablations import configs
from experiments.ablations.run_ablations import RAW_DIR, SUMMARY_DIR

EXPERIMENT_KEYS = ["e1", "e2", "e3", "e4", "e6"]
SETTING_COLUMNS = ["sweep", "beta", "gamma", "n_attackers"]
STAT_COLUMNS = ["metric", "runs", "n", "mean", "std", "ci_low", "ci_high"]

KEY_METRICS = {
    "e1": ["ttd_mean", "ttd_max", "fpr_d12a_w", "fpr_d12c_w", "stake_lost_w", "alpha_mean_w", "sigma_mean_w", "mis_mean_w", "mis_attacker_rounds", "consensus_error_w", "ttd_bound"],
    "e2": ["fpr_d12a_w", "fpr_d12b_w", "fpr_d12c_w", "stake_lost_w", "alpha_mean_w", "sigma_mean_w", "mis_mean_w", "mis_min", "honest_trust_139", "consensus_error_w"],
    "e3": ["pre_trust", "min_trust_crash", "trust_119", "recovery_rounds", "recovered", "fpr_crash", "fpr_post", "fpr_d12b_w", "fpr_d12c_crash", "fpr_d12c_post", "stake_lost_w", "alpha_mean_w", "mis_mean_crash", "mis_mean_post", "mis_single_rounds_post", "consensus_error_crash", "consensus_error_post"],
    "e4": ["ttd_mean", "ttd_max", "alpha_mean_w", "fpr_d12a_w", "ttd_bound"],
    "e6": ["ttd_mean", "ttd_max", "sigma_100", "alpha_100", "mis_mean_w", "mis_attacker_rounds", "fpr_d12a_w", "consensus_error_w", "ttd_bound"],
}


def raw_file(ablation, key):
    return os.path.join(RAW_DIR, ablation + "_" + common.EXPERIMENTS[key]["name"] + ".csv")


def curves_file(ablation, key):
    return os.path.join(RAW_DIR, ablation + "_" + common.EXPERIMENTS[key]["name"] + "_curves.csv")


def setting_text(row, key):
    parts = []
    for column in common.EXPERIMENTS[key]["config_columns"]:
        if column != "sweep":
            parts.append(column + "=" + row[column])
    return " ".join(parts)


def summarize_rows(ablation, key, rows):
    config_columns = common.EXPERIMENTS[key]["config_columns"]
    metric_columns = common.phase3_metric_columns(key)
    order = []
    groups = {}
    for row in rows:
        values = []
        for column in config_columns:
            values.append(row[column])
        label = row["config"] + "#" + summarize.group_label(row["method"], values)
        if label not in groups:
            groups[label] = {"config": row["config"], "method": row["method"], "values": values, "rows": []}
            order.append(label)
        groups[label]["rows"].append(row)

    output = []
    stats_by_config = {}
    for label in order:
        group = groups[label]
        if group["config"] not in stats_by_config:
            stats_by_config[group["config"]] = {}
        for metric in metric_columns:
            values = []
            for row in group["rows"]:
                if row[metric] != "":
                    values.append(float(row[metric]))
            stats = summarize.describe(values)
            stats["runs"] = len(group["rows"])
            stats_by_config[group["config"]][summarize.group_label(group["method"], group["values"]) + "|" + metric] = stats
            out = {}
            out["ablation"] = ablation
            out["config"] = group["config"]
            out["experiment"] = key
            out["method"] = group["method"]
            for column in SETTING_COLUMNS:
                out[column] = ""
            for index in range(len(config_columns)):
                out[config_columns[index]] = group["values"][index]
            out["metric"] = metric
            out["runs"] = stats["runs"]
            out["n"] = stats["n"]
            out["mean"] = common.clean_value(stats["mean"])
            out["std"] = common.clean_value(stats["std"])
            out["ci_low"] = common.clean_value(stats["ci_low"])
            out["ci_high"] = common.clean_value(stats["ci_high"])
            output.append(out)
    result = {}
    result["rows"] = output
    result["stats"] = stats_by_config
    return result


def rows_for_config(rows, config):
    selected = []
    for row in rows:
        if row["config"] == config:
            selected.append(row)
    return selected


def averaged_for(ablation, config):
    curves = summarize.load_curves_from(curves_file(ablation, "e3"), {"config": config})
    results = {}
    for row in summarize.averaged_recovery_rows(curves):
        results[row["method"]] = row
    return results


def claims_e2_d12c(claim_rows, e2):
    for gamma in ["1", "5"]:
        for method in ["aewma", "static"]:
            if gamma == "1":
                preprint = summarize.spec_value(0.0)
            elif method == "aewma":
                preprint = summarize.spec_value(0.4)
            else:
                preprint = summarize.spec_value(7.1)
            claim = "FPR at " + gamma + "x, " + method + ", D12c per-round rate (%)"
            summarize.method_pair_rows(claim_rows, claim, "E2", e2, [gamma], "fpr_d12c_w", method, preprint, None, True, "D12c added in Phase 3")


def verdict_rows(ablation, config, stats, raw_rows):
    claim_rows = []
    if "e1" in stats:
        improvement = summarize.paired_improvement_from(rows_for_config(raw_rows["e1"], config))
        summarize.claims_e1(claim_rows, stats["e1"], improvement)
    if "e2" in stats:
        summarize.claims_e2(claim_rows, stats["e2"])
        claims_e2_d12c(claim_rows, stats["e2"])
    if "e3" in stats:
        summarize.claims_e3(claim_rows, stats["e3"], averaged_for(ablation, config))
    if "e4" in stats:
        summarize.claims_e4_detection(claim_rows, stats["e4"])
    if "e6" in stats:
        summarize.claims_e6(claim_rows, stats["e6"])
    output = []
    for row in claim_rows:
        out = {"ablation": ablation, "config": config}
        for column in summarize.PAPER_COLUMNS:
            out[column] = row[column]
        output.append(out)
    return output


def theorem2_rows(ablation, key, rows):
    groups = {}
    order = []
    for row in rows:
        if row["method"] != "aewma" or row["ttd_bound"] == "":
            continue
        label = row["config"] + "#" + setting_text(row, key)
        if label not in groups:
            groups[label] = {"config": row["config"], "setting": setting_text(row, key), "ttd": [], "bound": [], "holds": 0}
            order.append(label)
        ttd = float(row["ttd_mean"])
        bound = float(row["ttd_bound"])
        groups[label]["ttd"].append(ttd)
        groups[label]["bound"].append(bound)
        if ttd <= bound:
            groups[label]["holds"] = groups[label]["holds"] + 1
    output = []
    for label in order:
        group = groups[label]
        out = {}
        out["ablation"] = ablation
        out["config"] = group["config"]
        out["experiment"] = key
        out["setting"] = group["setting"]
        out["runs"] = len(group["ttd"])
        out["ttd_mean"] = common.clean_value(sum(group["ttd"]) / len(group["ttd"]))
        out["bound_mean"] = common.clean_value(sum(group["bound"]) / len(group["bound"]))
        out["share_ttd_within_bound"] = common.clean_value(100.0 * group["holds"] / len(group["ttd"]))
        output.append(out)
    return output


def interval_text(stats):
    if stats["mean"] is None:
        return ""
    return str(round(stats["mean"], 3)) + " [" + str(round(stats["ci_low"], 3)) + ", " + str(round(stats["ci_high"], 3)) + "]"


def key_metric_rows(ablation, key, stats_by_config, rows):
    seen = []
    output = []
    for row in rows:
        values = []
        for column in common.EXPERIMENTS[key]["config_columns"]:
            values.append(row[column])
        group = summarize.group_label(row["method"], values)
        marker = row["config"] + "#" + group
        if marker in seen:
            continue
        seen.append(marker)
        out = {}
        out["ablation"] = ablation
        out["config"] = row["config"]
        out["setting"] = setting_text(row, key)
        out["method"] = row["method"]
        out["K"] = row["K"]
        out["theta"] = row["theta"]
        for metric in KEY_METRICS[key]:
            out[metric] = interval_text(stats_by_config[row["config"]][group + "|" + metric])
        output.append(out)
    return output


def main():
    os.makedirs(SUMMARY_DIR, exist_ok=True)
    summary_columns = ["ablation", "config", "experiment", "method"]
    for column in SETTING_COLUMNS:
        summary_columns.append(column)
    for column in STAT_COLUMNS:
        summary_columns.append(column)
    verdict_columns = ["ablation", "config"]
    for column in summarize.PAPER_COLUMNS:
        verdict_columns.append(column)

    all_summary = []
    all_verdicts = []
    all_bounds = []
    key_rows = {}
    for key in EXPERIMENT_KEYS:
        key_rows[key] = []

    for ablation in configs.ablation_ids():
        ablation_summary = []
        stats_by_config = {}
        raw_rows = {}
        for key in EXPERIMENT_KEYS:
            path = raw_file(ablation, key)
            if not os.path.exists(path):
                continue
            rows = common.read_rows(path)
            raw_rows[key] = rows
            summary = summarize_rows(ablation, key, rows)
            for row in summary["rows"]:
                ablation_summary.append(row)
            for config in summary["stats"]:
                if config not in stats_by_config:
                    stats_by_config[config] = {}
                stats_by_config[config][key] = summary["stats"][config]
            for row in key_metric_rows(ablation, key, summary["stats"], rows):
                key_rows[key].append(row)
            if key in ["e1", "e4", "e6"]:
                for row in theorem2_rows(ablation, key, rows):
                    all_bounds.append(row)
        if len(ablation_summary) == 0:
            continue
        common.write_rows(os.path.join(SUMMARY_DIR, ablation + "_summary.csv"), summary_columns, ablation_summary)
        for row in ablation_summary:
            all_summary.append(row)
        for config in stats_by_config:
            for row in verdict_rows(ablation, config, stats_by_config[config], raw_rows):
                all_verdicts.append(row)
        print("summarized", ablation, "(", len(stats_by_config), "configurations )")

    common.write_rows(os.path.join(SUMMARY_DIR, "all_summary.csv"), summary_columns, all_summary)
    common.write_rows(os.path.join(SUMMARY_DIR, "verdicts.csv"), verdict_columns, all_verdicts)
    bound_columns = ["ablation", "config", "experiment", "setting", "runs", "ttd_mean", "bound_mean", "share_ttd_within_bound"]
    common.write_rows(os.path.join(SUMMARY_DIR, "theorem2_check.csv"), bound_columns, all_bounds)
    for key in EXPERIMENT_KEYS:
        columns = ["ablation", "config", "setting", "method", "K", "theta"]
        for metric in KEY_METRICS[key]:
            columns.append(metric)
        common.write_rows(os.path.join(SUMMARY_DIR, "key_" + key + ".csv"), columns, key_rows[key])
    print("wrote all_summary.csv, verdicts.csv, theorem2_check.csv and key_*.csv in", SUMMARY_DIR)


if __name__ == "__main__":
    main()
