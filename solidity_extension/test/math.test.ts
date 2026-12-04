import { strict as assert } from "assert";
import * as fs from "fs";
import * as path from "path";
import { deployProbe, ONE, ROOT } from "./helpers";

function isqrt(x: bigint): bigint {
  if (x < 2n) return x;
  let lo = 1n;
  let hi = x;
  while (lo < hi) {
    const mid = (lo + hi + 1n) / 2n;
    if (mid * mid <= x) lo = mid;
    else hi = mid - 1n;
  }
  return lo;
}

function lcg(seed: bigint) {
  let state = seed;
  return () => {
    state = (state * 6364136223846793005n + 1442695040888963407n) % (1n << 64n);
    return state;
  };
}

describe("Fixed-point arithmetic (C-08, C-09, Listings 1-3)", function () {
  let probe: any;
  const report: string[] = [];

  before(async function () {
    probe = await deployProbe();
  });

  after(function () {
    fs.mkdirSync(path.join(ROOT, "results", "tests"), { recursive: true });
    fs.writeFileSync(path.join(ROOT, "results", "tests", "math_error_bounds.txt"), report.join("\n") + "\n");
  });

  it("_expNeg is within 64 wei (6.4e-17) of an 80-digit reference over [0, 45)", async function () {
    const reference = JSON.parse(fs.readFileSync(path.join(ROOT, "fixtures", "math_reference.json"), "utf8"));
    let worst = 0n;
    let worstX = "";
    for (const item of reference.exp_neg) {
      const got: bigint = await probe.mathExpNeg(BigInt(item.x));
      const exactFloor = BigInt(item.exact_scaled.split(".")[0]);
      const diff = got > exactFloor ? got - exactFloor : exactFloor - got;
      if (diff > worst) {
        worst = diff;
        worstX = item.x;
      }
      assert.ok(got <= ONE, "exp(-x) must not exceed 1");
    }
    report.push("expNeg cases " + reference.exp_neg.length + ", max abs error " + worst.toString() + " wei at x = " + worstX);
    assert.ok(worst <= 64n, "max error " + worst.toString());
  });

  it("_expNeg is monotonically non-increasing and returns 1e18 at 0 and 0 at the cutoff", async function () {
    assert.equal(await probe.mathExpNeg(0n), ONE);
    assert.equal(await probe.mathExpNeg(42n * ONE), 0n);
    assert.equal(await probe.mathExpNeg(10n ** 30n), 0n);
    let previous = ONE;
    for (let k = 0n; k <= 4300n; k += 7n) {
      const value: bigint = await probe.mathExpNeg((k * ONE) / 100n);
      assert.ok(value <= previous, "not monotone at " + k.toString());
      previous = value;
    }
  });

  it("_sqrt is the exact integer floor square root (Newton's method)", async function () {
    const next = lcg(12345n);
    const values: bigint[] = [0n, 1n, 2n, 3n, 4n, 15n, 16n, 17n, 10n ** 36n, 10n ** 36n - 1n, (1n << 255n) - 1n, (1n << 256n) - 1n];
    for (let i = 0n; i <= 1100n; i++) values.push(i);
    for (let k = 1n; k < 128n; k++) {
      values.push(k * k - 1n);
      values.push(k * k);
      values.push(k * k + 1n);
    }
    for (let i = 0; i < 300; i++) values.push((next() * next() * next()) % (1n << 200n));
    for (const v of values) {
      assert.equal(await probe.mathSqrt(v), isqrt(v), "sqrt mismatch at " + v.toString());
    }
    report.push("sqrt: " + values.length + " values exact (floor)");
  });

  it("_calculateVolatility equals floor(sqrt(sum((x - floor(mean))^2) / n)) and is 0 for identical reports", async function () {
    const next = lcg(777n);
    for (let trial = 0; trial < 40; trial++) {
      const n = 2 + Number(next() % 31n);
      const prices: bigint[] = [];
      for (let i = 0; i < n; i++) prices.push(2000n * ONE + (next() % (10n ** 18n)) - 5n * 10n ** 17n);
      let sum = 0n;
      for (const p of prices) sum += p;
      const mean = sum / BigInt(n);
      let squares = 0n;
      for (const p of prices) squares += (p - mean) * (p - mean);
      assert.equal(await probe.mathVolatility(prices), isqrt(squares / BigInt(n)));
    }
    const same: bigint[] = [];
    for (let i = 0; i < 20; i++) same.push(1999n * ONE + 123456n);
    assert.equal(await probe.mathVolatility(same), 0n);
  });

  it("_calculateAdaptiveAlpha follows Listing 1 and gives alphaBase at sigma 0", async function () {
    const alphaBase = 8n * 10n ** 17n;
    assert.equal(await probe.mathAlpha(0n), alphaBase);
    for (const sigma of [1n, 10n ** 9n, 5n * 10n ** 16n, ONE, 37n * ONE]) {
      const expected = (alphaBase * ONE) / (ONE + (ONE * sigma) / ONE);
      assert.equal(await probe.mathAlpha(sigma), expected);
    }
  });

  it("_updateEdgeWeight follows Listing 2 and stays between the old weight and the new difference", async function () {
    const next = lcg(99n);
    for (let i = 0; i < 100; i++) {
      const oldWeight = next() % (10n * ONE);
      const diff = next() % (10n * ONE);
      const alpha = 1n + (next() % ONE);
      const got: bigint = await probe.mathEdge(oldWeight, diff, alpha);
      const expected = ((ONE - alpha) * oldWeight) / ONE + (alpha * diff) / ONE;
      assert.equal(got, expected);
      const low = oldWeight < diff ? oldWeight : diff;
      const high = oldWeight < diff ? diff : oldWeight;
      assert.ok(got + 2n >= low && got <= high, "convexity");
    }
  });

  it("_median matches the sorted middle (mean of the two middle values, floored, for even counts)", async function () {
    const next = lcg(4242n);
    for (let trial = 0; trial < 50; trial++) {
      const n = 1 + Number(next() % 32n);
      const values: bigint[] = [];
      for (let i = 0; i < n; i++) values.push(next() % (10n ** 22n));
      const sorted = [...values].sort((a, b) => (a < b ? -1 : a > b ? 1 : 0));
      const expected = n % 2 === 1 ? sorted[(n - 1) / 2] : (sorted[n / 2 - 1] + sorted[n / 2]) / 2n;
      assert.equal(await probe.mathMedian(values), expected);
    }
  });
});
