import * as fs from "fs";
import * as path from "path";
import { ethers, network } from "hardhat";
import { balanceInvariant, ContractParams, deployWith, toFixed } from "./lib";

const ROOT = path.resolve(__dirname, "..");
const ONE = 10n ** 18n;

function eth(value: bigint): string {
  return ethers.formatEther(value);
}

async function main() {
  if (network.name !== "hardhat") throw new Error("demo runs only on the in-process Hardhat network (simulated ETH)");
  const lines: string[] = [];
  const log = (text: string) => {
    lines.push(text);
    console.log(text);
  };
  const fixture = JSON.parse(fs.readFileSync(path.join(ROOT, "fixtures", "inputs", "s03_one_malicious__raw.json"), "utf8"));
  const params: ContractParams = fixture.contract_params;
  const signers = await ethers.getSigners();
  const owner = signers[0];

  log("network " + network.name + " chainId " + (await ethers.provider.getNetwork()).chainId.toString() + " (local, simulated ETH)");
  const contract: any = await deployWith(params);
  log("deployed DynamicTrustDecay at " + (await contract.getAddress()) + " by " + owner.address);
  log("params theta=" + params.theta + " tau=" + params.tau + " alphaBase=" + params.alphaBase + " betaMode=" + params.betaMode + " lambda=" + params.lambda + " minStake=" + params.minStake + " minReports=" + params.minReports);

  const N = fixture.N;
  for (let i = 1; i <= N; i++) {
    await (await contract.authorizeOracle(signers[i].address)).wait();
    await (await contract.connect(signers[i]).registerOracle({ value: ONE })).wait();
  }
  log("registered " + (await contract.oracleCount()).toString() + " oracles, 1 ETH stake each; contract balance " + eth(await ethers.provider.getBalance(await contract.getAddress())) + " ETH");

  const rounds: number = fixture.T;
  for (let t = 0; t < rounds; t++) {
    for (let i = 0; i < N; i++) {
      await (await contract.connect(signers[i + 1]).submitReport(t, toFixed(fixture.reports[t][i]))).wait();
    }
    const receipt = await (await contract.completeRound()).wait();
    const r = await contract.lastResult();
    const consensus: number[] = [];
    const flagged: number[] = [];
    for (let i = 0; i < N; i++) {
      if (((r.consensusMask >> BigInt(i)) & 1n) === 1n) consensus.push(i);
      if (((r.flaggedMask >> BigInt(i)) & 1n) === 1n) flagged.push(i);
    }
    log("round " + t + ": sigma=" + eth(r.sigma) + " alpha=" + eth(r.alpha) + " edges=" + r.edgeCount.toString() + " consensus price=" + eth(r.consensusValue) + " |C|=" + consensus.length + " flagged=" + JSON.stringify(flagged) + " gas=" + receipt.gasUsed.toString());
  }
  const states = await contract.getOracleStates();
  for (const i of [0, 1, N - 1]) {
    log("oracle " + i + ": stake=" + eth(states[0][i]) + " ETH trust=" + eth(states[1][i]) + " avgWeight=" + eth(states[2][i]));
  }
  log("totalStaked=" + eth(await contract.totalStaked()) + " totalSlashed=" + eth(await contract.totalSlashed()) + " balance invariant " + (await balanceInvariant(contract)));
  fs.mkdirSync(path.join(ROOT, "results"), { recursive: true });
  fs.writeFileSync(path.join(ROOT, "results", "demo_round_log.txt"), lines.join("\n") + "\n");
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
