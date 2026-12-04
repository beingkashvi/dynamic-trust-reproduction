import { HardhatUserConfig } from "hardhat/config";
import "@nomicfoundation/hardhat-ethers";

const config: HardhatUserConfig = {
  solidity: {
    version: "0.8.19",
    settings: {
      optimizer: { enabled: true, runs: 200 },
      evmVersion: "paris",
    },
  },
  networks: {
    hardhat: {
      chainId: 31337,
      hardfork: "shanghai",
      blockGasLimit: 30000000,
      allowUnlimitedContractSize: false,
      accounts: { count: 70, accountsBalance: "100000000000000000000" },
    },
  },
  mocha: { timeout: 600000 },
};

export default config;
