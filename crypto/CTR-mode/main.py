from Crypto.Cipher import AES
import os


KEY = b"1234567890123456" 

class StepUpCounter(object):
    def __init__(self, step_up=False):
        self.value = os.urandom(16).hex()
        self.step = 1
        self.stup = step_up

    def increment(self):
        if self.stup:
            self.newIV = hex(int(self.value, 16) + self.step)
        else:
            self.newIV = hex(int(self.value, 16) - self.step)
        
        self.value = self.newIV[2:len(self.newIV)]
        return bytes.fromhex(self.value.zfill(32))

    def __repr__(self):
        self.increment()
        return self.value

def encrypt():
    cipher = AES.new(KEY, AES.MODE_ECB)
    ctr = StepUpCounter()

    out = []
    with open("bean_flag.png", 'rb') as f:
        block = f.read(16)
        while block:
            keystream = cipher.encrypt(ctr.increment())
            xored = [a^b for a, b in zip(block, keystream)]
            out.append(bytes(xored).hex())
            block = f.read(16)

    return {"encrypted": ''.join(out)}



class decrypt(object):
    def __init__(self, step_up=False):
        self.value = None
        self.step = 1
        self.stup = step_up

    def increment(self):
        if self.stup:
            self.newIV = hex(int(self.value, 16) + self.step)
        else:
            self.newIV = hex(int(self.value, 16) - self.step)
        
        self.value = self.newIV[2:len(self.newIV)]
        self.value = bytes.fromhex(self.value.zfill(32))

    def __repr__(self):
        self.increment()
        return self.value

    def decryptimage(self):
        ciphertext=bytes.fromhex(encrypt()["encrypted"])
        a=ciphertext[:32]
        fixedbit = bytes.fromhex("89504e470d0a1a0a0000000d49484452")
        self.value = bytes([a ^ b for a, b in zip(a, fixedbit)]).hex()
        decrypted_bytes = bytearray()
        for i in range(0,len(ciphertext),16):
            block = ciphertext[i:i+32]
            self.increment()
            
            out=[a^b for a, b in zip(block, self.value)]
            decrypted_bytes.extend(out)
            self.value = (self.value).hex()
            

        with open("output.png", 'wb') as f:
                f.write(decrypted_bytes)
        print(f"[+] Successfully decrypted to output.png")

dd = decrypt()
dd.decryptimage()