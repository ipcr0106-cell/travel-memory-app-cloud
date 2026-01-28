"""
인증 관리 모듈
bcrypt를 사용한 비밀번호 해싱 및 세션 관리
"""

import bcrypt
import streamlit as st
from database import create_user, get_user_by_username


def hash_password(password: str) -> str:
    """비밀번호 해싱"""
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')


def verify_password(password: str, password_hash: str) -> bool:
    """비밀번호 검증"""
    return bcrypt.checkpw(
        password.encode('utf-8'), 
        password_hash.encode('utf-8')
    )


def register_user(username: str, password: str) -> tuple[bool, str]:
    """
    새 사용자 등록
    Returns: (성공 여부, 메시지)
    """
    # 유효성 검사
    if len(username) < 3:
        return False, "아이디는 3자 이상이어야 합니다."
    
    if len(password) < 4:
        return False, "비밀번호는 4자 이상이어야 합니다."
    
    # 이미 존재하는 사용자인지 확인
    existing_user = get_user_by_username(username)
    if existing_user:
        return False, "이미 사용 중인 아이디입니다."
    
    # 사용자 생성
    password_hash = hash_password(password)
    user_id = create_user(username, password_hash)
    
    if user_id:
        return True, "회원가입이 완료되었습니다! 로그인해주세요."
    else:
        return False, "회원가입 중 오류가 발생했습니다."


def login_user(username: str, password: str) -> tuple[bool, str]:
    """
    사용자 로그인
    Returns: (성공 여부, 메시지)
    """
    user = get_user_by_username(username)
    
    if not user:
        return False, "존재하지 않는 아이디입니다."
    
    if not verify_password(password, user['password_hash']):
        return False, "비밀번호가 일치하지 않습니다."
    
    # 세션에 사용자 정보 저장
    st.session_state['logged_in'] = True
    st.session_state['user_id'] = user['id']
    st.session_state['username'] = user['username']
    
    return True, f"환영합니다, {username}님!"


def logout_user():
    """로그아웃"""
    st.session_state['logged_in'] = False
    st.session_state['user_id'] = None
    st.session_state['username'] = None


def is_logged_in() -> bool:
    """로그인 상태 확인"""
    return st.session_state.get('logged_in', False)


def get_current_user_id() -> int:
    """현재 로그인한 사용자 ID 반환"""
    return st.session_state.get('user_id')


def get_current_username() -> str:
    """현재 로그인한 사용자명 반환"""
    return st.session_state.get('username', '')
