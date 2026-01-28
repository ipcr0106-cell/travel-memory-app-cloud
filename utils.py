"""
유틸리티 함수 모듈
이미지 GPS 추출, 이미지 처리 등
"""

import base64
from io import BytesIO
from datetime import datetime
from typing import Optional, Tuple
from PIL import Image
import piexif


def extract_gps_from_image(image_bytes: bytes) -> Optional[Tuple[float, float]]:
    """
    이미지에서 GPS 좌표 추출
    Returns: (위도, 경도) 또는 None
    """
    try:
        image = Image.open(BytesIO(image_bytes))
        
        # EXIF 데이터 확인
        if 'exif' not in image.info:
            return None
        
        exif_dict = piexif.load(image.info['exif'])
        
        if piexif.GPSIFD.GPSLatitude not in exif_dict.get('GPS', {}):
            return None
        
        gps_data = exif_dict['GPS']
        
        # 위도 추출
        lat = gps_data[piexif.GPSIFD.GPSLatitude]
        lat_ref = gps_data.get(piexif.GPSIFD.GPSLatitudeRef, b'N')
        latitude = convert_to_degrees(lat)
        if lat_ref == b'S' or lat_ref == 'S':
            latitude = -latitude
        
        # 경도 추출
        lon = gps_data[piexif.GPSIFD.GPSLongitude]
        lon_ref = gps_data.get(piexif.GPSIFD.GPSLongitudeRef, b'E')
        longitude = convert_to_degrees(lon)
        if lon_ref == b'W' or lon_ref == 'W':
            longitude = -longitude
        
        return (latitude, longitude)
    
    except Exception as e:
        print(f"GPS 추출 오류: {e}")
        return None


def convert_to_degrees(value) -> float:
    """EXIF GPS 값을 도(degrees)로 변환"""
    d = float(value[0][0]) / float(value[0][1])
    m = float(value[1][0]) / float(value[1][1])
    s = float(value[2][0]) / float(value[2][1])
    return d + (m / 60.0) + (s / 3600.0)


def extract_datetime_from_image(image_bytes: bytes) -> Optional[datetime]:
    """이미지에서 촬영 날짜/시간 추출"""
    try:
        image = Image.open(BytesIO(image_bytes))
        
        if 'exif' not in image.info:
            return None
        
        exif_dict = piexif.load(image.info['exif'])
        
        # DateTimeOriginal 태그 확인
        if piexif.ExifIFD.DateTimeOriginal in exif_dict.get('Exif', {}):
            date_str = exif_dict['Exif'][piexif.ExifIFD.DateTimeOriginal]
            if isinstance(date_str, bytes):
                date_str = date_str.decode('utf-8')
            return datetime.strptime(date_str, '%Y:%m:%d %H:%M:%S')
        
        return None
    
    except Exception as e:
        print(f"날짜 추출 오류: {e}")
        return None


def image_to_base64(image_bytes: bytes, max_size: int = 800) -> str:
    """
    이미지를 Base64로 변환 (리사이즈 포함)
    """
    try:
        image = Image.open(BytesIO(image_bytes))
        
        # RGBA를 RGB로 변환 (JPEG 호환성)
        if image.mode in ('RGBA', 'P'):
            image = image.convert('RGB')
        
        # 이미지 리사이즈
        ratio = min(max_size / image.width, max_size / image.height)
        if ratio < 1:
            new_size = (int(image.width * ratio), int(image.height * ratio))
            image = image.resize(new_size, Image.Resampling.LANCZOS)
        
        # Base64로 변환
        buffer = BytesIO()
        image.save(buffer, format='JPEG', quality=85)
        return base64.b64encode(buffer.getvalue()).decode('utf-8')
    
    except Exception as e:
        print(f"이미지 변환 오류: {e}")
        return ""


def create_thumbnail(image_bytes: bytes, size: int = 150) -> str:
    """썸네일 생성 (Base64)"""
    try:
        image = Image.open(BytesIO(image_bytes))
        
        # RGBA를 RGB로 변환
        if image.mode in ('RGBA', 'P'):
            image = image.convert('RGB')
        
        # 정사각형 크롭 후 리사이즈
        width, height = image.size
        min_dim = min(width, height)
        left = (width - min_dim) // 2
        top = (height - min_dim) // 2
        image = image.crop((left, top, left + min_dim, top + min_dim))
        image = image.resize((size, size), Image.Resampling.LANCZOS)
        
        # Base64로 변환
        buffer = BytesIO()
        image.save(buffer, format='JPEG', quality=80)
        return base64.b64encode(buffer.getvalue()).decode('utf-8')
    
    except Exception as e:
        print(f"썸네일 생성 오류: {e}")
        return ""


def format_date(dt: datetime) -> str:
    """날짜 포맷팅"""
    if dt:
        return dt.strftime('%Y년 %m월 %d일')
    return ""


def format_datetime(dt: datetime) -> str:
    """날짜+시간 포맷팅"""
    if dt:
        return dt.strftime('%Y년 %m월 %d일 %H:%M')
    return ""
