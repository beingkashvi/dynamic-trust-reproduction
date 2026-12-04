import { strict as assert } from "assert";
import { deployProbe } from "./helpers";

function lcg(seed: bigint) {
  let state = seed;
  return () => {
    state = (state * 6364136223846793005n + 1442695040888963407n) % (1n << 64n);
    return state;
  };
}

function greedyReference(adjacency: bigint[]): bigint {
  const n = adjacency.length;
  const alive: boolean[] = [];
  for (let v = 0; v < n; v++) alive.push(true);
  let chosen = 0n;
  let remaining = n;
  while (remaining > 0) {
    let best = -1;
    let bestDegree = n + 1;
    for (let v = 0; v < n; v++) {
      if (!alive[v]) continue;
      let degree = 0;
      for (let u = 0; u < n; u++) {
        if (alive[u] && ((adjacency[v] >> BigInt(u)) & 1n) === 1n) degree++;
      }
      if (degree < bestDegree) {
        bestDegree = degree;
        best = v;
      }
    }
    chosen |= 1n << BigInt(best);
    alive[best] = false;
    remaining--;
    for (let u = 0; u < n; u++) {
      if (alive[u] && ((adjacency[best] >> BigInt(u)) & 1n) === 1n) {
        alive[u] = false;
        remaining--;
      }
    }
  }
  return chosen;
}

function randomGraph(next: () => bigint, n: number, densityPercent: bigint): bigint[] {
  const adjacency: bigint[] = [];
  for (let v = 0; v < n; v++) adjacency.push(0n);
  for (let a = 0; a < n; a++) {
    for (let b = a + 1; b < n; b++) {
      if (next() % 100n < densityPercent) {
        adjacency[a] |= 1n << BigInt(b);
        adjacency[b] |= 1n << BigInt(a);
      }
    }
  }
  return adjacency;
}

function isIndependent(adjacency: bigint[], set: bigint): boolean {
  for (let v = 0; v < adjacency.length; v++) {
    if (((set >> BigInt(v)) & 1n) === 1n && (adjacency[v] & set) !== 0n) return false;
  }
  return true;
}

function isMaximal(adjacency: bigint[], set: bigint): boolean {
  for (let v = 0; v < adjacency.length; v++) {
    if (((set >> BigInt(v)) & 1n) === 0n && (adjacency[v] & set) === 0n) return false;
  }
  return true;
}

describe("Consensus extraction (Sec. 4.3): greedy minimum degree, ties by lowest index", function () {
  let probe: any;

  before(async function () {
    probe = await deployProbe();
  });

  it("matches an independent greedy implementation on 400 random graphs (N 1-32, density 0-100%)", async function () {
    const next = lcg(20261204n);
    for (let trial = 0; trial < 400; trial++) {
      const n = 1 + Number(next() % 32n);
      const density = next() % 101n;
      const adjacency = randomGraph(next, n, density);
      const got: bigint = await probe.mathMIS(adjacency);
      assert.equal(got, greedyReference(adjacency), "trial " + trial);
      assert.ok(isIndependent(adjacency, got), "independent");
      assert.ok(isMaximal(adjacency, got), "maximal");
    }
  });

  it("breaks ties by the lowest index: an edgeless graph returns everyone; a single edge drops its higher endpoint", async function () {
    const empty: bigint[] = [];
    for (let i = 0; i < 20; i++) empty.push(0n);
    assert.equal(await probe.mathMIS(empty), (1n << 20n) - 1n);
    const single = [...empty];
    single[3] = 1n << 7n;
    single[7] = 1n << 3n;
    const got: bigint = await probe.mathMIS(single);
    assert.equal((got >> 3n) & 1n, 1n);
    assert.equal((got >> 7n) & 1n, 0n);
  });

  it("a complete graph returns node 0 only (all degrees tie)", async function () {
    const n = 20;
    const adjacency: bigint[] = [];
    for (let v = 0; v < n; v++) adjacency.push(((1n << BigInt(n)) - 1n) & ~(1n << BigInt(v)));
    assert.equal(await probe.mathMIS(adjacency), 1n);
  });

  it("Proposition 1: with honest nodes edge-free and every attacker adjacent to every honest node, the result is exactly the honest set", async function () {
    const next = lcg(31337n);
    for (let trial = 0; trial < 100; trial++) {
      const n = 4 + Number(next() % 29n);
      const attackers = 1 + Number(next() % BigInt(Math.floor((n - 1) / 2)));
      const adjacency: bigint[] = [];
      for (let v = 0; v < n; v++) adjacency.push(0n);
      const attackerSet = new Set<number>();
      while (attackerSet.size < attackers) attackerSet.add(Number(next() % BigInt(n)));
      for (const a of attackerSet) {
        for (let h = 0; h < n; h++) {
          if (attackerSet.has(h)) continue;
          adjacency[a] |= 1n << BigInt(h);
          adjacency[h] |= 1n << BigInt(a);
        }
      }
      for (const a of attackerSet) {
        for (const b of attackerSet) {
          if (a !== b && next() % 2n === 0n) {
            adjacency[a] |= 1n << BigInt(b);
            adjacency[b] |= 1n << BigInt(a);
          }
        }
      }
      let honest = 0n;
      for (let v = 0; v < n; v++) if (!attackerSet.has(v)) honest |= 1n << BigInt(v);
      assert.equal(await probe.mathMIS(adjacency), honest, "trial " + trial);
    }
  });

  it("is deterministic: repeated calls on the same graph give the same set", async function () {
    const next = lcg(5n);
    const adjacency = randomGraph(next, 32, 40n);
    const first: bigint = await probe.mathMIS(adjacency);
    for (let i = 0; i < 5; i++) assert.equal(await probe.mathMIS(adjacency), first);
  });
});
