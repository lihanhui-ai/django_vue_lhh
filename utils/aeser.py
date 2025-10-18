import base64
import hashlib
try:
    from Crypto.Cipher import AES
    from Crypto.Random import get_random_bytes
    from Crypto.Util.Padding import pad, unpad
except ImportError:
    try:
        from Cryptodome.Cipher import AES
        from Cryptodome.Random import get_random_bytes
        from Cryptodome.Util.Padding import pad, unpad
    except ImportError:
        raise ImportError("无法导入 Crypto 或 Cryptodome 模块，请确保已安装 pycryptodome 或 pycryptodomex")


class AESCipher(object):
    def __init__(self, key):
        self.key = hashlib.sha256(key.encode()).digest()

    def encrypt(self, raw):
        # 将明文转换为字节
        data = raw.encode('utf-8')
        
        # 生成随机 IV
        iv = get_random_bytes(AES.block_size)
        
        # 创建加密器
        cipher = AES.new(self.key, AES.MODE_CBC, iv)
        
        # 填充并加密
        padded_data = pad(data, AES.block_size)
        ciphertext = cipher.encrypt(padded_data)
        
        # 返回 IV 和密文的组合，经过 Base64 编码并转换为字符串
        return base64.b64encode(iv + ciphertext).decode('utf-8')

    def decrypt(self, enc):
        # Base64 解码
        enc = base64.b64decode(enc)
        
        # 提取 IV 和密文
        iv = enc[:AES.block_size]
        ciphertext = enc[AES.block_size:]
        
        # 创建解密器
        cipher = AES.new(self.key, AES.MODE_CBC, iv)
        
        # 解密并去除填充
        padded_data = cipher.decrypt(ciphertext)
        data = unpad(padded_data, AES.block_size)
        
        # 返回明文字符串
        return data.decode('utf-8')


# 使用示例
# aes = AESCipher('1234567890123456')
# encrypted = aes.encrypt('123456')
# print(encrypted)
# decrypted = aes.decrypt(encrypted)
# print(decrypted)