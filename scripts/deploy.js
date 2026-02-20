import { network } from "hardhat";

async function main() {
  console.log("🚀 Initializing VeriChain Deployment...");

  // Force a connection to ensure viem is loaded into the network object
  const { viem } = await network.connect();

  if (!viem) {
    throw new Error("❌ Viem plugin not found. Please check your hardhat.config.ts");
  }

  console.log("📦 Deploying MediaAuthenticity...");
  
  // Use the viem property directly from the connection
  const contract = await viem.deployContract("MediaAuthenticity");

  console.log("--------------------------------------------------");
  console.log("✅ SUCCESS: Smart Contract is Live!");
  console.log("📍 CONTRACT ADDRESS:", contract.address);
  console.log("--------------------------------------------------");
}

main().catch((error) => {
  console.error("❌ Deployment failed:", error);
  process.exit(1);
});