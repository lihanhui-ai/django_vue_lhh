import requests
import json

# 测试从前端访问后端登录API
url = "http://localhost:5173/api/oaauth/login/"
data = {
    "email": "3066311424@qq.com",
    "password": "123456"
}

try:
    response = requests.post(url, json=data, timeout=10)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.text}")
    if response.status_code == 200:
        print("Frontend proxy connection successful!")
    else:
        print("Frontend proxy connection failed!")
except requests.exceptions.RequestException as e:
    print(f"Frontend proxy connection error: {e}")