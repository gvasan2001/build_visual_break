# Build
First, in `main.py`, we see symmetric encryption implemented using **CTR (Counter) mode** built on top of AES-ECB.

# Visual: How Counter (CTR) Mode Works
This program encrypts an image using the following process:
1. **Initialize Cipher & Nonce:** Take the secret `KEY` with AES-ECB and generate a random 16-byte starting `nonce` (IV).
2. **Read Image in Blocks:** Open the image as raw bytes and split it into 16-byte blocks.
3. **Generate Keystream:** For each 16-byte block, increment (or decrement) the counter/nonce and encrypt it with AES to create a new 16-byte `keystream`.
4. **Encrypt with XOR:** XOR each 16-byte image block with its corresponding `keystream` to produce the encrypted `ciphertext`.

# Break: How the Exploit Works
The core vulnerability comes from a coding typo in the counter logic: instead of subtracting `self.step` (`1`), the code accidentally subtracts `self.stup` (`False`, which equals `0`). Because `value - 0` never changes, the counter freezes and **never creates a new keystream**—meaning every 16-byte block is encrypted with the exact same `keystream`.

This allows us to break it using the **XOR** property:
* `Plaintext ⊕ Keystream = Ciphertext`
* `Ciphertext ⊕ Keystream = Plaintext`
* `Ciphertext ⊕ Plaintext = Keystream`

Because the target file is a `.png` image, it always starts with a fixed, known 16-byte header (`89 50 4e 47 0d 0a 1a 0a 00 00 00 0d 49 48 44 52`). By XORing the first 16 bytes of the `ciphertext` with this known PNG header, we recover the exact 16-byte `keystream`. Once we have the `keystream`, we XOR it across the rest of the `ciphertext` to recover the original image (`main.py` contains the code).

I also tested what happens when the bug is fixed (`- self.step`), which stops the PNG header trick from working because a fresh AES keystream is generated for every block. If anyone has ideas on whether there is another way to break the fixed version, please feel free to share!

> **⚠️ Important Note:** These notes reflect my personal understanding as I learn. They may contain small mistakes—please feel free to verify the details online, and if you spot anything wrong, don't hesitate to point it out!
