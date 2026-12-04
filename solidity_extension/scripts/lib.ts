import { ethers } from "hardhat";

export const SCALE = 10n ** 18n;

export function toFixed(decimal: string): bigint {
  const negative = decimal.startsWith("-");
  if (negative) throw new Error("negative price " + decimal);
  const parts = decimal.split(".");
  const whole = BigInt(parts[0]);
  let fraction = parts.length > 1 ? parts[1] : "";
  if (fraction.length > 18) throw new Error("more than 18 decimals: " + decimal);
  fraction = fraction.padEnd(18, "0");
  return whole * SCALE + BigInt(fraction);
}

export interface ContractParams {
  alphaBase: string;
  betaValue: string;
  betaMode: number;
  sigmaNormal: string;
  theta: string;
  trustScale: string;
  lambda: string;
  tau: string;
  minStake: string;
  minReports: number;
}

export async function deployWith(params: ContractParams, contractName = "DynamicTrustDecay") {
  const factory = await ethers.getContractFactory(contractName);
  const contract = await factory.deploy({
    alphaBase: BigInt(params.alphaBase),
    betaValue: BigInt(params.betaValue),
    betaMode: params.betaMode,
    sigmaNormal: BigInt(params.sigmaNormal),
    theta: BigInt(params.theta),
    trustScale: BigInt(params.trustScale),
    lambda: BigInt(params.lambda),
    tau: BigInt(params.tau),
    minStake: BigInt(params.minStake),
    minReports: params.minReports,
  });
  await contract.waitForDeployment();
  return contract;
}

export async function registerOracles(contract: any, n: number, stake: bigint) {
  const signers = await ethers.getSigners();
  const oracles = signers.slice(1, n + 1);
  const gas: bigint[] = [];
  for (const oracle of oracles) {
    await (await contract.authorizeOracle(oracle.address)).wait();
    const receipt = await (await contract.connect(oracle).registerOracle({ value: stake })).wait();
    gas.push(receipt.gasUsed);
  }
  return { oracles, gas };
}

export async function balanceInvariant(contract: any): Promise<boolean> {
  const balance = await ethers.provider.getBalance(await contract.getAddress());
  const staked = await contract.totalStaked();
  const slashed = await contract.totalSlashed();
  return balance === staked + slashed;
}
