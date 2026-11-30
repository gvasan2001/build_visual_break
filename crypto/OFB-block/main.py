from Crypto.Cipher import AES
import os

KEY = b"1234567890123456" 
FLAG="crypto{0fb_15_5ymm37r1c4l_!!!11!}"

def encrypt_flag():
    iv = os.urandom(16)

    cipher = AES.new(KEY, AES.MODE_OFB, iv)
    encrypted = cipher.encrypt(FLAG.encode())
    ciphertext = iv.hex() + encrypted.hex()

    return {"ciphertext": ciphertext}


def encrypt(plaintext, iv):
    plaintext = bytes.fromhex(plaintext)
    iv = bytes.fromhex(iv)
    if len(iv) != 16:
        return {"error": "IV length must be 16"}

    cipher = AES.new(KEY, AES.MODE_OFB, iv)
    encrypted = cipher.encrypt(plaintext)
    ciphertext = encrypted.hex()

    return {"ciphertext": ciphertext}

hexvalue = encrypt_flag()["ciphertext"]
hexvalue="cba4a9ea003cce856ab8b736b8e59d49f92fabfe9d7cfcbc4fa9211be72cd45334d81422d7c714191ffc3ed1a7a7e364f2"
decrypt=encrypt(hexvalue[32:],hexvalue[0:32])
print(decrypt)