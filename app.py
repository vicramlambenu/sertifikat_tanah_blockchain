from flask import Flask, jsonify, request, render_template, send_from_directory
from uuid import uuid4
from blockchain import Blockchain
import os
import hashlib
from werkzeug.utils import secure_filename

app = Flask(__name__)

# Konfigurasi upload file
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'pdf'}

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Inisialisasi blockchain
node_identifier = str(uuid4()).replace('-', '')
blockchain = Blockchain()

# Fungsi bantu
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def hash_file(file_path):
    sha256 = hashlib.sha256()
    with open(file_path, "rb") as f:
        for block in iter(lambda: f.read(4096), b""):
            sha256.update(block)
    return sha256.hexdigest()


@app.route('/')
def index():
    chain = blockchain.chain
    return render_template('index.html', chain=chain)


@app.route('/mine', methods=['GET'])
def mine():
    last_block = blockchain.last_block
    last_proof = last_block['proof']
    proof = blockchain.proof_of_work(last_proof)

    blockchain.new_transaction(
        pemilik="Miner",
        id_pemilik=node_identifier,
        lokasi="Server"
    )

    block = blockchain.new_block(proof)

    # render template yang menampilkan blok hasil mining
    return render_template('mine.html', block=block)

    # Beri reward ke miner
    blockchain.new_transaction(
        pemilik="Miner",
        id_pemilik=node_identifier,
        lokasi="Server"
    )

    block = blockchain.new_block(proof)

    response = {
        'message': "Blok baru telah ditambang",
        'index': block['index'],
        'transactions': block['transactions'],
        'proof': block['proof'],
        'previous_hash': block['previous_hash'],
    }
    return jsonify(response), 200


@app.route('/transactions/new', methods=['POST'])
def new_transaction():
    pemilik = request.form.get('pemilik')
    id_pemilik = request.form.get('id_pemilik')
    lokasi = request.form.get('lokasi')
    file = request.files.get('file')

    if not pemilik or not id_pemilik or not lokasi:
        return jsonify({'message': 'Semua field harus diisi!'}), 400

    file_hash = None
    file_url = None

    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(file_path)
        file_hash = hash_file(file_path)
        file_url = f"/uploads/{filename}"

    index = blockchain.new_transaction(
        pemilik=pemilik,
        id_pemilik=id_pemilik,
        lokasi=lokasi,
        file_hash=file_hash,
        file_url=file_url
    )

    response = {'message': f'Transaksi akan ditambahkan ke Blok {index}'}
    return jsonify(response), 201


@app.route('/uploads/<path:filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)


@app.route('/chain', methods=['GET'])
def full_chain():
    response = {
        'chain': blockchain.chain,
        'length': len(blockchain.chain),
    }
    return jsonify(response), 200


if __name__ == '__main__':
    app.run(debug=True)
