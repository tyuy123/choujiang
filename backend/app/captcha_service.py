import io
import uuid
import random
import string
from datetime import datetime, timedelta
from typing import Dict
from PIL import Image, ImageDraw, ImageFont


class CaptchaService:
    def __init__(self):
        self.captcha_store: Dict[str, Dict] = {}
        self.width = 160
        self.height = 50
        self.font_size = 32
    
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
    
    def get_random_color(self, start: int = 0, end: int = 255) -> tuple:
        return (
            random.randint(start, end),
            random.randint(start, end),
            random.randint(start, end)
        )
    
    def generate_captcha_image(self, code: str) -> bytes:
        bg_color = self.get_random_color(230, 255)
        image = Image.new('RGB', (self.width, self.height), bg_color)
        draw = ImageDraw.Draw(image)
        
        try:
            font = ImageFont.truetype("arial.ttf", self.font_size)
        except:
            try:
                font = ImageFont.truetype("/Windows/Fonts/arial.ttf", self.font_size)
            except:
                font = ImageFont.load_default()
        
        for _ in range(3):
            x1 = random.randint(0, self.width)
            y1 = random.randint(0, self.height)
            x2 = random.randint(0, self.width)
            y2 = random.randint(0, self.height)
            draw.line([(x1, y1), (x2, y2)], fill=self.get_random_color(150, 200), width=1)
        
        for _ in range(50):
            x = random.randint(0, self.width)
            y = random.randint(0, self.height)
            draw.point((x, y), fill=self.get_random_color(100, 200))
        
        text_colors = [
            (220, 0, 0), (0, 100, 220), (0, 150, 0), 
            (150, 0, 150), (220, 100, 0), (0, 130, 130)
        ]
        
        char_width = self.width // 4
        
        for i, char in enumerate(code):
            left, top, right, bottom = font.getbbox(char)
            char_w = right - left
            char_h = bottom - top
            
            x = i * char_width + (char_width - char_w) // 2 + random.randint(-3, 3)
            y = (self.height - char_h) // 2 - top + random.randint(-3, 3)
            color = random.choice(text_colors)
            
            draw.text(
                (x, y),
                char,
                font=font,
                fill=color
            )
        
        for _ in range(2):
            x1 = random.randint(0, self.width)
            y1 = random.randint(0, self.height)
            x2 = random.randint(0, self.width)
            y2 = random.randint(0, self.height)
            draw.line([(x1, y1), (x2, y2)], fill=self.get_random_color(80, 150), width=1)
        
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
