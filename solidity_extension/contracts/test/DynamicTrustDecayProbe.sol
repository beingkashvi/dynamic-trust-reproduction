// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.19;

import "../DynamicTrustDecay.sol";

/// @notice Test-only contract. Exposes internal functions of DynamicTrustDecay for
///         arithmetic tests and for the per-operation gas probes of Table 2 (C-15).
///         Never deployed outside tests and benchmarks.
contract DynamicTrustDecayProbe is DynamicTrustDecay {
    uint256 public sink;

    constructor(Params memory p) DynamicTrustDecay(p) {}

    function mathExpNeg(uint256 x) external pure returns (uint256) {
        return _expNeg(x);
    }

    function mathSqrt(uint256 x) external pure returns (uint256) {
        return _sqrt(x);
    }

    function mathMedian(uint256[] memory values) external pure returns (uint256) {
        return _median(values);
    }

    function mathVolatility(uint256[] memory prices) external pure returns (uint256) {
        return _calculateVolatility(prices);
    }

    function mathAlpha(uint256 sigma) external view returns (uint256) {
        return _calculateAdaptiveAlpha(sigma);
    }

    function mathEdge(uint256 oldWeight, uint256 diff, uint256 alpha) external pure returns (uint256) {
        return _updateEdgeWeight(oldWeight, diff, alpha);
    }

    function mathTrust(uint256 avgWeight) external view returns (uint256) {
        return _calculateTrustScore(avgWeight);
    }

    function mathMIS(uint256[] memory adjacency) external pure returns (uint256) {
        return _extractMIS(adjacency, adjacency.length);
    }

    function probeNoop(uint256 value) external {
        sink = value;
    }

    function probeNoopArray(uint256[] memory values, uint256 value) external {
        sink = value + values.length * 0;
    }

    function probeVolatility(uint256[] memory prices) external {
        sink = _calculateVolatility(prices);
    }

    function probeAlpha(uint256 sigma) external {
        sink = _calculateAdaptiveAlpha(sigma);
    }

    function probeUpdateEdgeWeight(uint256 i, uint256 j, uint256 diff, uint256 alpha) external {
        uint256 key = i * KEY_BASE + j;
        uint256 updated = _updateEdgeWeight(edgeWeights[key], diff, alpha);
        edgeWeights[key] = updated;
        sink = updated;
    }

    function probeTrustScore(uint256 oracleId) external {
        Oracle storage o = oracles[oracleId];
        uint256 score = _calculateTrustScore(o.avgWeight);
        o.trustScore = score;
        sink = score;
    }

    function probeSlash(uint256 oracleId) external {
        _slashOracle(oracleId);
        sink = oracles[oracleId].stake;
    }

    function probeExtractMIS() external {
        uint256 n = oracles.length;
        uint256[] memory w = new uint256[](n * n);
        for (uint256 a = 0; a < n; a++) {
            for (uint256 b = a + 1; b < n; b++) {
                uint256 value = edgeWeights[a * KEY_BASE + b];
                w[a * n + b] = value;
                w[b * n + a] = value;
            }
        }
        (uint256[] memory adjacency, ) = _buildAdjacency(w, n);
        sink = _extractMIS(adjacency, n);
    }

    function probeExtractMISOnly(uint256[] memory adjacency) external {
        sink = _extractMIS(adjacency, adjacency.length);
    }
}
