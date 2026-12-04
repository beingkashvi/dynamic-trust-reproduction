import { strict as assert } from "assert";
import { ethers } from "hardhat";
import { balanceInvariant } from "../scripts/lib";
import { deployMain, deployProbe, expectRevert, frozenParams, honestPrices, ONE, setupOracles, submitAll } from "./helpers";

describe("Access control and registration (C-04, C-05)", function () {
  it("rejects registration by an unauthorized address", async function () {
    const contract = await deployMain();
    const [, stranger] = await ethers.getSigners();
    await expectRevert(contract.connect(stranger).registerOracle({ value: ONE }), "NotAuthorized", contract);
  });

  it("rejects duplicate registration and keeps identities unique", async function () {
    const contract = await deployMain();
    const [, oracle] = await ethers.getSigners();
    await (await contract.authorizeOracle(oracle.address)).wait();
    await (await contract.connect(oracle).registerOracle({ value: ONE })).wait();
    await expectRevert(contract.connect(oracle).registerOracle({ value: ONE }), "AlreadyRegistered", contract);
    assert.equal(await contract.oracleCount(), 1n);
  });

  it("enforces the minimum stake (default 1 ETH, Sec. 6.2)", async function () {
    const contract = await deployMain();
    const [, oracle] = await ethers.getSigners();
    await (await contract.authorizeOracle(oracle.address)).wait();
    await expectRevert(contract.connect(oracle).registerOracle({ value: ONE - 1n }), "InsufficientStake", contract);
    await (await contract.connect(oracle).registerOracle({ value: 2n * ONE })).wait();
    assert.equal((await contract.getOracle(0)).stake, 2n * ONE);
  });

  it("only the owner may authorize, complete rounds or change sigma_normal", async function () {
    const contract = await deployMain();
    const [, other] = await ethers.getSigners();
    await expectRevert(contract.connect(other).authorizeOracle(other.address), "NotOwner", contract);
    await expectRevert(contract.connect(other).completeRound(), "NotOwner", contract);
    await expectRevert(contract.connect(other).setSigmaNormal(1n), "NotOwner", contract);
  });

  it("closes registration once round 0 receives its first report", async function () {
    const contract = await deployMain();
    const signers = await ethers.getSigners();
    const oracles = await setupOracles(contract, 3);
    await (await contract.connect(oracles[0]).submitReport(0, 2000n * ONE)).wait();
    await (await contract.authorizeOracle(signers[10].address)).wait();
    await expectRevert(contract.connect(signers[10]).registerOracle({ value: ONE }), "RegistrationClosed", contract);
  });

  it("refuses the 33rd oracle (MAX_ORACLES = 32)", async function () {
    const contract = await deployMain();
    await setupOracles(contract, 32);
    const signers = await ethers.getSigners();
    await (await contract.authorizeOracle(signers[40].address)).wait();
    await expectRevert(contract.connect(signers[40]).registerOracle({ value: ONE }), "TooManyOracles", contract);
  });

  it("validates constructor parameters", async function () {
    const base = frozenParams();
    const bad: any[] = [
      { alphaBase: "0" },
      { alphaBase: (ONE + 1n).toString() },
      { tau: "0" },
      { tau: ONE.toString() },
      { trustScale: "0" },
      { theta: "0" },
      { minStake: "0" },
      { minReports: 0 },
      { minReports: 33 },
      { betaMode: 1, sigmaNormal: "0" },
    ];
    for (const override of bad) {
      const factory = await ethers.getContractFactory("DynamicTrustDecay");
      const params: any = { ...base, ...override };
      const args = {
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
      };
      await expectRevert(factory.deploy(args), "InvalidParameter", factory);
    }
  });
});

describe("Report submission and round lifecycle", function () {
  it("rejects reports from unregistered addresses", async function () {
    const contract = await deployMain();
    const [, stranger] = await ethers.getSigners();
    await expectRevert(contract.connect(stranger).submitReport(0, ONE), "NotRegistered", contract);
  });

  it("rejects duplicate submissions in the same round", async function () {
    const contract = await deployMain();
    const oracles = await setupOracles(contract, 2);
    await (await contract.connect(oracles[0]).submitReport(0, 2000n * ONE)).wait();
    await expectRevert(contract.connect(oracles[0]).submitReport(0, 2001n * ONE), "DuplicateReport", contract);
  });

  it("rejects reports for past or future rounds", async function () {
    const contract = await deployMain({ minReports: 2 });
    const oracles = await setupOracles(contract, 2);
    await expectRevert(contract.connect(oracles[0]).submitReport(1, ONE), "WrongRound", contract);
    await submitAll(contract, oracles, 0, [2000n * ONE, 2000n * ONE]);
    await (await contract.completeRound()).wait();
    await expectRevert(contract.connect(oracles[0]).submitReport(0, ONE), "WrongRound", contract);
    await (await contract.connect(oracles[0]).submitReport(1, ONE)).wait();
  });

  it("rejects zero and out-of-range prices", async function () {
    const contract = await deployMain();
    const oracles = await setupOracles(contract, 1);
    await expectRevert(contract.connect(oracles[0]).submitReport(0, 0n), "InvalidPrice", contract);
    await expectRevert(contract.connect(oracles[0]).submitReport(0, 10n ** 30n + 1n), "InvalidPrice", contract);
  });

  it("refuses completeRound below quorum and resets round state after completion", async function () {
    const contract = await deployMain({ minReports: 3 });
    const oracles = await setupOracles(contract, 4);
    await (await contract.connect(oracles[0]).submitReport(0, 2000n * ONE)).wait();
    await (await contract.connect(oracles[1]).submitReport(0, 2000n * ONE)).wait();
    await expectRevert(contract.completeRound(), "QuorumNotReached", contract);
    await (await contract.connect(oracles[2]).submitReport(0, 2000n * ONE)).wait();
    await (await contract.completeRound()).wait();
    assert.equal(await contract.currentRound(), 1n);
    assert.equal(await contract.reportCount(), 0n);
    assert.equal(await contract.reportMask(), 0n);
  });

  it("refuses a sigma_normal change while a round has reports (C-03) and allows it between rounds", async function () {
    const contract = await deployMain({ minReports: 2 }, "normalized");
    const oracles = await setupOracles(contract, 2);
    await (await contract.connect(oracles[0]).submitReport(0, 2000n * ONE)).wait();
    await expectRevert(contract.setSigmaNormal(10n ** 17n), "RoundInProgress", contract);
    await (await contract.connect(oracles[1]).submitReport(0, 2000n * ONE)).wait();
    await (await contract.completeRound()).wait();
    await (await contract.setSigmaNormal(10n ** 17n)).wait();
    assert.equal(await contract.sigmaNormal(), 10n ** 17n);
  });

  it("missing oracles keep their weights and trust score (C-07)", async function () {
    const contract = await deployMain({ minReports: 3 });
    const oracles = await setupOracles(contract, 4);
    await submitAll(contract, oracles, 0, [2000n * ONE, 2000n * ONE, 2001n * ONE, 2005n * ONE]);
    await (await contract.completeRound()).wait();
    const before03 = await contract.getWeight(0, 3);
    const before13 = await contract.getWeight(1, 3);
    const trust3 = (await contract.getOracle(3)).trustScore;
    await submitAll(contract, oracles.slice(0, 3), 1, [2000n * ONE, 2002n * ONE, 2001n * ONE]);
    await (await contract.completeRound()).wait();
    assert.equal(await contract.getWeight(0, 3), before03);
    assert.equal(await contract.getWeight(1, 3), before13);
    assert.equal((await contract.getOracle(3)).trustScore, trust3);
    const result = await contract.lastResult();
    assert.equal(result.reporterMask, 7n);
  });
});

describe("Stake accounting, slashing and reentrancy (C-10, C-11, C-12)", function () {
  it("keeps contract balance = active stakes + slashed funds through repeated slashing, and stake never goes negative", async function () {
    const contract = await deployMain({ minReports: 11 });
    const oracles = await setupOracles(contract, 20);
    let previousStake = ONE;
    let slashCount = 0n;
    for (let round = 0; round < 25; round++) {
      const prices = honestPrices(20);
      prices[19] = 2000n * ONE + 50n * ONE;
      await submitAll(contract, oracles, round, prices);
      await (await contract.completeRound()).wait();
      assert.ok(await balanceInvariant(contract), "invariant at round " + round);
      const o = await contract.getOracle(19);
      assert.ok(o.stake <= previousStake, "stake increased");
      assert.ok(o.stake >= 0n);
      previousStake = o.stake;
      slashCount = o.timesSlashed;
    }
    assert.ok(slashCount >= 20n, "attacker slashed repeatedly: " + slashCount.toString());
    let staked = 0n;
    for (let i = 0; i < 20; i++) staked += (await contract.getOracle(i)).stake;
    assert.equal(staked, await contract.totalStaked());
  });

  it("a penalty never exceeds the available stake, even at extreme average weight", async function () {
    const probe = await deployProbe({ minReports: 2 });
    const oracles = await setupOracles(probe, 2);
    await submitAll(probe, oracles, 0, [ONE, 10n ** 30n]);
    await (await probe.completeRound()).wait();
    for (let i = 0; i < 5; i++) {
      const before = (await probe.getOracle(1)).stake;
      await (await probe.probeSlash(1)).wait();
      const after = (await probe.getOracle(1)).stake;
      assert.ok(after <= before && after >= 0n);
    }
    assert.ok(await balanceInvariant(probe));
  });

  it("trust recovery does not restore previously slashed stake", async function () {
    const contract = await deployMain({ minReports: 11 });
    const oracles = await setupOracles(contract, 20);
    for (let round = 0; round < 6; round++) {
      const prices = honestPrices(20);
      prices[19] = 2003n * ONE;
      await submitAll(contract, oracles, round, prices);
      await (await contract.completeRound()).wait();
    }
    assert.ok((await contract.getOracle(19)).stake < ONE, "attacker was slashed");
    const tau = BigInt(frozenParams().tau);
    let round = 6;
    let stakeAtRecovery = -1n;
    while (round < 40) {
      await submitAll(contract, oracles, round, honestPrices(20));
      await (await contract.completeRound()).wait();
      round++;
      const o = await contract.getOracle(19);
      if (o.trustScore >= tau) {
        stakeAtRecovery = o.stake;
        break;
      }
    }
    assert.ok(stakeAtRecovery >= 0n, "trust recovered above tau");
    assert.ok(stakeAtRecovery < ONE, "slashed stake is not restored on recovery");
    for (let extra = 0; extra < 10; extra++) {
      await submitAll(contract, oracles, round, honestPrices(20));
      await (await contract.completeRound()).wait();
      round++;
    }
    const later = await contract.getOracle(19);
    assert.ok(later.trustScore >= tau);
    assert.equal(later.stake, stakeAtRecovery, "stake neither restored nor reduced after recovery");
    assert.ok(await balanceInvariant(contract));
  });

  it("blocks reentrancy into withdrawStake and submitReport; the attacker receives its stake exactly once", async function () {
    const contract = await deployMain({ minReports: 1 });
    const attacker = await (await ethers.getContractFactory("ReentrantOracle")).deploy(await contract.getAddress());
    await (await contract.authorizeOracle(await attacker.getAddress())).wait();
    await (await attacker.register({ value: 3n * ONE })).wait();
    const victims = await setupOracles(contract, 2);
    await (await attacker.attack()).wait();
    assert.equal(await attacker.receivedCount(), 1n);
    assert.equal(await attacker.receivedTotal(), 3n * ONE);
    assert.equal(await attacker.reentryWithdrawBlocked(), true);
    assert.equal(await attacker.reentrySubmitBlocked(), true);
    assert.equal((await contract.getOracle(0)).stake, 0n);
    assert.equal((await contract.getOracle(0)).active, false);
    assert.ok(await balanceInvariant(contract));
    await expectRevert(attacker.attack(), "OracleInactive", contract);
    await expectRevert(attacker.submit(0, ONE), "OracleInactive", contract);
    assert.equal(victims.length, 2);
  });

  it("refuses withdrawal while the oracle's report for the open round is pending", async function () {
    const contract = await deployMain({ minReports: 2 });
    const oracles = await setupOracles(contract, 2);
    await (await contract.connect(oracles[0]).submitReport(0, 2000n * ONE)).wait();
    await expectRevert(contract.connect(oracles[0]).withdrawStake(), "RoundInProgress", contract);
  });
});

describe("Consensus manipulation and resource limits", function () {
  it("an attacker cannot report for another oracle, finalize rounds or alter parameters", async function () {
    const contract = await deployMain({ minReports: 2 });
    const oracles = await setupOracles(contract, 3);
    await (await contract.connect(oracles[2]).submitReport(0, 9000n * ONE)).wait();
    await expectRevert(contract.connect(oracles[2]).submitReport(0, 9000n * ONE), "DuplicateReport", contract);
    await expectRevert(contract.connect(oracles[2]).completeRound(), "NotOwner", contract);
    await expectRevert(contract.connect(oracles[2]).setSigmaNormal(1n), "NotOwner", contract);
    await expectRevert(contract.connect(oracles[2]).authorizeOracle(oracles[2].address), "NotOwner", contract);
  });

  it("a separated attacker minority is excluded from the consensus set and the consensus price (Proposition 1 regime)", async function () {
    const contract = await deployMain({ minReports: 11 });
    const oracles = await setupOracles(contract, 20);
    const prices = honestPrices(20);
    for (const a of [17, 18, 19]) prices[a] = 2010n * ONE;
    await submitAll(contract, oracles, 0, prices);
    await (await contract.completeRound()).wait();
    const result = await contract.lastResult();
    assert.equal(result.consensusMask, (1n << 17n) - 1n);
    const sortedHonest = prices.slice(0, 17).sort((a, b) => (a < b ? -1 : 1));
    assert.equal(result.consensusValue, sortedHonest[8]);
  });

  it("completeRound at N = 32 fits within the 30M block gas limit in the first (cold-storage) round", async function () {
    const contract = await deployMain({ minReports: 17 });
    const oracles = await setupOracles(contract, 32);
    const prices = honestPrices(32);
    for (const a of [29, 30, 31]) prices[a] = 2003n * ONE;
    await submitAll(contract, oracles, 0, prices);
    const receipt = await (await contract.completeRound()).wait();
    assert.ok(receipt.gasUsed < 30000000n, "gas " + receipt.gasUsed.toString());
  });

  it("completeRound with too little gas reverts atomically and leaves the round open", async function () {
    const contract = await deployMain({ minReports: 11 });
    const oracles = await setupOracles(contract, 20);
    await submitAll(contract, oracles, 0, honestPrices(20));
    let reverted = false;
    try {
      await (await contract.completeRound({ gasLimit: 500000 })).wait();
    } catch (error) {
      reverted = true;
    }
    assert.equal(reverted, true);
    assert.equal(await contract.currentRound(), 0n);
    assert.equal(await contract.reportCount(), 20n);
    assert.equal(await contract.getWeight(0, 1), 0n);
    await (await contract.completeRound()).wait();
    assert.equal(await contract.currentRound(), 1n);
  });
});
