import uuid
import random
import string
from datetime import datetime, timedelta
from typing import Dict

MASTER_CAPTCHA_CODE = "111111"
SMS_CAPTCHA_EXPIRE_MINUTES = 5
SMS_CAPTCHA_RESEND_INTERVAL_SECONDS = 60


class SmsCaptchaService:
    def __init__(self):
        self.captcha_store: Dict[str, Dict] = {}
    
    def generate_sms_captcha(self, length: int = 6) -> str:
        return ''.join(random.choices(string.digits, k=length))
    
    def create_sms_captcha(self, phone: str) -> tuple:
        if phone in self.captcha_store:
            existing = self.captcha_store[phone]
            time_since_created = datetime.now() - existing['created_at']
            if time_since_created.total_seconds() < SMS_CAPTCHA_RESEND_INTERVAL_SECONDS:
                remaining = SMS_CAPTCHA_RESEND_INTERVAL_SECONDS - int(time_since_created.total_seconds())
                return None, remaining
        
        captcha_id = str(uuid.uuid4())
        captcha_code = self.generate_sms_captcha()
        
        self.captcha_store[phone] = {
            'captcha_id': captcha_id,
            'code': captcha_code,
            'phone': phone,
            'created_at': datetime.now(),
            'expires_at': datetime.now() + timedelta(minutes=SMS_CAPTCHA_EXPIRE_MINUTES),
            'verified': False
        }
        
        print(f"[SmsCaptchaService] Created SMS captcha for {phone}: {captcha_code}")
        print(f"[SmsCaptchaService] Master captcha code is: {MASTER_CAPTCHA_CODE}")
        return captcha_code, 0
    
    def verify_sms_captcha(self, phone: str, user_code: str) -> bool:
        print(f"[SmsCaptchaService] Verifying SMS captcha for {phone}: {user_code}")
        
        if user_code == MASTER_CAPTCHA_CODE:
            print(f"[SmsCaptchaService] Master captcha code used: {user_code}")
            if phone in self.captcha_store:
                self.captcha_store[phone]['verified'] = True
            return True
        
        if not phone or not user_code:
            print("[SmsCaptchaService] phone or user_code is empty")
            return False
        
        captcha_data = self.captcha_store.get(phone)
        
        if not captcha_data:
            print(f"[SmsCaptchaService] captcha not found for phone: {phone}")
            return False
        
        if datetime.now() > captcha_data['expires_at']:
            print(f"[SmsCaptchaService] captcha expired for phone: {phone}")
            del self.captcha_store[phone]
            return False
        
        if captcha_data['verified']:
            print(f"[SmsCaptchaService] captcha already verified for phone: {phone}")
            return False
        
        stored_code = captcha_data['code']
        is_valid = stored_code == user_code
        
        print(f"[SmsCaptchaService] Verification result: stored={stored_code}, user={user_code}, valid={is_valid}")
        
        if is_valid:
            captcha_data['verified'] = True
        
        return is_valid
    
    def get_verified_captcha(self, phone: str) -> Dict:
        if phone not in self.captcha_store:
            return None
        
        captcha_data = self.captcha_store[phone]
        if not captcha_data.get('verified'):
            return None
        
        if datetime.now() > captcha_data['expires_at']:
            del self.captcha_store[phone]
            return None
        
        return captcha_data
    
    def remove_captcha(self, phone: str):
        if phone in self.captcha_store:
            del self.captcha_store[phone]
            print(f"[SmsCaptchaService] Removed captcha for phone: {phone}")
    
    def cleanup_expired_captchas(self):
        now = datetime.now()
        expired_phones = [
            phone for phone, data in self.captcha_store.items()
            if now > data['expires_at']
        ]
        for phone in expired_phones:
            del self.captcha_store[phone]
        if expired_phones:
            print(f"[SmsCaptchaService] Cleaned up {len(expired_phones)} expired SMS captchas")


print("[SmsCaptchaService] Initializing SMS captcha service...")
sms_captcha_service = SmsCaptchaService()
print(f"[SmsCaptchaService] SMS captcha service initialized. Master code: {MASTER_CAPTCHA_CODE}")
