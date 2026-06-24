import json
import os
import requests
import streamlit as st

API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000").rstrip("/")
st.title("API 응답 검사")
st.caption("리뷰 중 필요한 공개 GET API를 직접 호출합니다.")

path = st.selectbox(
    "Endpoint",
    ["/api/health", "/api/catalog/categories", "/api/catalog/products", "/api/cms/pages/home", "/api/schema/"],
)
if st.button("호출"):
    try:
        response = requests.get(f"{API_BASE_URL}{path}", timeout=5)
        st.write("HTTP", response.status_code)
        try:
            st.code(json.dumps(response.json(), ensure_ascii=False, indent=2), language="json")
        except ValueError:
            st.code(response.text[:5000])
    except requests.RequestException as exc:
        st.error(f"API 연결 실패: {exc}")
