"""
데이터베이스 관리 모듈
SQLite를 사용하여 사용자 정보와 여행 기록을 저장
"""

import sqlite3
import json
import os
from datetime import datetime
from typing import Optional, List, Dict, Any

DATABASE_PATH = "data/travel_memories.db"


def get_connection():
    """데이터베이스 연결 반환"""
    os.makedirs(os.path.dirname(DATABASE_PATH), exist_ok=True)
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_database():
    """데이터베이스 테이블 초기화"""
    conn = get_connection()
    cursor = conn.cursor()
    
    # 사용자 테이블
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # 여행 기록 테이블
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS memories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            title TEXT,
            content TEXT,
            latitude REAL NOT NULL,
            longitude REAL NOT NULL,
            location_name TEXT,
            image_path TEXT,
            image_data TEXT,
            taken_at TIMESTAMP,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            tags TEXT,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    """)
    
    conn.commit()
    conn.close()


# ============ 사용자 관련 함수 ============

def create_user(username: str, password_hash: str) -> Optional[int]:
    """새 사용자 생성"""
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute(
            "INSERT INTO users (username, password_hash) VALUES (?, ?)",
            (username, password_hash)
        )
        conn.commit()
        return cursor.lastrowid
    except sqlite3.IntegrityError:
        return None
    finally:
        conn.close()


def get_user_by_username(username: str) -> Optional[Dict]:
    """사용자명으로 사용자 조회"""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
    row = cursor.fetchone()
    conn.close()
    
    if row:
        return dict(row)
    return None


# ============ 메모리(여행 기록) 관련 함수 ============

def create_memory(
    user_id: int,
    latitude: float,
    longitude: float,
    title: str = "",
    content: str = "",
    location_name: str = "",
    image_path: str = "",
    image_data: str = "",
    taken_at: datetime = None,
    tags: List[str] = None
) -> int:
    """새 여행 기록 생성"""
    conn = get_connection()
    cursor = conn.cursor()
    
    tags_json = json.dumps(tags or [], ensure_ascii=False)
    
    cursor.execute("""
        INSERT INTO memories 
        (user_id, title, content, latitude, longitude, location_name, 
         image_path, image_data, taken_at, tags)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        user_id, title, content, latitude, longitude, location_name,
        image_path, image_data, taken_at, tags_json
    ))
    
    conn.commit()
    memory_id = cursor.lastrowid
    conn.close()
    
    return memory_id


def get_memories_by_user(user_id: int) -> List[Dict]:
    """사용자의 모든 여행 기록 조회 (최신순)"""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT * FROM memories 
        WHERE user_id = ? 
        ORDER BY COALESCE(taken_at, created_at) DESC
    """, (user_id,))
    
    rows = cursor.fetchall()
    conn.close()
    
    memories = []
    for row in rows:
        memory = dict(row)
        memory['tags'] = json.loads(memory['tags']) if memory['tags'] else []
        memories.append(memory)
    
    return memories


def get_memory_by_id(memory_id: int, user_id: int) -> Optional[Dict]:
    """특정 여행 기록 조회"""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT * FROM memories 
        WHERE id = ? AND user_id = ?
    """, (memory_id, user_id))
    
    row = cursor.fetchone()
    conn.close()
    
    if row:
        memory = dict(row)
        memory['tags'] = json.loads(memory['tags']) if memory['tags'] else []
        return memory
    return None


def update_memory(
    memory_id: int,
    user_id: int,
    **kwargs
) -> bool:
    """여행 기록 수정"""
    conn = get_connection()
    cursor = conn.cursor()
    
    allowed_fields = ['title', 'content', 'location_name', 'tags']
    updates = []
    values = []
    
    for field in allowed_fields:
        if field in kwargs:
            updates.append(f"{field} = ?")
            value = kwargs[field]
            if field == 'tags':
                value = json.dumps(value, ensure_ascii=False)
            values.append(value)
    
    if not updates:
        return False
    
    values.extend([memory_id, user_id])
    
    cursor.execute(f"""
        UPDATE memories 
        SET {', '.join(updates)}
        WHERE id = ? AND user_id = ?
    """, values)
    
    conn.commit()
    success = cursor.rowcount > 0
    conn.close()
    
    return success


def delete_memory(memory_id: int, user_id: int) -> bool:
    """여행 기록 삭제"""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        DELETE FROM memories 
        WHERE id = ? AND user_id = ?
    """, (memory_id, user_id))
    
    conn.commit()
    success = cursor.rowcount > 0
    conn.close()
    
    return success


# 앱 시작 시 데이터베이스 초기화
init_database()
