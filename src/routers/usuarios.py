from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from src.database import SessionLocal
from src.models.usuario import Usuario
from src.models.mesero import Mesero
from src.models.cajero import Cajero
from src.models.administrador import Administrador
from src.schemas.usuario import CrearUsuarioRequest, UsuarioResponse, ActualizarUsuarioRequest
from src.utils.security import hash_password, hash_answer, get_current_user
from sqlalchemy import text

# Rutas para gestión de usuarios (administradores, meseros, cajeros)
router = APIRouter(prefix="/usuarios", tags=["Usuarios"])

# Dependencia para obtener la sesión de la base de datos
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
        
# Endpoint para crear nuevo usuario
@router.post("/", response_model=UsuarioResponse)
def crear_usuario(
    data: CrearUsuarioRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    if current_user.get("rol") != "administrador":
        raise HTTPException(status_code=403, detail="Only the administrator can create profiles.")
    existe = db.query(Usuario).filter(Usuario.email == data.email).first()
    if existe:
        raise HTTPException(status_code=400, detail="The email is already registered")
    if data.rol in ["mesero", "cajero"] and not data.sede_id:
        raise HTTPException(status_code=400, detail="Waiter and cashier must have an assigned location")
    validar_password(data.password)
    nuevo_usuario = Usuario(
        email=data.email,
        password_hash=hash_password(data.password),
        rol=data.rol,
        sede_id=data.sede_id if data.rol != "administrador" else None,
        security_question=data.security_question,
        security_answer_hash=hash_answer(data.security_answer)
    )
    db.add(nuevo_usuario)
    db.flush()
    if data.rol == "mesero":
        db.add(Mesero(usuario_id=nuevo_usuario.id, nombre=data.nombre, telefono=data.telefono, sede_id=data.sede_id))
    elif data.rol == "cajero":
        db.add(Cajero(usuario_id=nuevo_usuario.id, nombre=data.nombre, telefono=data.telefono, sede_id=data.sede_id))
    elif data.rol == "administrador":
        db.add(Administrador(usuario_id=nuevo_usuario.id, nombre=data.nombre, telefono=data.telefono))
    db.commit()
    db.refresh(nuevo_usuario)
    return nuevo_usuario

# Función para validar la contraseña
def validar_password(password: str):
    if (len(password) < 8 or
        not any(c.isupper() for c in password) or
        not any(c.islower() for c in password) or
        not any(c.isdigit() for c in password)):
        raise HTTPException(
            status_code=400,
            detail="The password must have a minimum of: 8 characters, one uppercase letter, one lowercase letter, and one number"
        )
        
# Endpoint para listar usuarios
@router.get("/")
def listar_usuarios(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    if current_user.get("rol") != "administrador":
        raise HTTPException(status_code=403, detail="Only the administrator can view user profiles")
    usuarios = db.query(Usuario).order_by(Usuario.id).all()
    resultado = []
    for u in usuarios:
        nombre = None
        telefono = None
        if u.rol == "mesero":
            perfil = db.query(Mesero).filter(Mesero.usuario_id == u.id).first()
        elif u.rol == "cajero":
            perfil = db.query(Cajero).filter(Cajero.usuario_id == u.id).first()
        else:
            perfil = db.query(Administrador).filter(Administrador.usuario_id == u.id).first()
        if perfil:
            nombre = perfil.nombre
            telefono = perfil.telefono
        sede_nombre = None
        if u.sede_id:
            sede = db.execute(
                text("SELECT nombre FROM sedes WHERE id = :id"),
                {"id": u.sede_id}
            ).fetchone()
            if sede:
                sede_nombre = sede[0]
        resultado.append({
            "id": u.id,
            "email": u.email,
            "rol": u.rol,
            "activo": u.activo,
            "nombre": nombre,
            "telefono": telefono,
            "sede_id": u.sede_id,
            "sede": sede_nombre or "All",
            "security_question": u.security_question
        })
    return resultado

# Endpoint para cambiar contraseña
@router.patch("/cambiar-password")
def cambiar_password(
    nueva_password: str,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    user = db.query(Usuario).filter(Usuario.id == int(current_user.get("sub"))).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    user.password_hash = hash_password(nueva_password)
    db.commit()
    return {"mensaje": "Password updated"}

# Endpoint para actualizar usuario
@router.put("/{usuario_id}")
def actualizar_usuario(
    usuario_id: int,
    data: ActualizarUsuarioRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    if current_user.get("rol") != "administrador":
        raise HTTPException(status_code=403, detail="Only the administrator can edit profiles")
    user = db.query(Usuario).filter(Usuario.id == usuario_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    if data.email is not None:
        user.email = data.email
    if data.sede_id is not None:
        user.sede_id = data.sede_id
    if data.security_question is not None:
        user.security_question = data.security_question
    if data.security_answer is not None:
        user.security_answer_hash = hash_answer(data.security_answer)
    if data.password:
        validar_password(data.password)
        user.password_hash = hash_password(data.password)
    if data.nombre is not None or data.telefono is not None:
        if user.rol == "mesero":
            perfil = db.query(Mesero).filter(Mesero.usuario_id == user.id).first()
        elif user.rol == "cajero":
            perfil = db.query(Cajero).filter(Cajero.usuario_id == user.id).first()
        else:
            perfil = db.query(Administrador).filter(Administrador.usuario_id == user.id).first()
        if perfil:
            if data.nombre is not None:
                perfil.nombre = data.nombre
            if data.telefono is not None:
                perfil.telefono = data.telefono
    db.commit()
    return {"mensaje": "User updated"}

# Endpoint para activar / desactivar usuario
@router.patch("/{usuario_id}/toggle-activo")
def toggle_activo(
    usuario_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    if current_user.get("rol") != "administrador":
        raise HTTPException(status_code=403, detail="Only the administrator can activate/deactivate users")
    user = db.query(Usuario).filter(Usuario.id == usuario_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    user.activo = not user.activo
    db.commit()
    estado = "activated" if user.activo else "deactivated"
    return {"mensaje": f"Usuario {estado} correctly", "activo": user.activo}