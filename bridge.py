from web3 import Web3

# 1. Connect to your local Blockchain node
# Make sure the terminal running 'npx hardhat node' is still active!
blockchain_url = "http://127.0.0.1:8545"
w3 = Web3(Web3.HTTPProvider(blockchain_url))

# 2. Your specific contract address from the deployment output
contract_address = " 0x9fe46736679d2d9a65f0992f2272de9f3c7fa6e0"

# 3. The ABI: This tells Python how to call 'recordDetection' in your Solidity code
abi = [
    {
        "inputs": [
            {"internalType": "string", "name": "_id", "type": "string"},
            {"internalType": "string", "name": "_label", "type": "string"},
            {"internalType": "uint256", "name": "_score", "type": "uint256"}
        ],
        "name": "recordDetection",
        "outputs": [],
        "stateMutability": "nonpayable",
        "type": "function"
    }
]

# Create the contract object
contract = w3.eth.contract(address=contract_address, abi=abi)

def anchor_detection(media_id, label, confidence_score):
    # Use the first test account provided by Hardhat
    account = w3.eth.accounts[0]
    
    print(f"Anchoring data for {media_id} to Blockchain...")
    
    # Send the transaction (we multiply score by 100 to handle decimals in Solidity)
    tx_hash = contract.functions.recordDetection(
        media_id, 
        label, 
        int(confidence_score * 100)
    ).transact({'from': account})
    
    # Wait for the block to be confirmed
    receipt = w3.eth.wait_for_transaction_receipt(tx_hash)
    print(f"✅ Block Mined! Transaction Hash: {receipt.transactionHash.hex()}")
    return receipt.transactionHash.hex()

if __name__ == "__main__":
    # Test a dummy detection
    anchor_detection("test_video_123", "FAKE", 0.98)