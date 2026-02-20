import wikipedia
from transformers import pipeline
from web3 import Web3

# --- 1. SETUP ---
print("Loading AI Models (Style + Fact Checker)...")
# Style Detector (from before)
style_detector = pipeline("text-classification", model="roberta-base-openai-detector")
# NLI Model (Compares News vs Wikipedia)
fact_comparator = pipeline("text-classification", model="cross-encoder/nli-distilroberta-base")

blockchain_url = "http://127.0.0.1:8545"
w3 = Web3(Web3.HTTPProvider(blockchain_url))
contract_address = " 0x9fe46736679d2d9a65f0992f2272de9f3c7fa6e0"

# --- 2. THE CONTRACT ABI ---
abi = [
    {"inputs": [{"internalType": "string", "name": "_id", "type": "string"},{"internalType": "string", "name": "_label", "type": "string"},{"internalType": "uint256", "name": "_score", "type": "uint256"}],"name": "recordDetection","outputs": [],"stateMutability": "nonpayable","type": "function"},
    {"inputs": [{"internalType": "string", "name": "_id", "type": "string"}],"name": "getRecord","outputs": [{"components": [{"internalType": "string", "name": "mediaID", "type": "string"},{"internalType": "string", "name": "nlpLabel", "type": "string"},{"internalType": "uint256", "name": "confidence", "type": "uint256"},{"internalType": "address", "name": "verifiedBy", "type": "address"},{"internalType": "uint256", "name": "timestamp", "type": "uint256"}],"internalType": "struct MediaAuthenticity.MediaRecord","name": "","type": "tuple"}],"stateMutability": "view","type": "function"}
]
contract = w3.eth.contract(address=contract_address, abi=abi)

# --- 3. THE KNOWLEDGE LOGIC ---
def get_wikipedia_evidence(topic):
    try:
        page = wikipedia.page(topic, auto_suggest=False)
        return page.summary[:500] # Get first 500 characters
    except:
        return None

def verify_claim(claim, media_id):
    print(f"\nProcessing Claim: {claim}")
    
    # Step A: Search Wikipedia (e.g., for "Moon" if claim is about Moon)
    # We'll use the first word of the claim as a simple topic search
    topic = claim.split()[0] if "Moon" not in claim else "Moon"
    evidence = get_wikipedia_evidence(topic)
    
    final_verdict = "REAL"
    confidence = 0

    if evidence:
        print("Evidence Found on Wikipedia. Comparing...")
        # Step B: Compare Claim vs Evidence
        # result returns: 'entailment' (True), 'neutral', or 'contradiction' (Fake)
        comparison = fact_comparator({'text': evidence, 'text_pair': claim})
        label = comparison['label']
        confidence = int(comparison['score'] * 100)
        
        if label == 'contradiction':
            final_verdict = "FAKE (Fact-Checked)"
        elif label == 'entailment':
            final_verdict = "REAL (Verified)"
        else:
            final_verdict = "UNVERIFIED"
    else:
        # Fallback to style detection if no Wikipedia page found
        style = style_detector(claim)[0]
        final_verdict = style['label']
        confidence = int(style['score'] * 100)

    # Step C: Anchor to Blockchain
    account = w3.eth.accounts[0]
    print(f"Anchoring {final_verdict} to Blockchain...")
    tx_hash = contract.functions.recordDetection(media_id, final_verdict, confidence).transact({'from': account})
    w3.eth.wait_for_transaction_receipt(tx_hash)
    print(f"✅ Success! Data is now immutable on Ledger.")

# --- RUN IT ---
if __name__ == "__main__":
    #verify_claim("The moon is made of green cheese", "claim_888")
    verify_claim("The Earth is flat and does not rotate", "earth_test_001")

