// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.19;

interface IDynamicTrustDecay {
    function registerOracle() external payable;

    function withdrawStake() external;

    function submitReport(uint256 roundId, uint256 price) external;
}

/// @notice Test-only malicious oracle. Re-enters withdrawStake (and tries
///         submitReport) from its receive hook and records what happened.
contract ReentrantOracle {
    IDynamicTrustDecay public target;
    uint256 public receivedCount;
    uint256 public receivedTotal;
    bool public reentryWithdrawBlocked;
    bool public reentrySubmitBlocked;

    constructor(address targetAddress) {
        target = IDynamicTrustDecay(targetAddress);
    }

    function register() external payable {
        target.registerOracle{value: msg.value}();
    }

    function submit(uint256 roundId, uint256 price) external {
        target.submitReport(roundId, price);
    }

    function attack() external {
        target.withdrawStake();
    }

    receive() external payable {
        receivedCount += 1;
        receivedTotal += msg.value;
        try target.withdrawStake() {
            reentryWithdrawBlocked = false;
        } catch {
            reentryWithdrawBlocked = true;
        }
        try target.submitReport(0, 1e18) {
            reentrySubmitBlocked = false;
        } catch {
            reentrySubmitBlocked = true;
        }
    }
}
