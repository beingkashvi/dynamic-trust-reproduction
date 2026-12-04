import { strict as assert } from "assert";
import * as fs from "fs";
import * as path from "path";
import { balanceInvariant, toFixed } from "../scripts/lib";
import { deployMain, ROOT, setupOracles } from "./helpers";

function parseReal(text: string): number {
  return Number(text);
}

function fromFixed(value: bigint): number {
  return Number(value) / 1e18;
}

describe("In-suite parity with the frozen Python reference (s03_one_malicious, both beta modes)", function () {
  const tolerances = JSON.parse(fs.readFileSync(path.join(ROOT, "fixtures", "TOLERANCES.json"), "utf8"));
  const tol: number = tolerances.continuous_abs_tolerance.trust;

  for (const mode of ["raw", "normalized"]) {
    it("matches consensus set, flagged set, trust, stake and consensus price every round (" + mode + ")", async function () {
      const name = "s03_one_malicious__" + mode;
      const fixture = JSON.parse(fs.readFileSync(path.join(ROOT, "fixtures", "inputs", name + ".json"), "utf8"));
      const reference = JSON.parse(fs.readFileSync(path.join(ROOT, "results", "python_reference", name + ".json"), "utf8"));
      const contract = await deployMain(fixture.contract_params, mode as any);
      const oracles = await setupOracles(contract, fixture.N);
      for (let t = 0; t < fixture.T; t++) {
        for (let i = 0; i < fixture.N; i++) {
          const value = fixture.reports[t][i];
          if (value === null) continue;
          await (await contract.connect(oracles[i]).submitReport(t, toFixed(value))).wait();
        }
        await (await contract.completeRound()).wait();
        const expected = reference.rounds[t];
        const result = await contract.lastResult();
        let expectedMask = 0n;
        for (const i of expected.consensus_set) expectedMask |= 1n << BigInt(i);
        let flaggedMask = 0n;
        for (const i of expected.flagged) flaggedMask |= 1n << BigInt(i);
        assert.equal(result.consensusMask, expectedMask, "consensus set round " + t);
        assert.equal(result.flaggedMask, flaggedMask, "flagged set round " + t);
        assert.ok(Math.abs(fromFixed(result.consensusValue) - parseReal(expected.consensus_value)) <= tol, "consensus price round " + t);
        const states = await contract.getOracleStates();
        for (let i = 0; i < fixture.N; i++) {
          assert.ok(Math.abs(fromFixed(states[1][i]) - parseReal(expected.trust[i])) <= tol, "trust " + i + " round " + t);
          assert.ok(Math.abs(fromFixed(states[0][i]) - parseReal(expected.stake[i])) <= tol, "stake " + i + " round " + t);
        }
        assert.ok(await balanceInvariant(contract), "invariant round " + t);
      }
    });
  }
});
