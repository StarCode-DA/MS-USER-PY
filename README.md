# 👥 Eclipse Bar — Microservicio de Usuarios (MS-USER-PY)

Microservicio encargado de la gestión de usuarios del sistema **Eclipse Bar**. Permite crear, listar, editar, activar/desactivar usuarios y cambiar contraseñas. Solo accesible por administradores (excepto cambiar contraseña propia).

---

## 📋 Tabla de contenido

- [Tecnologías](#tecnologías)
- [Requisitos previos](#requisitos-previos)
- [Instalación](#instalación)
- [Variables de entorno](#variables-de-entorno)
- [Estructura del proyecto](#estructura-del-proyecto)
- [Endpoints](#endpoints)
- [Seguridad](#seguridad)
- [Modelos de base de datos](#modelos-de-base-de-datos)
- [Correr con Docker](#correr-con-docker)

---

## 🛠 Tecnologías

- [FastAPI](https://fastapi.tiangolo.com/) — Framework web
- [SQLAlchemy](https://www.sqlalchemy.org/) — ORM para base de datos
- [PostgreSQL](https://www.postgresql.org/) — Base de datos
- [Passlib + bcrypt](https://passlib.readthedocs.io/) — Hashing de contraseñas
- [python-jose](https://python-jose.readthedocs.io/) — Validación de JWT
- [Pydantic Settings](https://docs.pydantic.dev/latest/concepts/pydantic_settings/) — Gestión de configuración
- [email-validator](https://pypi.org/project/email-validator/) — Validación de formato de email
- [Uvicorn](https://www.uvicorn.org/) — Servidor ASGI

---

## ✅ Requisitos previos

- Python >= 3.11
- PostgreSQL corriendo (o usar Docker)
- Base de datos `eclipsebar_db` inicializada con `init.sql`
- Token JWT válido generado por `MS-AUTH-PY` para endpoints protegidos

---

## 🚀 Instalación

```bash
# Clonar el repositorio
git clone <url-del-repositorio>
cd MS-USER-PY

# Instalar dependencias
pip install -r requirements.txt

# Correr el servidor
uvicorn src.main:app --host 0.0.0.0 --port 8002 --reload
```

---

## 🔧 Variables de entorno

Crea un archivo `.env` en la raíz del proyecto:

```env
DATABASE_URL=postgresql://admin:admin@localhost:5432/eclipsebar_db
SECRET_KEY=super-secret-key-change-this
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
```

> ⚠️ El `SECRET_KEY` debe ser el mismo que usa `MS-AUTH-PY` para que los tokens sean válidos entre microservicios.

---

## 📁 Estructura del proyecto

```
src/
├── models/
│   ├── usuario.py          # Modelo principal de usuarios
│   ├── mesero.py           # Modelo de meseros
│   ├── cajero.py           # Modelo de cajeros
│   ├── administrador.py    # Modelo de administradores
│   └── sede.py             # Modelo de sedes
├── routers/
│   └── usuarios.py         # Endpoints de gestión de usuarios
├── schemas/
│   └── usuario.py          # Schemas Pydantic (request/response)
├── utils/
│   └── security.py         # Hashing, verificación y validación JWT
├── config.py               # Configuración con Pydantic Settings
├── database.py             # Conexión a la base de datos
└── main.py                 # Punto de entrada de la aplicación
```

---

## 📡 Endpoints

Base URL: `http://localhost:8002`

Todos los endpoints requieren token JWT en el header: `Authorization: Bearer <token>`

| Método  | Endpoint                            | Rol requerido   | Descripción                        |
|---------|-------------------------------------|-----------------|------------------------------------|
| POST    | `/usuarios/`                        | Administrador   | Crear nuevo usuario                |
| GET     | `/usuarios/`                        | Administrador   | Listar todos los usuarios          |
| PUT     | `/usuarios/{id}`                    | Administrador   | Actualizar datos de un usuario     |
| PATCH   | `/usuarios/{id}/toggle-activo`      | Administrador   | Activar o desactivar un usuario    |
| PATCH   | `/usuarios/cambiar-password`        | Cualquier rol   | Cambiar contraseña propia          |

### POST `/usuarios/`
```json
// Request
{
  "email": "nuevo@eclipsebar.com",
  "password": "Pass123",
  "nombre": "Juan Pérez",
  "telefono": "3001234567",
  "rol": "mesero",
  "sede_id": 1,
  "security_question": "¿Nombre de tu mascota?",
  "security_answer": "firulais"
}

// Response
{
  "id": 5,
  "email": "nuevo@eclipsebar.com",
  "rol": "mesero",
  "sede_id": 1,
  "activo": true
}
```

### GET `/usuarios/`
```json
// Response (array)
[
  {
    "id": 1,
    "email": "admin@eclipsebar.com",
    "rol": "administrador",
    "activo": true,
    "nombre": "Carlos Admin",
    "telefono": "3001234567",
    "sede_id": null,
    "sede": "Todas",
    "security_question": "¿Nombre de tu mascota?"
  }
]
```

### PUT `/usuarios/{id}`
```json
// Request (todos los campos son opcionales)
{
  "nombre": "Juan Actualizado",
  "telefono": "3109999999",
  "email": "nuevo@eclipsebar.com",
  "sede_id": 2,
  "security_question": "Nueva pregunta",
  "security_answer": "nueva respuesta",
  "password": "NuevaPass123"
}

// Response
{ "mensaje": "User updated" }
```

### PATCH `/usuarios/{id}/toggle-activo`
```json
// Response
{ "mensaje": "User activated successfully", "activo": true }
```

### PATCH `/usuarios/cambiar-password`
```json
// Query param: ?nueva_password=NuevaPass123

// Response
{ "mensaje": "Password updated" }
```

---

## 🔒 Seguridad

- Todos los endpoints validan el token JWT firmado por `MS-AUTH-PY`.
- El rol del usuario se extrae del token — no se consulta la base de datos para verificar permisos.
- Las contraseñas se hashean con **bcrypt**, truncadas a 72 bytes.
- Las respuestas de seguridad se normalizan (minúsculas + sin espacios) antes de hashear.

### Validación de contraseña
La contraseña debe cumplir:
- Mínimo 8 caracteres
- Al menos una mayúscula
- Al menos una minúscula
- Al menos un número

---

## 🗄️ Modelos de base de datos

| Tabla             | Descripción                                              |
|-------------------|----------------------------------------------------------|
| `usuarios`        | Credenciales, rol, sede y estado activo                  |
| `meseros`         | Nombre y teléfono del perfil de mesero                   |
| `cajeros`         | Nombre y teléfono del perfil de cajero                   |
| `administradores` | Nombre y teléfono del perfil de administrador            |
| `sedes`           | Nombre y dirección de las sucursales                     |

> Al crear un usuario, se inserta en `usuarios` y también en la tabla del perfil correspondiente (`meseros`, `cajeros` o `administradores`) en la misma transacción.

---

## 🐳 Correr con Docker

```bash
# Construir imagen
docker build -t eb-user .

# Correr contenedor
docker run -p 8002:8002 --env-file .env eb-user
```

O usar el Docker Compose del repositorio `INFRA-EB-DK`:

```bash
cd INFRA-EB-DK/compose
docker compose up -d user
```

---

## 📖 Documentación automática

FastAPI genera documentación automática disponible en:

- Swagger UI: `http://localhost:8002/docs`
- ReDoc: `http://localhost:8002/redoc`
