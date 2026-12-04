import * as fs from "fs";
import * as path from "path";
import { ethers } from "hardhat";
import { ContractParams, deployWith } from "../scripts/lib";

export const ROOT = path.resolve(__dirname, "..");
export const ONE = 10n ** 18n;

export function frozenParams(mode: "raw" | "normalized" = "raw"): ContractParams {
  const file = path.join(ROOT, "fixtures", "inputs", "s02_small_noise__" + mode + ".json");
  return JSON.parse(fs.readFileSync(file, "utf8")).contract_params;
}

export async function deployProbe(overrides: Partial<ContractParams> = {}, mode: "raw" | "normalized" = "raw") {
  const params = { ...frozenParams(mode), ...overrides };
  return (await deployWith(params, "DynamicTrustDecayProbe")) as any;
}

export async function deployMain(overrides: Partial<ContractParams> = {}, mode: "raw" | "normalized" = "raw") {
  const params = { ...frozenParams(mode), ...overrides };
  return (await deployWith(params)) as any;
}

export async function setupOracles(contract: any, n: number, stake: bigint = ONE) {
  const signers = await ethers.getSigners();
  const oracles = signers.slice(1, n + 1);
  for (const oracle of oracles) {
    await (await contract.authorizeOracle(oracle.address)).wait();
    await (await contract.connect(oracle).registerOracle({ value: stake })).wait();
  }
  return oracles;
}

export async function submitAll(contract: any, oracles: any[], round: number, prices: bigint[]) {
  for (let i = 0; i < oracles.length; i++) {
    await (await contract.connect(oracles[i]).submitReport(round, prices[i])).wait();
  }
}

export function honestPrices(n: number, base: bigint = 2000n * ONE): bigint[] {
  const prices: bigint[] = [];
  for (let i = 0; i < n; i++) prices.push(base + BigInt(i) * 10n ** 15n);
  return prices;
}

export async function expectRevert(promise: Promise<any>, errorName: string, contract: any) {
  try {
    const tx = await promise;
    if (tx && tx.wait) await tx.wait();
  } catch (error: any) {
    const data = error?.data ?? error?.error?.data ?? error?.info?.error?.data;
    if (data) {
      const parsed = contract.interface.parseError(data);
      if (parsed && parsed.name === errorName) return;
      throw new Error("expected " + errorName + ", got " + (parsed ? parsed.name : String(data)));
    }
    const message = String(error?.message ?? error);
    if (message.includes(errorName)) return;
    throw new Error("expected " + errorName + ", got: " + message);
  }
  throw new Error("expected revert " + errorName + ", but the call succeeded");
}
