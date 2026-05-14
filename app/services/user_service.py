from app.services.email_service import generar_codigo, enviar_codigo_verificacion
from sqlalchemy.orm import Session
from passlib.context import CryptContext
from jose import jwt
from datetime import datetime, timedelta
from dotenv import load_dotenv
import os
import re
from app.models.user_model import User
from app.schemas.user_schema import UserCreate
from app.repositories import user_repo

load_dotenv()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
SECRET_KEY = os.getenv("SECRET_KEY", "secret")
ALGORITHM = os.getenv("ALGORITHM", "HS256")
EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", 60))

def validar_email(email: str) -> bool:
    patron = r'^[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(patron, email))

def validar_telefono(telefono: str) -> bool:
    tel = re.sub(r'[\s\-\(\)\+]', '', telefono)
    ladas_validas = ['961', '965', '966', '967', '968', '52', '55', '33', '81', '664', '998', '999']
    if not tel.isdigit():
        return False
    if len(tel) == 10:
        lada = tel[:3]
        return lada in ladas_validas
    if len(tel) == 12 and tel.startswith('52'):
        return True
    return False

def validar_password(password: str) -> tuple:
    errores = []
    if len(password) < 8:
        errores.append("Minimo 8 caracteres")
    if not re.search(r'[A-Z]', password):
        errores.append("Al menos una mayuscula")
    if not re.search(r'[0-9]', password):
        errores.append("Al menos un numero")
    return len(errores) == 0, errores

def register_user(db: Session, data: UserCreate):
    if not validar_email(data.email):
        raise ValueError("Formato de correo electronico invalido")
    if user_repo.get_user_by_email(db, data.email):
        raise ValueError("El correo ya esta registrado")
    if data.telefono and not validar_telefono(data.telefono):
        raise ValueError("Numero de telefono invalido. Usa ladas validas como 961, 965, 966, 52, 55, etc.")
    valido, errores = validar_password(data.password)
    if not valido:
        raise ValueError(f"Contrasena debil: {', '.join(errores)}")
    hashed = pwd_context.hash(data.password[:72])
    user = User(
        nombre=data.nombre,
        email=data.email.lower().strip(),
        password_hash=hashed,
        telefono=data.telefono,
        direccion=data.direccion,
    )
    user = user_repo.create_user(db, user)
    nombre_corto = data.nombre.split()[0]
    codigo = generar_codigo()
    user.codigo_verificacion = codigo
    db.commit()
    enviar_codigo_verificacion(data.email, codigo, nombre_corto)
    return user

def authenticate_user(db: Session, email: str, password: str):
    email = email.lower().strip()
    user = user_repo.get_user_by_email(db, email)
    if not user or not pwd_context.verify(password[:72], user.password_hash):
        raise ValueError("Credenciales incorrectas")
    if not user.activo:
        raise ValueError("Cuenta desactivada")
    return user

def create_token(user_id: int, rol: str) -> str:
    expire = datetime.utcnow() + timedelta(minutes=EXPIRE_MINUTES)
    payload = {
        "sub": str(user_id),
        "rol": rol,
        "exp": expire,
        "iat": datetime.utcnow(),
        "type": "access"
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)

def verify_token(token: str) -> dict:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except Exception:
        raise ValueError("Token invalido o expirado")

def verificar_email(db: Session, email: str, codigo: str):
    user = user_repo.get_user_by_email(db, email)
    if not user:
        raise ValueError("Usuario no encontrado")
    if user.codigo_verificacion != codigo:
        raise ValueError("Código incorrecto")
    user.codigo_verificacion = None
    db.commit()
    db.refresh(user)
    return user
