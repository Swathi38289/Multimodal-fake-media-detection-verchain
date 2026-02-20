const { buildModule } = require("@nomicfoundation/hardhat-ignition/modules");

module.exports = buildModule("MediaModule", (m) => {
  const mediaContract = m.contract("MediaAuthenticity");

  return { mediaContract };
});