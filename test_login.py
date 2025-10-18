import requests
import json

url = "http://localhost:8000/api/oaauth/login/"
data = {
    "email": "3066311424@qq.com",
    "password": "123456"
}

print("Testing login with email: 3066311424@qq.com and password: 123456")

response = requests.post(url, json=data)
print(f"Status Code: {response.status_code}")
print(f"Response: {response.text}")

if response.status_code == 200:
    print("Login successful!")
else:
    print("Login failed!")