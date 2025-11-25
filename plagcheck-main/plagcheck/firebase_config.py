import sys
import Cryptodome  # from pycryptodomex

# Fix: Firebase requires 'Crypto', but we map it to 'Cryptodome'
sys.modules['Crypto'] = Cryptodome

import pyrebase

firebaseConfig = {
    "apiKey": "AIzaSyDBDTKz0mAHAYOr6OAVZo1WfxO-JaJKwLY",
    "authDomain": "contentauthenticity.firebaseapp.com",
    "databaseURL": "",
    "projectId": "contentauthenticity",
    "storageBucket": "contentauthenticity.firebasestorage.app",
    "messagingSenderId": "271096201288",
    "appId": "1:271096201288:web:509cafb9375275f473987d",
    "measurementId": "G-PNJ4GDBT80"
}

firebase = pyrebase.initialize_app(firebaseConfig)
auth = firebase.auth()
db = firebase.database()
storage = firebase.storage()
