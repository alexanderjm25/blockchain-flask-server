from flask import Flask, request, jsonify
from web3 import Web3
import json
import os

app = Flask(__name__)

# Configura la conexión con tu proveedor (Infura o Alchemy)
infura_url = f"https://sepolia.infura.io/v3/{os.environ.get('INFURA_API_KEY')}"
web3 = Web3(Web3.HTTPProvider(infura_url))

private_key = os.environ.get('da666f426d8562dad1a5d6685d8a6b9e6d81e0a0791582a41d8b3744a448e7ad')
account = web3.eth.account.from_key(private_key)
address = account.address

contract_address = os.environ.get('0x549aa2fe7c8580faf5644c8cbbf5d7040f29b83d')

# ABI del contrato
abi = json.loads("""
[
    {
        "inputs": [
            {"internalType": "int256", "name": "_temperatura", "type": "int256"},
            {"internalType": "int256", "name": "_humedad", "type": "int256"}
        ],
        "name": "guardarLectura",
        "outputs": [],
        "stateMutability": "nonpayable",
        "type": "function"
    }
]
""")

contract = web3.eth.contract(address=contract_address, abi=abi)

@app.route('/enviar', methods=['POST'])
def enviar_datos():
    data = request.get_json()
    temperatura = int(data.get("temperatura"))
    humedad = int(data.get("humedad"))

    nonce = web3.eth.get_transaction_count(address)
    txn = contract.functions.guardarLectura(temperatura, humedad).build_transaction({
        'chainId': 11155111,  # Sepolia
        'gas': 200000,
        'gasPrice': web3.to_wei('5', 'gwei'),
        'nonce': nonce
    })

    signed_txn = web3.eth.account.sign_transaction(txn, private_key)
    tx_hash = web3.eth.send_raw_transaction(signed_txn.rawTransaction)

    return jsonify({
        "status": "ok",
        "tx_hash": web3.to_hex(tx_hash),
        "etherscan": f"https://sepolia.etherscan.io/tx/{web3.to_hex(tx_hash)}"
    })

@app.route('/', methods=['GET'])
def home():
    return "Servidor Flask Blockchain funcionando 🚀"

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)