// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.19;

/// @title DynamicTrustDecay
/// @notice Research implementation of the on-chain component of Ababneh et al.,
///         Cluster Computing 29:725 (2026): AEWMA edge weights (Eq. 9), adaptive
///         alpha (Eq. 11, Listing 1), greedy minimum-degree consensus extraction
///         (Sec. 4.3), trust scores (Eq. 1) and slashing (Eq. 13, Listing 3).
/// @dev    Contract-level assumptions are labelled C-xx and documented in
///         reports/SOLIDITY_IMPLEMENTATION_PLAN.md. Not audited; not for production use.
contract DynamicTrustDecay {
    uint256 public constant PRECISION = 1e18;
    uint256 public constant MAX_ORACLES = 32;
    uint256 public constant KEY_BASE = 10000;
    uint256 public constant MAX_PRICE = 1e30;
    uint256 internal constant EXP_NEG_ONE = 367879441171442321;
    uint256 internal constant EXP_CUTOFF = 42e18;

    enum BetaMode {
        Raw,
        Normalized
    }

    struct Params {
        uint256 alphaBase;
        uint256 betaValue;
        BetaMode betaMode;
        uint256 sigmaNormal;
        uint256 theta;
        uint256 trustScale;
        uint256 lambda;
        uint256 tau;
        uint256 minStake;
        uint256 minReports;
    }

    struct Oracle {
        address account;
        uint256 stake;
        uint256 trustScore;
        uint256 avgWeight;
        uint256 lastPenalty;
        uint256 timesSlashed;
        bool active;
    }

    struct RoundResult {
        uint256 roundId;
        uint256 sigma;
        uint256 alpha;
        uint256 consensusValue;
        uint256 consensusMask;
        uint256 reporterMask;
        uint256 flaggedMask;
        uint256 edgeCount;
    }

    address public immutable owner;
    uint256 public immutable alphaBase;
    uint256 public immutable betaValue;
    BetaMode public immutable betaMode;
    uint256 public immutable theta;
    uint256 public immutable trustScale;
    uint256 public immutable lambda;
    uint256 public immutable tau;
    uint256 public immutable minStake;
    uint256 public immutable minReports;
    uint256 public sigmaNormal;

    Oracle[] internal oracles;
    mapping(address => bool) public authorized;
    mapping(address => uint256) internal indexPlusOne;
    mapping(uint256 => uint256) internal edgeWeights;

    uint256 public currentRound;
    uint256 public reportMask;
    uint256 public reportCount;
    uint256[MAX_ORACLES] internal roundPrices;
    bool public registrationClosed;

    uint256 public totalStaked;
    uint256 public totalSlashed;
    RoundResult public lastResult;
    uint256 private locked;

    event OracleAuthorized(address indexed account);
    event OracleRegistered(uint256 indexed oracleId, address indexed account, uint256 stake);
    event ReportSubmitted(uint256 indexed roundId, uint256 indexed oracleId, uint256 price);
    event OracleSlashed(uint256 indexed oracleId, uint256 penalty);
    event RoundCompleted(
        uint256 indexed roundId,
        uint256 consensusValue,
        uint256 sigma,
        uint256 alpha,
        uint256 consensusMask,
        uint256 reporterMask,
        uint256 flaggedMask,
        uint256 edgeCount
    );
    event SigmaNormalUpdated(uint256 oldValue, uint256 newValue);
    event StakeWithdrawn(uint256 indexed oracleId, uint256 amount);

    error NotOwner();
    error NotAuthorized();
    error AlreadyRegistered();
    error InsufficientStake();
    error TooManyOracles();
    error RegistrationClosed();
    error NotRegistered();
    error OracleInactive();
    error WrongRound();
    error DuplicateReport();
    error InvalidPrice();
    error QuorumNotReached();
    error RoundInProgress();
    error InvalidParameter();
    error Reentrancy();
    error TransferFailed();
    error NothingToWithdraw();

    modifier onlyOwner() {
        if (msg.sender != owner) revert NotOwner();
        _;
    }

    modifier nonReentrant() {
        if (locked == 1) revert Reentrancy();
        locked = 1;
        _;
        locked = 0;
    }

    constructor(Params memory p) {
        if (p.alphaBase == 0 || p.alphaBase > PRECISION) revert InvalidParameter();
        if (p.tau == 0 || p.tau >= PRECISION) revert InvalidParameter();
        if (p.trustScale == 0 || p.theta == 0 || p.minStake == 0) revert InvalidParameter();
        if (p.minReports == 0 || p.minReports > MAX_ORACLES) revert InvalidParameter();
        if (p.betaValue > 1e24 || p.lambda > 1e24 || p.trustScale > 1e30 || p.theta > MAX_PRICE) revert InvalidParameter();
        if (p.betaMode == BetaMode.Normalized && (p.sigmaNormal == 0 || p.sigmaNormal > MAX_PRICE)) revert InvalidParameter();
        owner = msg.sender;
        alphaBase = p.alphaBase;
        betaValue = p.betaValue;
        betaMode = p.betaMode;
        sigmaNormal = p.sigmaNormal;
        theta = p.theta;
        trustScale = p.trustScale;
        lambda = p.lambda;
        tau = p.tau;
        minStake = p.minStake;
        minReports = p.minReports;
    }

    // ------------------------------------------------------------------
    // Oracle lifecycle (Sec. 6.2; C-04, C-05, C-11)
    // ------------------------------------------------------------------

    function authorizeOracle(address account) external onlyOwner {
        if (account == address(0)) revert InvalidParameter();
        authorized[account] = true;
        emit OracleAuthorized(account);
    }

    function registerOracle() external payable {
        if (registrationClosed) revert RegistrationClosed();
        if (!authorized[msg.sender]) revert NotAuthorized();
        if (indexPlusOne[msg.sender] != 0) revert AlreadyRegistered();
        if (msg.value < minStake) revert InsufficientStake();
        if (oracles.length >= MAX_ORACLES) revert TooManyOracles();
        oracles.push(
            Oracle({account: msg.sender, stake: msg.value, trustScore: PRECISION, avgWeight: 0, lastPenalty: 0, timesSlashed: 0, active: true})
        );
        uint256 oracleId = oracles.length - 1;
        indexPlusOne[msg.sender] = oracleId + 1;
        totalStaked += msg.value;
        emit OracleRegistered(oracleId, msg.sender, msg.value);
    }

    function withdrawStake() external nonReentrant {
        uint256 oracleId = _oracleIdOf(msg.sender);
        Oracle storage o = oracles[oracleId];
        if (!o.active) revert OracleInactive();
        if (reportMask & (uint256(1) << oracleId) != 0) revert RoundInProgress();
        uint256 amount = o.stake;
        if (amount == 0) revert NothingToWithdraw();
        o.stake = 0;
        o.active = false;
        totalStaked -= amount;
        emit StakeWithdrawn(oracleId, amount);
        (bool ok, ) = msg.sender.call{value: amount}("");
        if (!ok) revert TransferFailed();
    }

    // ------------------------------------------------------------------
    // Report submission (Fig. 2 step 1)
    // ------------------------------------------------------------------

    function submitReport(uint256 roundId, uint256 price) external {
        uint256 oracleId = _oracleIdOf(msg.sender);
        if (!oracles[oracleId].active) revert OracleInactive();
        if (roundId != currentRound) revert WrongRound();
        if (price == 0 || price > MAX_PRICE) revert InvalidPrice();
        uint256 bit = uint256(1) << oracleId;
        if (reportMask & bit != 0) revert DuplicateReport();
        if (!registrationClosed) registrationClosed = true;
        reportMask |= bit;
        reportCount += 1;
        roundPrices[oracleId] = price;
        emit ReportSubmitted(roundId, oracleId, price);
    }

    // ------------------------------------------------------------------
    // Governance (Sec. 4.1.1; C-03)
    // ------------------------------------------------------------------

    function setSigmaNormal(uint256 newValue) external onlyOwner {
        if (reportCount != 0) revert RoundInProgress();
        if (newValue == 0 || newValue > MAX_PRICE) revert InvalidParameter();
        emit SigmaNormalUpdated(sigmaNormal, newValue);
        sigmaNormal = newValue;
    }

    // ------------------------------------------------------------------
    // Round processing (Algorithm 1)
    // ------------------------------------------------------------------

    function completeRound() external onlyOwner {
        if (reportCount < minReports) revert QuorumNotReached();
        RoundResult memory r;
        r.roundId = currentRound;
        r.reporterMask = reportMask;
        (uint256[] memory ids, uint256[] memory prices) = _loadReports(r.reporterMask, reportCount);

        r.sigma = _calculateVolatility(prices);
        r.alpha = _calculateAdaptiveAlpha(r.sigma);
        uint256[] memory w = _updateAllWeights(ids, prices, r.alpha);

        uint256[] memory adjacency;
        (adjacency, r.edgeCount) = _buildAdjacency(w, ids.length);
        uint256 chosen = _extractMIS(adjacency, ids.length);
        (r.consensusMask, r.flaggedMask) = _scoreAndSlash(ids, w, chosen);
        r.consensusValue = _consensusValue(prices, chosen);

        lastResult = r;
        _emitRound(r);

        for (uint256 a = 0; a < ids.length; a++) {
            roundPrices[ids[a]] = 0;
        }
        reportMask = 0;
        reportCount = 0;
        currentRound = r.roundId + 1;
    }

    function _emitRound(RoundResult memory r) internal {
        emit RoundCompleted(r.roundId, r.consensusValue, r.sigma, r.alpha, r.consensusMask, r.reporterMask, r.flaggedMask, r.edgeCount);
    }

    function _loadReports(uint256 mask, uint256 n) internal view returns (uint256[] memory ids, uint256[] memory prices) {
        ids = new uint256[](n);
        prices = new uint256[](n);
        uint256 position = 0;
        uint256 total = oracles.length;
        for (uint256 i = 0; i < total; i++) {
            if (mask & (uint256(1) << i) != 0) {
                ids[position] = i;
                prices[position] = roundPrices[i];
                position++;
            }
        }
    }

    function _updateAllWeights(uint256[] memory ids, uint256[] memory prices, uint256 alpha) internal returns (uint256[] memory w) {
        uint256 n = ids.length;
        w = new uint256[](n * n);
        for (uint256 a = 0; a < n; a++) {
            for (uint256 b = a + 1; b < n; b++) {
                uint256 key = ids[a] * KEY_BASE + ids[b];
                uint256 updated = _updateEdgeWeight(edgeWeights[key], _absDiff(prices[a], prices[b]), alpha);
                edgeWeights[key] = updated;
                w[a * n + b] = updated;
                w[b * n + a] = updated;
            }
        }
    }

    function _averageWeight(uint256[] memory w, uint256 n, uint256 a, uint256 chosen, uint256 setSize) internal pure returns (uint256) {
        uint256 sum = 0;
        for (uint256 c = 0; c < n; c++) {
            if (c != a && (chosen >> c) & 1 == 1) {
                sum += w[a * n + c];
            }
        }
        return sum / setSize;
    }

    function _scoreAndSlash(uint256[] memory ids, uint256[] memory w, uint256 chosen) internal returns (uint256 consensusMask, uint256 flaggedMask) {
        uint256 n = ids.length;
        uint256 setSize = _popcount(chosen);
        for (uint256 a = 0; a < n; a++) {
            uint256 oracleId = ids[a];
            Oracle storage o = oracles[oracleId];
            uint256 avg = _averageWeight(w, n, a, chosen, setSize);
            o.avgWeight = avg;
            uint256 score = _calculateTrustScore(avg);
            o.trustScore = score;
            if ((chosen >> a) & 1 == 1) {
                consensusMask |= uint256(1) << oracleId;
            }
            if (score < tau) {
                flaggedMask |= uint256(1) << oracleId;
                _slashOracle(oracleId);
            } else {
                o.lastPenalty = 0;
            }
        }
    }

    function _consensusValue(uint256[] memory prices, uint256 chosen) internal pure returns (uint256) {
        uint256 n = prices.length;
        uint256[] memory selected = new uint256[](_popcount(chosen));
        uint256 position = 0;
        for (uint256 a = 0; a < n; a++) {
            if ((chosen >> a) & 1 == 1) {
                selected[position] = prices[a];
                position++;
            }
        }
        return _median(selected);
    }

    // ------------------------------------------------------------------
    // Core arithmetic (Eqs. 1, 9, 10, 11, 13; Listings 1-3)
    // ------------------------------------------------------------------

    function effectiveBeta() public view returns (uint256) {
        if (betaMode == BetaMode.Raw) return betaValue;
        return (betaValue * PRECISION) / sigmaNormal;
    }

    function _calculateVolatility(uint256[] memory prices) internal pure returns (uint256) {
        uint256 n = prices.length;
        uint256 sum = 0;
        for (uint256 i = 0; i < n; i++) {
            sum += prices[i];
        }
        uint256 mean = sum / n;
        uint256 squares = 0;
        for (uint256 i = 0; i < n; i++) {
            uint256 d = _absDiff(prices[i], mean);
            squares += d * d;
        }
        return _sqrt(squares / n);
    }

    function _calculateAdaptiveAlpha(uint256 sigma) internal view returns (uint256) {
        uint256 denom = PRECISION + (effectiveBeta() * sigma) / PRECISION;
        return (alphaBase * PRECISION) / denom;
    }

    function _updateEdgeWeight(uint256 oldWeight, uint256 diff, uint256 alpha) internal pure returns (uint256) {
        uint256 decay = PRECISION - alpha;
        uint256 term1 = (decay * oldWeight) / PRECISION;
        uint256 term2 = (alpha * diff) / PRECISION;
        return term1 + term2;
    }

    function _calculateTrustScore(uint256 avgWeight) internal view returns (uint256) {
        return _expNeg((avgWeight * PRECISION) / trustScale);
    }

    function _slashOracle(uint256 oracleId) internal {
        Oracle storage o = oracles[oracleId];
        uint256 expTerm = _expNeg((lambda * o.avgWeight) / PRECISION);
        uint256 penaltyFactor = PRECISION - expTerm;
        uint256 penalty = (o.stake * penaltyFactor) / PRECISION;
        o.stake -= penalty;
        o.lastPenalty = penalty;
        o.timesSlashed += 1;
        if (o.active) {
            totalStaked -= penalty;
        }
        totalSlashed += penalty;
        emit OracleSlashed(oracleId, penalty);
    }

    // ------------------------------------------------------------------
    // Consensus extraction (Def. 2, Sec. 4.3)
    // ------------------------------------------------------------------

    function _buildAdjacency(uint256[] memory w, uint256 n) internal view returns (uint256[] memory adjacency, uint256 edges) {
        adjacency = new uint256[](n);
        for (uint256 a = 0; a < n; a++) {
            for (uint256 b = a + 1; b < n; b++) {
                if (w[a * n + b] >= theta) {
                    adjacency[a] |= uint256(1) << b;
                    adjacency[b] |= uint256(1) << a;
                    edges++;
                }
            }
        }
    }

    function _extractMIS(uint256[] memory adjacency, uint256 n) internal pure returns (uint256 chosen) {
        uint256 alive = n == 256 ? type(uint256).max : (uint256(1) << n) - 1;
        while (alive != 0) {
            uint256 best = n;
            uint256 bestDegree = type(uint256).max;
            for (uint256 v = 0; v < n; v++) {
                if ((alive >> v) & 1 == 0) continue;
                uint256 degree = _popcount(adjacency[v] & alive);
                if (degree < bestDegree) {
                    bestDegree = degree;
                    best = v;
                }
            }
            chosen |= uint256(1) << best;
            alive &= ~((uint256(1) << best) | adjacency[best]);
        }
    }

    // ------------------------------------------------------------------
    // Fixed-point helpers (C-08, C-09)
    // ------------------------------------------------------------------

    function _expNeg(uint256 x) internal pure returns (uint256) {
        if (x >= EXP_CUTOFF) return 0;
        uint256 whole = x / PRECISION;
        uint256 fraction = x % PRECISION;
        uint256 sum = PRECISION;
        uint256 term = PRECISION;
        for (uint256 k = 1; k < 40; k++) {
            term = (term * fraction) / (k * PRECISION);
            if (term == 0) break;
            sum += term;
        }
        uint256 result = (PRECISION * PRECISION) / sum;
        for (uint256 i = 0; i < whole; i++) {
            result = (result * EXP_NEG_ONE) / PRECISION;
        }
        return result;
    }

    function _sqrt(uint256 x) internal pure returns (uint256) {
        if (x == 0) return 0;
        if (x < 4) return 1;
        uint256 z = x;
        uint256 y = x / 2 + 1;
        while (y < z) {
            z = y;
            y = (x / y + y) / 2;
        }
        return z;
    }

    function _median(uint256[] memory values) internal pure returns (uint256) {
        uint256 n = values.length;
        for (uint256 i = 1; i < n; i++) {
            uint256 key = values[i];
            uint256 j = i;
            while (j > 0 && values[j - 1] > key) {
                values[j] = values[j - 1];
                j--;
            }
            values[j] = key;
        }
        if (n % 2 == 1) return values[n / 2];
        return (values[n / 2 - 1] + values[n / 2]) / 2;
    }

    function _absDiff(uint256 a, uint256 b) internal pure returns (uint256) {
        return a >= b ? a - b : b - a;
    }

    function _popcount(uint256 x) internal pure returns (uint256 count) {
        while (x != 0) {
            x &= x - 1;
            count++;
        }
    }

    function _oracleIdOf(address account) internal view returns (uint256) {
        uint256 plusOne = indexPlusOne[account];
        if (plusOne == 0) revert NotRegistered();
        return plusOne - 1;
    }

    // ------------------------------------------------------------------
    // Views
    // ------------------------------------------------------------------

    function oracleCount() external view returns (uint256) {
        return oracles.length;
    }

    function getOracle(uint256 oracleId) external view returns (Oracle memory) {
        return oracles[oracleId];
    }

    function getWeight(uint256 i, uint256 j) public view returns (uint256) {
        if (i == j) return 0;
        if (i > j) (i, j) = (j, i);
        return edgeWeights[i * KEY_BASE + j];
    }

    function getAllWeights() external view returns (uint256[] memory upper) {
        uint256 n = oracles.length;
        upper = new uint256[]((n * (n - 1)) / 2);
        uint256 k = 0;
        for (uint256 i = 0; i < n; i++) {
            for (uint256 j = i + 1; j < n; j++) {
                upper[k] = edgeWeights[i * KEY_BASE + j];
                k++;
            }
        }
    }

    function getOracleStates()
        external
        view
        returns (uint256[] memory stakes, uint256[] memory trustScores, uint256[] memory avgWeights, uint256[] memory penalties)
    {
        uint256 n = oracles.length;
        stakes = new uint256[](n);
        trustScores = new uint256[](n);
        avgWeights = new uint256[](n);
        penalties = new uint256[](n);
        for (uint256 i = 0; i < n; i++) {
            stakes[i] = oracles[i].stake;
            trustScores[i] = oracles[i].trustScore;
            avgWeights[i] = oracles[i].avgWeight;
            penalties[i] = oracles[i].lastPenalty;
        }
    }

    function lastRoundAdjacency() external view returns (uint256[] memory adjacency) {
        uint256 mask = lastResult.reporterMask;
        uint256 n = _popcount(mask);
        uint256[] memory ids = new uint256[](n);
        uint256 position = 0;
        for (uint256 i = 0; i < oracles.length; i++) {
            if ((mask >> i) & 1 == 1) {
                ids[position] = i;
                position++;
            }
        }
        uint256[] memory w = new uint256[](n * n);
        for (uint256 a = 0; a < n; a++) {
            for (uint256 b = a + 1; b < n; b++) {
                uint256 value = edgeWeights[ids[a] * KEY_BASE + ids[b]];
                w[a * n + b] = value;
                w[b * n + a] = value;
            }
        }
        (uint256[] memory local, ) = _buildAdjacency(w, n);
        adjacency = new uint256[](oracles.length);
        for (uint256 a = 0; a < n; a++) {
            uint256 global = 0;
            for (uint256 b = 0; b < n; b++) {
                if ((local[a] >> b) & 1 == 1) global |= uint256(1) << ids[b];
            }
            adjacency[ids[a]] = global;
        }
    }
}
