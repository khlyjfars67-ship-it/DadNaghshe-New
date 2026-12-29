import os, hashlib, hmac, secrets, base64, json, time

def hash_password(password):
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 310000)
    return base64.urlsafe_b64encode(salt+digest).decode()

def verify_password(password, stored):
    try:
        raw=base64.urlsafe_b64decode(stored.encode())
        actual=hashlib.pbkdf2_hmac("sha256",password.encode(),raw[:16],310000)
        return hmac.compare_digest(actual,raw[16:])
    except Exception:
        return False

def issue_token(user_id):
    secret=os.getenv("SECRET_KEY")
    if not secret: raise RuntimeError("SECRET_KEY تنظیم نشده است")
    payload=base64.urlsafe_b64encode(json.dumps(
      {"sub":int(user_id),"exp":int(time.time())+604800}
    ).encode()).decode().rstrip("=")
    sig=hmac.new(secret.encode(),payload.encode(),hashlib.sha256).hexdigest()
    return payload+"."+sig

def token_user(token):
    secret=os.getenv("SECRET_KEY")
    if not secret or not token or "." not in token: return None
    payload,sig=token.rsplit(".",1)
    good=hmac.new(secret.encode(),payload.encode(),hashlib.sha256).hexdigest()
    if not hmac.compare_digest(sig,good): return None
    try:
        obj=json.loads(base64.urlsafe_b64decode(payload+"="*(-len(payload)%4)))
        return int(obj["sub"]) if obj["exp"]>=time.time() else None
    except Exception:
        return None
