# 🤖 Simple Chatbot - KHTN Lab 2

Ứng dụng Chatbot đơn giản sử dụng **Streamlit** (Frontend) và **FastAPI** (Backend), tích hợp **Firebase Firestore** để lưu trữ dữ liệu và **Google OAuth** để xác thực người dùng.

## 📁 Cấu trúc dự án

```
TDTT_LAB_2/
├── backend/
│   ├── main.py                  # FastAPI server (API endpoints, auth, Firestore)
│   └── serviceAccountKey.json   # Firebase credentials (không đưa lên GitHub)
├── frontend/
│   └── app.py                   # Streamlit UI (đăng nhập Google, chat, lịch sử)
├── .streamlit/
│   └── secrets.toml             # Google OAuth config (không đưa lên GitHub)
├── .gitignore
├── requirements.txt
└── README.md
```

## ⚙️ Cài đặt environment

### 1. Yêu cầu hệ thống
- Python 3.10+
- Tài khoản Firebase (có Firestore Database)
- Google Cloud OAuth 2.0 Client ID

### 2. Cài đặt dependencies

```bash
pip install -r requirements.txt
```

### 3. Cấu hình Firebase

Tải file `serviceAccountKey.json` từ **Firebase Console** → Project Settings → Service Accounts → Generate new private key, rồi đặt vào thư mục `backend/`.

### 4. Cấu hình Google OAuth

Tạo file `.streamlit/secrets.toml` với nội dung:

```toml
[auth]
redirect_uri = "http://localhost:8501/oauth2callback"
cookie_secret = "your_random_secret_string"
expose_tokens = ["id"]

[auth.google]
client_id = "YOUR_GOOGLE_CLIENT_ID"
client_secret = "YOUR_GOOGLE_CLIENT_SECRET"
server_metadata_url = "https://accounts.google.com/.well-known/openid-configuration"
```

> **Lưu ý:** Trên Google Cloud Console, thêm `http://localhost:8501/oauth2callback` vào **Authorized redirect URIs** của OAuth Client.

## 🚀 Hướng dẫn chạy

### Chạy Backend (Terminal 1)

```bash
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

Backend sẽ chạy tại: `http://127.0.0.1:8000`

### Chạy Frontend (Terminal 2)

```bash
streamlit run frontend/app.py
```

Frontend sẽ mở tại: `http://localhost:8501`

## 🔐 Luồng xác thực

1. Người dùng nhấn **"Đăng nhập bằng Google"** trên giao diện Streamlit.
2. Streamlit chuyển hướng sang trang đăng nhập Google (OIDC).
3. Sau khi đăng nhập thành công, Frontend nhận được **ID Token**.
4. Mỗi request gửi lên Backend đều kèm theo ID Token trong header `Authorization: Bearer <token>`.
5. Backend xác thực token bằng thư viện `google-auth` trước khi xử lý request.

## 📡 API Endpoints

| Method | Endpoint       | Mô tả                         | Auth |
|--------|----------------|--------------------------------|------|
| GET    | `/`            | Kiểm tra server đang chạy     | ❌   |
| GET    | `/health`      | Health check                   | ❌   |
| POST   | `/auth/login`  | Xác thực token, trả thông tin  | ✅   |
| GET    | `/auth/me`     | Lấy thông tin user hiện tại    | ✅   |
| POST   | `/chat`        | Gửi tin nhắn và nhận phản hồi | ✅   |
| GET    | `/history`     | Xem lịch sử chat của user     | ✅   |

## 🎥 Video Demo

[Link video demo](https://youtu.be/hIhKIB_x5kA)

## 👤 Thông tin sinh viên

- **Họ tên:** Nguyễn Hữu Phát
- **MSSV:** 24120116
- **Lớp:** 24CTT5