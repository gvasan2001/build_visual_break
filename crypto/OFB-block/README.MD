# Build
First, in `main.py`, we see symmetric encryption implemented using **OFB (Output Feedback) mode**.

# Visual: How Output Feedback (OFB) Works
* **Step 1 (Inputs):** Start with the secret `key` (e.g., `v`) and the `plaintext` (e.g., `h`).
* **Step 2 (Generate IV):** The system generates a unique, random 16-byte **IV (Initialization Vector)**.
* **Step 3 (Create Keystream):** The system combines the `key` and the `IV` inside AES to generate a unique **keystream**.
* **Step 4 (Encrypt via XOR):** The system XORs (`⊕`) the `plaintext` with the **keystream** to produce the `ciphertext`.
* **Step 5 (Package Output):** Finally, the system prepends the 16-byte `IV` to the front of the `ciphertext` (`IV + ciphertext`) and outputs it.

# Break: How the Exploit Works
The core vulnerability comes from how the **XOR** operation works:
* `Plaintext ⊕ Keystream = Ciphertext`
* `Ciphertext ⊕ Keystream = Plaintext`

Because encryption and decryption use the exact same operation, we can break the system if the encryption function allows us to supply our own `IV`:
1. Take the output and separate the 16-byte `IV` from the actual `ciphertext`.
2. Pass that `ciphertext` (as the new input) along with the extracted `IV` back into the **same encryption function**.
3. The system repeats the build process and generates the exact same **keystream** (Step 3).
4. In Step 4, it computes `Ciphertext ⊕ Keystream`, which reverses the encryption and returns the original `plaintext` (the flag).

That is how this Output Feedback (OFB) implementation is broken.



**⚠️ Important Note:** These notes reflect my personal understanding as I learn. They may contain small mistakes—please feel free to verify the details online, and if you spot anything wrong, don't hesitate to point it out!
