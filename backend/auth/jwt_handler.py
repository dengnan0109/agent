import jwt
from datetime import datetime, timezone, timedelta
from passlib.context import CryptContext
from backend.config import get_settings

# Python 3.14 / bcrypt 4.1+ 兼容性修复
# passlib 1.7.4 与新版 bcrypt 不完全兼容，使用 bcrypt 原生 API 兜底
try:
    pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
    # 触发后端加载以检测兼容性
    pwd_context.hash("test")
except (ValueError, AttributeError):
    print("[WARN] passlib bcrypt 后端不兼容，切换为 bcrypt 原生模式")
    import bcrypt as _bcrypt
    pwd_context = None

    def hash_password(password: str) -> str:
        return _bcrypt.hashpw(password.encode(), _bcrypt.gensalt()).decode()

    def verify_password(plain_password: str, hashed_password: str) -> bool:
        return _bcrypt.checkpw(plain_password.encode(), hashed_password.encode())
else:
    def hash_password(password: str) -> str:
        return pwd_context.hash(password)

    def verify_password(plain_password: str, hashed_password: str) -> bool:
        return pwd_context.verify(plain_password, hashed_password)
