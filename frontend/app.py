import streamlit as st
import requests
import json
import os

BACKEND_URL = "http://127.0.0.1:8000"

st.set_page_config(page_title="KHTN Lab 2 - Chatbot", layout="wide")
st.title("🤖 Simple Chatbot - KHTN Lab 2")

# Sử dụng tính năng Auth mới của Streamlit (Native OIDC)
if not st.user.is_logged_in:
    st.info("Vui lòng đăng nhập để tiếp tục")
    if st.button("Đăng nhập bằng Google"):
        st.login("google")
else:
    user = st.user
    user_id = user.email
    # Lấy ID Token từ tokens đã expose trong secrets.toml
    id_token = user.tokens.get('id') 
    headers = {"Authorization": f"Bearer {id_token}"} if id_token else {}
    
    st.sidebar.success(f"Chào mừng, {user.name}!")
    if st.sidebar.button("Đăng xuất"):
        st.logout()
    
    # Nhập liệu cho Feature chính
    user_input = st.text_input("Bạn muốn hỏi gì?")
    
    if st.button("Gửi"):
        if user_input:
            # Gửi request lên Backend (Yêu cầu 3.4)
            res = requests.post(f"{BACKEND_URL}/chat", 
                                json={"user_id": user_id, "message": user_input},
                                headers=headers)
            if res.status_code == 200:
                st.write(f"**Bot:** {res.json()['response']}")
            else:
                st.error(f"Lỗi kết nối Backend: {res.text}")

    # Hiển thị dữ liệu đã lưu (Yêu cầu 5)
    if st.sidebar.button("Xem lịch sử chat"):
        history_res = requests.get(f"{BACKEND_URL}/history", headers=headers)
        if history_res.status_code == 200:
            for chat in history_res.json()['history']:
                st.text(f"Bạn: {chat['user_msg']} -> Bot: {chat['bot_msg']}")
        else:
            st.error(f"Lỗi khi lấy lịch sử: {history_res.text}")