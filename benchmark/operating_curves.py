import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from benchmark import harness
from benchmark import plot_style as style
from benchmark.scorecard import OPERATING_PATH, load_scorecard

FIGURES_DIR = os.path.join(harness.BENCHMARK_DIR, "figures")
X_PANELS = [
    {"config": "event_gradient", "title": "x: honest FPR during a spatial gradient event (B5)", "xlabel": "honest_fpr_round during the event (%)"},
    {"config": "no_attack", "title": "x: honest FPR in normal operation (B0)", "xlabel": "honest_fpr_round, evaluation window (%)"},
]


def lookup_rows(rows):
    lookup = {}
    for row in rows:
        key = row["method"] + "|" + str(round(float(row["trust_target"]), 2)) + "|" + row["config"]
        lookup[key] = row
    return lookup


def value(lookup, method, target, config, metric):
    key = method + "|" + str(round(target, 2)) + "|" + config
    if key not in lookup or lookup[key][metric] == "":
        return None
    return float(lookup[key][metric])


def curve_points(lookup, method, x_config, y_config, y_metric):
    points = {"x": [], "y": [], "target": []}
    for target in harness.OPERATING_TARGETS:
        x = value(lookup, method, target, x_config, "honest_fpr_round")
        y = value(lookup, method, target, y_config, y_metric)
        if x is None or y is None:
            continue
        points["x"].append(x)
        points["y"].append(y)
        points["target"].append(target)
    return points


def draw_curves(ax, lookup, x_config, y_config, y_metric, label_static, order):
    for method in order:
        points = curve_points(lookup, method, x_config, y_config, y_metric)
        ax.plot(points["x"], points["y"], color=style.METHOD_COLORS[method], marker="o", markersize=6, linewidth=2, label=style.METHOD_LABELS[method])
        if not (method.endswith("aewma_raw") or (method.endswith("static_mean") and label_static)):
            continue
        labels = {}
        order = []
        for index in range(len(points["x"])):
            key = str(round(points["x"][index], 6)) + "|" + str(round(points["y"][index], 6))
            if key not in labels:
                labels[key] = {"x": points["x"][index], "y": points["y"][index], "text": str(points["target"][index])}
                order.append(key)
            else:
                labels[key]["text"] = labels[key]["text"] + "/" + str(points["target"][index])
        for key in order:
            ax.annotate(labels[key]["text"], (labels[key]["x"], labels[key]["y"]), textcoords="offset points", xytext=(6, 4), fontsize=7, color=style.TEXT_SECONDARY)


def figure(rows, y_config, y_metric, ylabel, title, name, order):
    lookup = lookup_rows(rows)
    grid = style.make_grid(1, 2, (12, 4.4))
    for index in range(2):
        panel = X_PANELS[index]
        ax = grid["axes"][0][index]
        draw_curves(ax, lookup, panel["config"], y_config, y_metric, y_metric != "detection_rate", order)
        if y_metric == "detection_rate" and order == style.BASELINE_ORDER:
            ax.text(0.3, 0.2, "Static: no false flags and at most 1% detected at every target", transform=ax.transAxes, fontsize=8, color=style.TEXT_SECONDARY)
        style.style_axes(ax, panel["title"], panel["xlabel"], ylabel)
    grid["axes"][0][0].legend(loc="best", frameon=False, fontsize=8)
    grid["fig"].suptitle(title + " (Window A temperature; labels = trust target)", x=0.01, ha="left", fontsize=11, color=style.TEXT_PRIMARY)
    return style.save(grid["fig"], FIGURES_DIR, name, 0.93)


def main():
    rows = load_scorecard(OPERATING_PATH)
    figure(rows, "bias_+5s", "detection_rate", "attackers detected at δ = +5 s (%)", "Operating curve: detection of a 5 s bias vs false flags", "operating_curve.png", style.BASELINE_ORDER)
    figure(rows, "drift_+20s_in_12h", "bias_at_detection_s", "bias at first detection (units of s)", "Operating curve: drift bias at detection vs false flags", "operating_curve_drift.png", style.BASELINE_ORDER)
    if has_method(rows, style.BASELINE_ORDER_V2[0]):
        figure(rows, "bias_+5s", "detection_rate", "attackers detected at δ = +5 s (%)", "Operating curve, baseline-v2: detection of a 5 s bias vs false flags", "operating_curve_v2.png", style.BASELINE_ORDER_V2)
        figure(rows, "drift_+20s_in_12h", "bias_at_detection_s", "bias at first detection (units of s)", "Operating curve, baseline-v2: drift bias at detection vs false flags", "operating_curve_drift_v2.png", style.BASELINE_ORDER_V2)


def has_method(rows, method):
    for row in rows:
        if row["method"] == method:
            return True
    return False


if __name__ == "__main__":
    main()
