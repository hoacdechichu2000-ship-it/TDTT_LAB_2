from fastapi import FastAPI, HTTPException, Depends, Security, status
import firebase_admin
from firebase_admin import credentials, firestore, auth
from pydantic import BaseModel
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from google.oauth2 import id_token
from google.auth.transport import requests as google_requests
from typing import Optional
import os
import json
import base64

try:
    import tomllib
except ImportError:
    import tomli as tomllib

# Khởi tạo Firebase
json_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "serviceAccountKey.json")

if os.path.exists(json_path):
    try:
        with open(json_path, 'r') as f:
            config = json.load(f)
            if "private_key" in config:
                config["private_key"] = config["private_key"].replace("\\n", "\n").strip()
            cred = credentials.Certificate(config)
            firebase_admin.initialize_app(cred)
            print("Firebase initialized with serviceAccountKey.json")
    except Exception as e:
        print(f"Error initializing Firebase with JSON: {e}")
        # Try fallback if JSON fails
        firebase_admin.initialize_app() # This might use default credentials if available
else:
    # Fallback to secrets.toml (for production environments)
    def get_firebase_config():
        secrets_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".streamlit", "secrets.toml")
        if os.path.exists(secrets_path):
            with open(secrets_path, "rb") as f:
                secrets = tomllib.load(f)
                config = secrets.get("firebase", {})
                if "private_key_b64" in config:
                    config["private_key"] = base64.b64decode(config["private_key_b64"]).decode("utf-8")
                elif "private_key" in config:
                    pk = config["private_key"]
                    if isinstance(pk, list):
                        config["private_key"] = "\n".join(pk)
                    else:
                        config["private_key"] = pk.replace("\\n", "\n")
                return config
        return {}

    firebase_config = get_firebase_config()
    if firebase_config:
        cred = credentials.Certificate(firebase_config)
        firebase_admin.initialize_app(cred)
        print("Firebase initialized with secrets.toml")
    else:
        print("Error: No Firebase configuration found!")

db = firestore.client()

app = FastAPI()

class ChatMessage(BaseModel):
    user_id: str
    message: str

security = HTTPBearer()

# Google Client ID (từ frontend/secrets.toml)
GOOGLE_CLIENT_ID = "517459896762-bitcac84931pt12ppmuo2k9185ms3o3t.apps.googleusercontent.com"

def get_current_user(res: HTTPAuthorizationCredentials = Depends(security)):
    token = res.credentials
    try:
        # Sử dụng thư viện google-auth để verify token trực tiếp từ Google
        # thay vì qua Firebase (vì token sinh ra từ Streamlit Native Auth)
        decoded_token = id_token.verify_oauth2_token(
            token, google_requests.Request(), GOOGLE_CLIENT_ID
        )
        return decoded_token
    except Exception as e:
        print(f"Token error: {e}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Invalid token: {str(e)}",
        )

@app.get("/")
def read_root():
    return {"status": "Backend is running"}

@app.get("/health") # Yêu cầu 4
def health_check():
    return {"status": "healthy"}

@app.get("/auth/me") # Endpoint xác thực: trả về thông tin user hiện tại
def auth_me(user: dict = Depends(get_current_user)):
    return {
        "email": user.get("email"),
        "name": user.get("name"),
        "picture": user.get("picture"),
        "logged_in": True
    }

@app.post("/auth/login") # Endpoint xác thực: verify token và trả về thông tin
def auth_login(user: dict = Depends(get_current_user)):
    return {
        "message": "Login successful",
        "email": user.get("email"),
        "name": user.get("name"),
    }

@app.post("/chat") # Feature chính
def chat(data: ChatMessage, user: dict = Depends(get_current_user)):
    user_id = user.get("email")
    
    # Giả lập xử lý chatbot
    bot_response = f"Bot trả lời cho {user.get('name', 'bạn')}: {data.message}"
    
    # Lưu vào Database (Yêu cầu 3.5)
    db.collection("chats").add({
        "user_id": user_id,
        "user_msg": data.message,
        "bot_msg": bot_response,
        "timestamp": firestore.SERVER_TIMESTAMP
    })
    
    return {"response": bot_response}

@app.get("/history") # Endpoint đọc dữ liệu
def get_history(user: dict = Depends(get_current_user)):
    user_id = user.get("email")
    docs = db.collection("chats").where("user_id", "==", user_id).stream()
    history = [doc.to_dict() for doc in docs]
    return {"history": history}