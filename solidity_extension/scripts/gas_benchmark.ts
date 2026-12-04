import * as fs from "fs";
import * as path from "path";
import { ethers, network } from "hardhat";
import { ContractParams, deployWith, toFixed } from "./lib";

const ROOT = path.resolve(__dirname, "..");
const OUT = path.join(ROOT, "results", "gas");
const ONE = 10n ** 18n;

const PAPER_TABLE2: Record<string, number> = {
  registerOracle: 112450,
  submitReport: 64830,
  _calculateVolatility: 48200,
  _calculateAdaptiveAlpha: 5120,
  _updateEdgeWeight: 12350,
  _calculateTrustScore: 8740,
  _slashOracle: 21600,
  completeRound: 2847000,
  extractMIS: 186500,
};

function stats(values: bigint[]) {
  const sorted = [...values].sort((a, b) => (a < b ? -1 : a > b ? 1 : 0));
  let sum = 0n;
  for (const v of sorted) sum += v;
  return {
    count: sorted.length,
    min: Number(sorted[0]),
    median: Number(sorted[Math.floor((sorted.length - 1) / 2)]),
    max: Number(sorted[sorted.length - 1]),
    mean: Number(sum) / sorted.length,
  };
}

async function gasOf(txPromise: Promise<any>): Promise<bigint> {
  const receipt = await (await txPromise).wait();
  return receipt.gasUsed;
}

let nonce = 1000n;
async function freshSink(probe: any) {
  nonce += 1n;
  await (await probe.probeNoop(nonce)).wait();
}

async function noopGas(probe: any): Promise<bigint> {
  nonce += 1n;
  return gasOf(probe.probeNoop(nonce));
}

async function noopArrayGas(probe: any, values: bigint[]): Promise<bigint> {
  nonce += 1n;
  return gasOf(probe.probeNoopArray(values, nonce));
}

function loadFixture(name: string) {
  return JSON.parse(fs.readFileSync(path.join(ROOT, "fixtures", "inputs", name + ".json"), "utf8"));
}

async function main() {
  if (network.name !== "hardhat") throw new Error("gas benchmark runs only on the in-process Hardhat network");
  fs.mkdirSync(OUT, { recursive: true });
  const fixture = loadFixture("s03_one_malicious__raw");
  const params: ContractParams = fixture.contract_params;
  const N: number = fixture.N;
  const signers = await ethers.getSigners();

  const probe: any = await deployWith(params, "DynamicTrustDecayProbe");
  const main_: any = await deployWith(params);

  const register: bigint[] = [];
  const authorize: bigint[] = [];
  const registerMain: bigint[] = [];
  for (let i = 1; i <= N; i++) {
    authorize.push(await gasOf(main_.authorizeOracle(signers[i].address)));
    registerMain.push(await gasOf(main_.connect(signers[i]).registerOracle({ value: ONE })));
    await (await probe.authorizeOracle(signers[i].address)).wait();
    register.push(await gasOf(probe.connect(signers[i]).registerOracle({ value: ONE })));
  }

  const submitFirstRound: bigint[] = [];
  const submitLater: bigint[] = [];
  const completeGas: bigint[] = [];
  const completeGasProbe: bigint[] = [];
  for (let t = 0; t < fixture.T; t++) {
    for (let i = 0; i < N; i++) {
      const value = fixture.reports[t][i];
      if (value === null) continue;
      const g = await gasOf(main_.connect(signers[i + 1]).submitReport(t, toFixed(value)));
      if (t === 0) submitFirstRound.push(g);
      else submitLater.push(g);
      await (await probe.connect(signers[i + 1]).submitReport(t, toFixed(value))).wait();
    }
    completeGas.push(await gasOf(main_.completeRound()));
    completeGasProbe.push(await gasOf(probe.completeRound()));
  }

  const lastPrices: bigint[] = [];
  for (let i = 0; i < N; i++) lastPrices.push(toFixed(fixture.reports[fixture.T - 1][i]));
  const lastResult = await probe.lastResult();

  const rawProbe: Record<string, bigint[]> = {};
  const baselines: Record<string, bigint[]> = {};
  const track = (key: string, rawGas: bigint, base: bigint, net: bigint[]) => {
    if (!rawProbe[key]) rawProbe[key] = [];
    if (!baselines[key]) baselines[key] = [];
    rawProbe[key].push(rawGas);
    baselines[key].push(base);
    net.push(rawGas - base);
  };

  await freshSink(probe);
  const volatilityNet: bigint[] = [];
  for (let k = 0; k < 10; k++) {
    const base = await noopArrayGas(probe, lastPrices);
    await freshSink(probe);
    const g = await gasOf(probe.probeVolatility(lastPrices));
    track("_calculateVolatility", g, base, volatilityNet);
  }

  const alphaNet: bigint[] = [];
  for (let k = 0; k < 10; k++) {
    const base = await noopGas(probe);
    await freshSink(probe);
    const g = await gasOf(probe.probeAlpha(lastResult.sigma + BigInt(k)));
    track("_calculateAdaptiveAlpha", g, base, alphaNet);
  }

  const edgeSteadyNet: bigint[] = [];
  const edgeFirstNet: bigint[] = [];
  for (let a = 0; a < N; a++) {
    for (let b = a + 1; b < N; b++) {
      const diff = toFixed(fixture.reports[fixture.T - 1][a]) > toFixed(fixture.reports[fixture.T - 1][b])
        ? toFixed(fixture.reports[fixture.T - 1][a]) - toFixed(fixture.reports[fixture.T - 1][b])
        : toFixed(fixture.reports[fixture.T - 1][b]) - toFixed(fixture.reports[fixture.T - 1][a]);
      const base = await noopGas(probe);
      await freshSink(probe);
      track("_updateEdgeWeight", await gasOf(probe.probeUpdateEdgeWeight(a, b, diff + 1n, lastResult.alpha)), base, edgeSteadyNet);
      await freshSink(probe);
      track("_updateEdgeWeight_firstWrite", await gasOf(probe.probeUpdateEdgeWeight(100 + a, 100 + b, diff + 1n, lastResult.alpha)), base, edgeFirstNet);
    }
  }

  const trustNet: bigint[] = [];
  for (let i = 0; i < N; i++) {
    const base = await noopGas(probe);
    await freshSink(probe);
    track("_calculateTrustScore", await gasOf(probe.probeTrustScore(i)), base, trustNet);
  }

  const misOnlyNet: bigint[] = [];
  const misWithLoadNet: bigint[] = [];
  const adjacency: bigint[] = [...(await probe.lastRoundAdjacency())];
  for (let k = 0; k < 5; k++) {
    const base = await noopArrayGas(probe, adjacency);
    await freshSink(probe);
    track("extractMIS", await gasOf(probe.probeExtractMISOnly(adjacency)), base, misOnlyNet);
    const base2 = await noopGas(probe);
    await freshSink(probe);
    track("extractMIS_withGraphLoad", await gasOf(probe.probeExtractMIS()), base2, misWithLoadNet);
  }

  const slashNet: bigint[] = [];
  for (let k = 0; k < 10; k++) {
    const id = k % 2 === 0 ? N - 1 : 0;
    const base = await noopGas(probe);
    await freshSink(probe);
    track("_slashOracle", await gasOf(probe.probeSlash(id)), base, slashNet);
  }

  const noopTx: bigint[] = [];
  for (let k = 0; k < 5; k++) noopTx.push(await noopGas(probe));

  const scaling: any[] = [];
  for (const n of [4, 8, 12, 16, 20, 24, 28, 32]) {
    const p: ContractParams = { ...params, minReports: Math.floor(n / 2) + 1 };
    const c: any = await deployWith(p);
    for (let i = 1; i <= n; i++) {
      await (await c.authorizeOracle(signers[i].address)).wait();
      await (await c.connect(signers[i]).registerOracle({ value: ONE })).wait();
    }
    const rounds: bigint[] = [];
    for (let t = 0; t < 6; t++) {
      for (let i = 0; i < n; i++) {
        let price = 2000n * ONE + BigInt(i) * 10n ** 15n + BigInt(t) * 10n ** 14n;
        if (i === n - 1) price = 2005n * ONE;
        await (await c.connect(signers[i + 1]).submitReport(t, price)).wait();
      }
      rounds.push(await gasOf(c.completeRound()));
    }
    scaling.push({ N: n, pairs: (n * (n - 1)) / 2, first_round: Number(rounds[0]), steady_round_5: Number(rounds[5]) });
  }

  const steady = completeGas.slice(5);
  const measured: Record<string, any> = {
    registerOracle: { method: "transaction receipt gasUsed (includes 21,000 intrinsic and calldata)", ...stats(registerMain), first: Number(registerMain[0]) },
    authorizeOracle: { method: "transaction receipt gasUsed (owner step, C-04; not in Table 2)", ...stats(authorize) },
    submitReport_round0: { method: "transaction receipt gasUsed, round 0 (first report also closes registration)", ...stats(submitFirstRound), first: Number(submitFirstRound[0]) },
    submitReport: { method: "transaction receipt gasUsed, rounds 1..T-1", ...stats(submitLater) },
    _calculateVolatility: { method: "probe tx minus array no-op tx with the same 20-element calldata (net execution)", ...stats(volatilityNet) },
    _calculateAdaptiveAlpha: { method: "probe tx minus scalar no-op tx (net execution)", ...stats(alphaNet) },
    _updateEdgeWeight: { method: "probe tx minus scalar no-op tx; steady state = existing non-zero weight (cold SLOAD + non-zero SSTORE)", ...stats(edgeSteadyNet) },
    _updateEdgeWeight_firstWrite: { method: "same, writing a zero slot (zero to non-zero SSTORE)", ...stats(edgeFirstNet) },
    _calculateTrustScore: { method: "probe tx minus scalar no-op tx; includes reading avgWeight and storing trustScore", ...stats(trustNet) },
    _slashOracle: { method: "probe tx minus scalar no-op tx; includes stake/penalty/count/total updates and the event", ...stats(slashNet) },
    completeRound_round0: { method: "transaction receipt gasUsed, s03_one_malicious raw, round 0 (cold weights)", gas: Number(completeGas[0]) },
    completeRound: { method: "transaction receipt gasUsed, s03_one_malicious raw, rounds 5..29 (steady state)", ...stats(steady) },
    extractMIS: { method: "probe tx minus array no-op tx; greedy MIS on a supplied 20-node adjacency (no storage reads)", ...stats(misOnlyNet) },
    extractMIS_withGraphLoad: { method: "probe tx minus scalar no-op; loads 190 weights from storage, thresholds at theta, then MIS", ...stats(misWithLoadNet) },
    probeNoop_baseline: { method: "scalar no-op tx itself (intrinsic + calldata + one SSTORE)", ...stats(noopTx) },
  };

  for (const key of Object.keys(rawProbe)) {
    measured[key].raw_probe_tx = stats(rawProbe[key]);
    measured[key].baseline_tx = stats(baselines[key]);
  }

  const comparison: any[] = [];
  for (const op of Object.keys(PAPER_TABLE2)) {
    const m = measured[op];
    const value = m.median !== undefined ? m.median : m.gas;
    comparison.push({ operation: op, paper_gas: PAPER_TABLE2[op], measured_median_gas: value, ratio_measured_over_paper: Number((value / PAPER_TABLE2[op]).toFixed(3)) });
  }

  const info = {
    solc: "0.8.19",
    optimizer_runs: 200,
    evm_version: "paris",
    hardfork: network.config.hardfork ?? "shanghai",
    block_gas_limit: 30000000,
    N,
    scenario: fixture.name,
    rounds: fixture.T,
    note: "Local Hardhat in-process network, simulated ETH only. Numbers are not tuned toward the paper.",
  };
  const output = { info, measured, comparison, scaling, completeRound_all_rounds: completeGas.map(Number), completeRound_probe_all_rounds: completeGasProbe.map(Number), sigma_last: lastResult.sigma.toString(), alpha_last: lastResult.alpha.toString(), last_edges: Number(lastResult.edgeCount) };
  fs.writeFileSync(path.join(OUT, "gas_benchmark.json"), JSON.stringify(output, null, 1) + "\n");
  const lines = ["operation,paper_gas,measured_median_gas,ratio_measured_over_paper"];
  for (const row of comparison) lines.push([row.operation, row.paper_gas, row.measured_median_gas, row.ratio_measured_over_paper].join(","));
  fs.writeFileSync(path.join(OUT, "table2_comparison.csv"), lines.join("\n") + "\n");
  const scaleLines = ["N,pairs,first_round_gas,steady_round_5_gas"];
  for (const row of scaling) scaleLines.push([row.N, row.pairs, row.first_round, row.steady_round_5].join(","));
  fs.writeFileSync(path.join(OUT, "completeRound_scaling.csv"), scaleLines.join("\n") + "\n");
  console.log(JSON.stringify({ comparison, scaling }, null, 1));
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
