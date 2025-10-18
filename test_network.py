import requests
import time

# 测试连接到后端服务
try:
    start_time = time.time()
    response = requests.get('http://localhost:8000/api/oaauth/login/', timeout=10)
    end_time = time.time()
    
    print(f"Status Code: {response.status_code}")
    print(f"Response Time: {end_time - start_time:.2f} seconds")
    print(f"Response: {response.text}")
    print("Connection successful!")
except requests.exceptions.RequestException as e:
    print(f"Connection failed: {e}")