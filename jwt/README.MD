# Understanding & Breaking JSON Web Tokens (JWT)

A practical guide and hands-on Python project (`main.py`) showing how JWT authentication works, why its parts are publicly readable, and three real-world ways developers accidentally break JWT security.

---

## 1. Visual: How JWT Works in Real Apps

Most web and mobile apps use JWTs after **login** to verify a user's identity and role—such as knowing whether to display an **Admin Menu** or a regular **User Menu**—without querying a session database on every request.

```text
+-------------------------------------------------------------------+
|                        JWT TOKEN STRUCTURE                        |
|                    Header . Payload . Signature                   |
+-------------------------------------------------------------------+
         |                       |                       |
         v                       v                       v
+-----------------+     +-----------------+     +-------------------+
|     HEADER      |     |     PAYLOAD     |     |     SIGNATURE     |
|-----------------|     |-----------------|     |-------------------|
| Algorithm type  |     | User data /     |     | Cryptographic     |
| e.g. "HS256"    |     | claims (user_id,|     | seal created with |
| Token type:     |     | role, exp)      |     | Header + Payload  |
| "JWT"           |     |                 |     | + SECRET_KEY      |
+-----------------+     +-----------------+     +-------------------+
         |                       |                       |
         +-----------+-----------+                       |
                     |                                   |
                     v                                   v
      PUBLICLY READABLE (Base64Url)             PROVES AUTHENTICITY
   Anyone can decode and view this!         Prevents tampering by hackers
```

### The Crazy Part (Why Header & Payload Are Public)
* **Header & Payload are NOT encrypted:** They are only **Base64Url-encoded** so the token can travel safely inside URLs and HTTP headers.
* **This is intentional, not a bug:** It allows your frontend (React, mobile app, etc.) to read the user's `username`, `role`, or expiration time (`exp`) to render the right UI menu without needing the server's `SECRET_KEY`.
* **Security relies on the Signature:** Even though anyone can *read* `"role": "user"`, nobody can *edit* it to `"role": "admin"` without breaking the **Signature**.

---

## 2. Project Setup (`main.py`)

Install `PyJWT` before running `main.py`:

```bash
pip install pyjwt
```
### `main.py` — Complete JWT Build & Break Demo

## 3. Break JWT Security

### Break #1: Putting Sensitive Secrets Inside the Payload
* **The Mistake:** A developer stores passwords, API keys, credit card details, or private secrets inside the JWT payload assuming the token is encrypted.
* **The Exploit:** Anyone who gets the token (via browser DevTools, logs, or network inspection) can Base64Url-decode the middle section in seconds and steal the secrets.
* **The Fix:** Only store non-sensitive identifiers (`user_id`, `role`, `exp`). Never put passwords or API keys in a JWT.

---

### Break #2: Decoding Without Verifying the Signature
* **The Mistake:** On the backend server, the developer disables signature verification so `jwt.decode()` only extracts the payload data without checking if the signature is real.

```python
import jwt

# UNSAFE on a backend server (skips signature check!)
unverified_data = jwt.decode(token, options={"verify_signature": False})

# SAFE on a backend server (checks signature + expiration)
verified_data = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
```

* **The Exploit:** An attacker edits `"role": "user"` to `"role": "admin"` in the payload and sends the tampered token with a fake signature. Because the server skips verification, it blindly trusts the modified payload and grants admin access.
* **The Fix:** Always pass your `SECRET_KEY` and allowed `algorithms` on the backend. Only decode without verification on the frontend for UI display.

---

### Break #3: Accepting Unsigned JWTs (`"alg": "none"`)
* **The Mistake:** The JWT specification includes an unsecured format where the header sets `"alg": "none"` and the signature is left empty (`Header.Payload.`). If a server accepts `"alg": "none"`, no secret key is required at all.

#### How the Unsigned JWT Attack Works in Code

```python
import jwt
import json
import base64

# Step 1: Attacker builds an unsigned token with "alg": "none" and empty signature
def b64url(data: dict) -> str:
    raw = json.dumps(data, separators=(",", ":")).encode("utf-8")
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode("utf-8")

header = {"alg": "none", "typ": "JWT"}
payload = {"user_id": 101, "role": "admin"}

# Notice the trailing dot '.' with NO signature after it!
unsigned_token = f"{b64url(header)}.{b64url(payload)}."

# Step 2: What happens on a VULNERABLE server vs. a SAFE server
# VULNERABLE: Server allows "none" algorithm and skips signature check
hacked_result = jwt.decode(
    unsigned_token,
    key="",
    algorithms=["none"],
    options={"verify_signature": False}
)
print("Vulnerable server accepted:", hacked_result)
# Output: {'user_id': 101, 'role': 'admin'}

# SAFE: Server enforces algorithms=["HS256"]
try:
    jwt.decode(unsigned_token, "my_super_secret_server_key", algorithms=["HS256"])
except jwt.InvalidAlgorithmError as err:
    print("Safe server blocked attack:", err)
```

* **Why This Happens:**
  1. An attacker takes a normal token, decodes the header and payload, changes `"alg"` to `"none"`, and changes `"role"` to `"admin"`.
  2. They delete the signature after the second dot (`Header.Payload.`).
  3. Older or misconfigured servers see `"alg": "none"` and treat the missing signature as valid.
* **The Fix:** Hardcode the exact expected algorithm on your server (e.g., `algorithms=["HS256"]` or `algorithms=["RS256"]`) and never include `"none"` in the allowed list.

### Break #4: Weak Secret Key (`"alg": "HS256"`)
* **The Mistake:** JWTs use different signing algorithms. While some algorithms rely on a public and private key pair, symmetric algorithms like HS256 rely on a single shared secret (similar to a password). If a developer uses a weak secret, an attacker can brute-force it, crack the token, and forge new tokens with whatever data they want.
