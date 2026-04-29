import io
import uuid
import random
import string
from datetime import datetime, timedelta
from typing import Dict, Optional
from captcha.image import ImageCaptcha
from fastapi import HTTPException, status


class CaptchaService:
    def __init__(self):
        self.captcha_store: Dict[str, Dict] = {}
        self.image_captcha = ImageCaptcha(
            width=160,
            height=60,
            fonts=None,
            font_sizes=[40, 45, 50]
        )
    
    def generate_captcha_code(self, length: int = 4) -> str:
        return ''.join(random.choices(string.ascii_uppercase + string.digits, k=length))
    
    def create_captcha(self) -> tuple:
        captcha_id = str(uuid.uuid4())
        captcha_code = self.generate_captcha_code()
        
        self.captcha_store[captcha_id] = {
            'code': captcha_code,
            'created_at': datetime.now(),
            'expires_at': datetime.now() + timedelta(minutes=5)
        }
        
        return captcha_id, captcha_code
    
    def generate_captcha_image(self, code: str) -> bytes:
        image = self.image_captcha.generate_image(code)
        buf = io.BytesIO()
        image.save(buf, format='PNG')
        buf.seek(0)
        return buf.getvalue()
    
    def verify_captcha(self, captcha_id: str, user_code: str) -> bool:
        if not captcha_id or not user_code:
            return False
        
        captcha_data = self.captcha_store.get(captcha_id)
        
        if not captcha_data:
            return False
        
        if datetime.now() > captcha_data['expires_at']:
            del self.captcha_store[captcha_id]
            return False
        
        stored_code = captcha_data['code']
        is_valid = stored_code.upper() == user_code.upper()
        
        del self.captcha_store[captcha_id]
        
        return is_valid
    
    def cleanup_expired_captchas(self):
        now = datetime.now()
        expired_ids = [
            captcha_id for captcha_id, data in self.captcha_store.items()
            if now > data['expires_at']
        ]
        for captcha_id in expired_ids:
            del self.captcha_store[captcha_id]


captcha_service = CaptchaService()
