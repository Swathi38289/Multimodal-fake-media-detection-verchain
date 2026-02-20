import streamlit as st
import wikipedia
from transformers import pipeline
from web3 import Web3
import time
import pandas as pd

# --- PAGE CONFIG ---
st.set_page_config(page_title="VeriChain AI", page_icon="🛡️", layout="wide")

# --- UI STYLING ---
st.markdown("""
    <style>
    .main { background-color: #0d1117; color: #ffffff; }
    .verdict-container { border: 2px solid; padding: 30px; border-radius: 15px; text-align: center; margin-bottom: 25px; }
    .stTabs [data-baseweb="tab-list"] { gap: 24px; }
    .stTabs [data-baseweb="tab"] { height: 50px; background-color: #161b22; border-radius: 4px; }
    .stTabs [aria-selected="true"] { background-color: #238636; }
    .evidence-box { padding: 15px; background-color: #0d1117; border-left: 5px solid #58a6ff; font-style: italic; }
    </style>
    """, unsafe_allow_html=True)

# --- MODELS & BLOCKCHAIN SETUP ---
@st.cache_resource
def load_models():
    # Loading the NLI cross-encoder for logical reasoning
    return pipeline("text-classification", model="cross-encoder/nli-distilroberta-base")

fact_comparator = load_models()

# Connect to Local Hardhat Node
w3 = Web3(Web3.HTTPProvider("http://127.0.0.1:8545"))

# IMPORTANT: Ensure this address matches your latest 'npx hardhat run scripts/deploy.js' output
contract_address = " 0x9fe46736679d2d9a65f0992f2272de9f3c7fa6e0"

# CORRECTED ABI: Matches the MediaRecord Struct exactly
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
    },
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

# --- HYBRID HISTORY STATE ---
if 'history_metadata' not in st.session_state:
    st.session_state.history_metadata = []

# --- TABS NAVIGATION ---
tab1, tab2 = st.tabs(["🔍 Verify News", "📜 Verification History"])

# --- TAB 1: VERIFICATION ENGINE ---
with tab1:
    st.title("🛡️ Neural Fact-Check Engine")
    user_input = st.text_area("📄 Enter Statement", height=100, placeholder="e.g., Abdul Kalam was born in October.")

    if st.button("🚀 EXECUTE VERIFICATION"):
        if not user_input:
            st.warning("Please enter a claim to verify.")
        else:
            with st.spinner("Analyzing against Blockchain & Wikipedia..."):
                try:
                    # 1. Wikipedia RAG
                    search_results = wikipedia.search(user_input)
                    if not search_results:
                        st.error("No Wikipedia results found.")
                        st.stop()
                    
                    topic = search_results[0]
                    page = wikipedia.page(topic, auto_suggest=False)
                    evidence = page.summary[:800]
                    
                    # 2. AI Inference
                    res = fact_comparator({'text': evidence, 'text_pair': user_input})[0]
                    label, score = res['label'], int(res['score'] * 100)

                    # VERDICT LOGIC
                    if label == 'contradiction' and score > 40:
                        v_text, v_color, v_icon, v_sub = "FAKE", "#FF4B4B", "❌", "CONTRADICTED BY SOURCE"
                    elif label == 'entailment' and score > 40:
                        v_text, v_color, v_icon, v_sub = "REAL", "#00FF7F", "✅", "SUPPORTED BY SOURCE"
                    else:
                        v_text, v_color, v_icon, v_sub = "UNVERIFIED", "#FFA500", "⚠️", "INCONCLUSIVE DATA"

                    # DISPLAY VERDICT
                    st.markdown(f"""
                        <div class="verdict-container" style="background-color:{v_color}10; border-color:{v_color};">
                            <h1 style="color:{v_color}; font-size: 60px; margin:0;">{v_icon} {v_text}</h1>
                            <h3 style="color:{v_color}; margin:0; letter-spacing: 2px;">{v_sub}</h3>
                        </div>
                    """, unsafe_allow_html=True)

                    # 3. BLOCKCHAIN ANCHORING
                    doc_id = f"VERI-{int(time.time())}"
                    account = w3.eth.accounts[0]
                    
                    # Record on Ledger
                    tx_hash = contract.functions.recordDetection(doc_id, v_text, score).transact({'from': account})
                    receipt = w3.eth.wait_for_transaction_receipt(tx_hash)
                    
                    st.success(f"Anchored to Block #{receipt.blockNumber}")
                    
                    st.session_state.history_metadata.append({
                        "id": doc_id,
                        "query": user_input
                    })
                
                except Exception as e:
                    st.error(f"Analysis Error: {e}")

# --- TAB 2: HISTORY ---
with tab2:
    st.header("📜 On-Chain Verification Ledger")
    if not st.session_state.history_metadata:
        st.info("No records found in this session.")
    else:
        history_data = []
        for item in reversed(st.session_state.history_metadata):
            try:
                # This is where the error was happening. Added explicit call.
                record = contract.functions.getRecord(item['id']).call()
                history_data.append({
                    "Document ID": record[0],
                    "Claim Searched": item['query'],
                    "Verdict": record[1],
                    "Confidence": f"{record[2]}%",
                    "Timestamp": time.ctime(record[4])
                })
            except Exception:
                # Skip records that exist in session but not on the current blockchain state
                continue
        
        if history_data:
            st.table(pd.DataFrame(history_data))
        else:
            st.warning("History exists in session, but records were not found on the current blockchain. Please re-verify claims.")

st.divider()
st.caption("VeriChain Engine | Blockchain + AI Intelligence | 2026")