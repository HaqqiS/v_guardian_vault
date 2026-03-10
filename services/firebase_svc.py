import firebase_admin
from firebase_admin import credentials, firestore

class FirebaseService:
    def __init__(self):
        cred = credentials.Certificate("serviceAccountKey.json")
        if not firebase_admin._apps:
            firebase_admin.initialize_app(cred)
        self.db = firestore.client()

    def save_credential(self, data_dict):
        # Simpan ke collection 'vault'
        self.db.collection('vault').add(data_dict)

    def get_all_credentials(self):
        return self.db.collection('vault').stream()

    def delete_credential(self, cred_id):
        self.db.collection('vault').document(cred_id).delete()

    def update_credential(self, cred_id, data_dict):
        self.db.collection('vault').document(cred_id).update(data_dict)

    def get_credential(self, cred_id):
        return self.db.collection('vault').document(cred_id).get()