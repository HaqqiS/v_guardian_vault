
from flask import Flask, render_template, request, redirect, session, flash, url_for
import os
from core.security import VaultSecurity
from services.firebase_svc import FirebaseService
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = os.getenv('SECRET_KEY', 'kunci_rahasia_untuk_session')
db_svc = FirebaseService()

# --- User Management ---
def get_user(username):
    user_ref = db_svc.db.collection('users').document(username).get()
    if user_ref.exists:
        return user_ref.to_dict()
    return None

@app.route('/')
def index():
    if 'user' in session:
        return redirect(url_for('dashboard'))
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        if not username or not password:
            flash('Username dan password wajib diisi!', 'error')
            return redirect(url_for('register'))
        if get_user(username):
            flash('Username sudah terdaftar!', 'error')
            return redirect(url_for('register'))
        hashed_pw = generate_password_hash(password)
        db_svc.db.collection('users').document(username).set({
            'username': username,
            'password': hashed_pw
        })
        flash('Registrasi berhasil! Silakan login.', 'success')
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        if not username or not password:
            flash('Username dan password wajib diisi!', 'error')
            return redirect(url_for('login'))
        user = get_user(username)
        if not user or not check_password_hash(user['password'], password):
            flash('Username atau password salah!', 'error')
            return redirect(url_for('login'))
        session['user'] = username
        flash('Login berhasil!', 'success')
        return redirect(url_for('dashboard'))
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('user', None)
    flash('Berhasil logout.', 'success')
    return redirect(url_for('login'))

# --- Vault Dashboard ---
def get_master_pwd(username):
    # Untuk demo, master password = password user (bisa diubah ke field terpisah)
    user = get_user(username)
    return user['password'] if user else None


# Dashboard: tampil & tambah credential
@app.route('/dashboard', methods=['GET', 'POST'])
def dashboard():
    if 'user' not in session:
        return redirect(url_for('login'))
    username = session['user']
    master_pwd_hash = get_master_pwd(username)
    if not master_pwd_hash:
        flash('User tidak ditemukan!', 'error')
        return redirect(url_for('login'))
    security = VaultSecurity(master_pwd_hash)

    # Handle tambah credential
    if request.method == 'POST':
        cred_type = request.form.get('type')
        title = request.form.get('title')
        cred_username = request.form.get('cred_username')
        cred_password = request.form.get('cred_password')
        url = request.form.get('url')
        package_name = request.form.get('package_name')
        if not title or not cred_username or not cred_password:
            flash('Semua field wajib diisi!', 'error')
        else:
            encrypted_pwd = security.encrypt_data(cred_password)
            data = {
                'type': cred_type,
                'title': title,
                'username': cred_username,
                'pwd': encrypted_pwd,
                'url': url if cred_type == 'web' else '',
                'package_name': package_name if cred_type == 'app' else '',
            }
            db_svc.save_credential(data)
            flash('Credential berhasil ditambahkan!', 'success')
        return redirect(url_for('dashboard'))

    # Tampilkan data
    try:
        raw_data = db_svc.get_all_credentials()
    except Exception as e:
        flash(f'Error mengambil data: {str(e)}', 'error')
        return redirect(url_for('login'))
    vault_items = []
    for doc in raw_data:
        d = doc.to_dict()
        d['id'] = doc.id
        try:
            d['decrypted_pwd'] = security.decrypt_data(d['pwd'])
        except Exception as e:
            d['decrypted_pwd'] = f"[Error Dekripsi: {str(e)}]"
        vault_items.append(d)
    return render_template('dashboard.html', items=vault_items, user=username)

# Hapus credential
@app.route('/delete/<cred_id>', methods=['POST'])
def delete_credential(cred_id):
    if 'user' not in session:
        return redirect(url_for('login'))
    try:
        db_svc.delete_credential(cred_id)
        flash('Credential berhasil dihapus!', 'success')
    except Exception as e:
        flash(f'Gagal menghapus: {str(e)}', 'error')
    return redirect(url_for('dashboard'))

# Edit credential (form & update)
@app.route('/edit/<cred_id>', methods=['GET', 'POST'])
def edit_credential(cred_id):
    if 'user' not in session:
        return redirect(url_for('login'))
    username = session['user']
    master_pwd_hash = get_master_pwd(username)
    security = VaultSecurity(master_pwd_hash)
    cred_doc = db_svc.get_credential(cred_id)
    if not cred_doc:
        flash('Credential tidak ditemukan!', 'error')
        return redirect(url_for('dashboard'))
    cred = cred_doc.to_dict()
    cred['id'] = cred_id
    try:
        cred['decrypted_pwd'] = security.decrypt_data(cred['pwd'])
    except Exception as e:
        cred['decrypted_pwd'] = f"[Error Dekripsi: {str(e)}]"

    if request.method == 'POST':
        cred_type = request.form.get('type')
        title = request.form.get('title')
        cred_username = request.form.get('cred_username')
        cred_password = request.form.get('cred_password')
        url = request.form.get('url')
        package_name = request.form.get('package_name')
        if not title or not cred_username or not cred_password:
            flash('Semua field wajib diisi!', 'error')
        else:
            encrypted_pwd = security.encrypt_data(cred_password)
            data = {
                'type': cred_type,
                'title': title,
                'username': cred_username,
                'pwd': encrypted_pwd,
                'url': url if cred_type == 'web' else '',
                'package_name': package_name if cred_type == 'app' else '',
            }
            db_svc.update_credential(cred_id, data)
            flash('Credential berhasil diupdate!', 'success')
            return redirect(url_for('dashboard'))
    return render_template('edit_credential.html', cred=cred)

if __name__ == '__main__':
    app.run(debug=True, port=5050)