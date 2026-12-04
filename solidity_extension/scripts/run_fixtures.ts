import * as fs from "fs";
import * as path from "path";
import { ethers } from "hardhat";
import { balanceInvariant, deployWith, registerOracles, toFixed } from "./lib";

const ROOT = path.resolve(__dirname, "..");
const INPUTS = path.join(ROOT, "fixtures", "inputs");
const OUTPUTS = path.join(ROOT, "results", "solidity_outputs");

function maskToList(mask: bigint, n: number): number[] {
  const list: number[] = [];
  for (let i = 0; i < n; i++) {
    if ((mask >> BigInt(i)) & 1n) list.push(i);
  }
  return list;
}

async function runFixture(file: string) {
  const fixture = JSON.parse(fs.readFileSync(path.join(INPUTS, file), "utf8"));
  const n: number = fixture.N;
  const contract: any = await deployWith(fixture.contract_params);
  const stake = BigInt(fixture.contract_params.minStake);
  const { oracles } = await registerOracles(contract, n, stake);
  const rounds: any[] = [];
  let invariantHeld = true;
  for (let t = 0; t < fixture.T; t++) {
    const row: (string | null)[] = fixture.reports[t];
    for (let i = 0; i < n; i++) {
      if (row[i] === null) continue;
      await (await contract.connect(oracles[i]).submitReport(t, toFixed(row[i] as string))).wait();
    }
    const receipt = await (await contract.completeRound()).wait();
    const result = await contract.lastResult();
    const weights: bigint[] = await contract.getAllWeights();
    const states = await contract.getOracleStates();
    const adjacency: bigint[] = await contract.lastRoundAdjacency();
    const slashEvents: { oracleId: number; penalty: string }[] = [];
    for (const log of receipt.logs) {
      const parsed = contract.interface.parseLog(log);
      if (parsed && parsed.name === "OracleSlashed") {
        slashEvents.push({ oracleId: Number(parsed.args[0]), penalty: parsed.args[1].toString() });
      }
    }
    const edges: number[][] = [];
    for (let i = 0; i < n; i++) {
      for (let j = i + 1; j < n; j++) {
        if ((adjacency[i] >> BigInt(j)) & 1n) edges.push([i, j]);
      }
    }
    if (!(await balanceInvariant(contract))) invariantHeld = false;
    rounds.push({
      round: Number(result.roundId),
      gas_complete_round: receipt.gasUsed.toString(),
      sigma: result.sigma.toString(),
      alpha: result.alpha.toString(),
      consensus_value: result.consensusValue.toString(),
      consensus_set: maskToList(result.consensusMask, n),
      reporters: maskToList(result.reporterMask, n),
      flagged: maskToList(result.flaggedMask, n),
      edge_count: Number(result.edgeCount),
      edges,
      weights_upper: weights.map((x) => x.toString()),
      stake: states.stakes.map((x: bigint) => x.toString()),
      trust: states.trustScores.map((x: bigint) => x.toString()),
      averages: states.avgWeights.map((x: bigint) => x.toString()),
      penalty: states.penalties.map((x: bigint) => x.toString()),
      slash_events: slashEvents,
    });
  }
  const network = await ethers.provider.getNetwork();
  const output = {
    name: fixture.name,
    contract: await contract.getAddress(),
    chain_id: network.chainId.toString(),
    balance_invariant_held_every_round: invariantHeld,
    rounds,
  };
  fs.writeFileSync(path.join(OUTPUTS, fixture.name + ".json"), JSON.stringify(output));
  return { name: fixture.name, rounds: rounds.length, invariantHeld };
}

async function main() {
  fs.mkdirSync(OUTPUTS, { recursive: true });
  const only = process.env.FIXTURE;
  const files = fs.readdirSync(INPUTS).filter((f) => f.endsWith(".json") && (!only || f.startsWith(only))).sort();
  for (const file of files) {
    const summary = await runFixture(file);
    console.log(summary.name, "rounds", summary.rounds, "balance invariant", summary.invariantHeld);
  }
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
