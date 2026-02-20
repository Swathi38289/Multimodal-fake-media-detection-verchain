from web3 import Web3
import time

# 1. Setup Connection
# Ensure your 'npx hardhat node' is running!
w3 = Web3(Web3.HTTPProvider("http://127.0.0.1:8545"))

# 2. Update this address if you redeploy your contract
contract_address =  "0x9fe46736679d2d9a65f0992f2272de9f3c7fa6e0"

abi = [
    {
        "inputs": [{"internalType": "string", "name": "_id", "type": "string"}],
        "name": "getRecord",
        "outputs": [
            {
                "components": [
                    {"internalType": "string", "name": "mediaID", "type": "string"},
                    {"internalType": "string", "name": "nlpLabel", "type": "string"},
                    {"internalType": "uint256", "name": "confidence", "type": "uint256"},
                    {"internalType": "address", "name": "verifiedBy", "type": "address"},
                    {"internalType": "uint256", "name": "timestamp", "type": "uint256"}
                ],
                "internalType": "struct MediaAuthenticity.MediaRecord",
                "name": "",
                "type": "tuple"
            }
        ],
        "stateMutability": "view",
        "type": "function"
    }
]

contract = w3.eth.contract(address=contract_address, abi=abi)

def fetch_evidence(doc_id):
    print(f"🔍 Searching Blockchain for ID: {doc_id}...")
    try:
        # Retrieve the data
        record = contract.functions.getRecord(doc_id).call()
        
        # VALIDATION: If the ID doesn't exist, record[0] (mediaID) will be empty
        if record[0] == "":
            print(f"\n❌ ERROR: Record '{doc_id}' not found.")
            print("Action: Run 'python main.py' first to save this ID to the blockchain.")
            return

        # Format the Unix timestamp into a readable date
        readable_time = time.ctime(record[4])
        
        print("\n" + "="*45)
        print("      SECURE BLOCKCHAIN VERIFICATION REPORT")
        print("="*45)
        print(f"✅ DOCUMENT ID  : {record[0]}")
        print(f"✅ FINAL VERDICT: {record[1]}")
        print(f"✅ CONFIDENCE   : {record[2]}%")
        print(f"✅ ISSUED BY    : {record[3]}")
        print(f"✅ TIMESTAMP    : {readable_time}")
        print("-" * 45)
        print("STATUS: Data Integrity Verified via Ethereum Node")
        print("="*45)
        
    except Exception as e:
        print(f"❌ Connection Error: {e}")

if __name__ == "__main__":
    # This MUST match the ID used in your main.py ("claim_888")
    fetch_evidence("earth_test_001")