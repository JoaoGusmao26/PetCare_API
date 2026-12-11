import pymysql
from pydantic import BaseModel, Field, EmailStr, field_validator
from fastapi import FastAPI, HTTPException, status
from datetime import date
from typing import Literal
import bcrypt
import secrets
from datetime import datetime, timedelta
from fastapi import Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

security = HTTPBearer(auto_error=False)

app = FastAPI(
    title="PetCare API",
    description="API para gerenciamento de tutores e pets de uma clínica veterinária",
    version="1.0.0"
)


class TutorCreate(BaseModel):
    nome: str = Field(min_length=2, max_length=100)
    telefone: str
    email: EmailStr


class TutorUpdate(BaseModel):
    nome: str = Field(min_length=2, max_length=100)
    telefone: str
    email: EmailStr

class PetCreate(BaseModel):
    nome: str = Field(min_length=2, max_length=60)
    especie: Literal["cachorro", "gato", "ave", "roedor", "outro"]
    raca: str | None = None
    data_nascimento: date
    peso_kg: float = Field(gt=0, le=200)
    tutor_id: int
    @field_validator("data_nascimento")
    @classmethod
    def validar_data_nascimento(cls, valor):
        if valor > date.today():
            raise ValueError("A data de nascimento não pode ser futura")
        return valor

class PetUpdate(BaseModel):
    nome: str = Field(min_length=2, max_length=60)
    especie: Literal["cachorro", "gato", "ave", "roedor", "outro"]
    raca: str | None = None
    data_nascimento: date
    peso_kg: float = Field(gt=0, le=200)
    tutor_id: int

    @field_validator("data_nascimento")
    @classmethod
    def validar_data_nascimento(cls, valor):
        if valor > date.today():
            raise ValueError("A data de nascimento não pode ser futura")
        return valor


class Login(BaseModel):
    email: EmailStr
    senha: str






def conectar_banco():
    return pymysql.connect(
        host="localhost",
        user="root",
        password="20052007",
        database="petcare",
        charset="utf8mb4",
        cursorclass=pymysql.cursors.DictCursor
    )


@app.get("/")
def inicio():
    return {
        "mensagem": "Bem-vindo à API PetCare!",
        "status": "API funcionando"
    }



@app.get("/teste-banco")
def testar_banco():
    conexao = conectar_banco()

    try:
        with conexao.cursor() as cursor:
            cursor.execute("SELECT COUNT(*) AS total FROM tutores")
            resultado = cursor.fetchone()

        return {
            "mensagem": "Conexão com MySQL realizada com sucesso!",
            "total_tutores": resultado["total"]
        }

    finally:
        conexao.close()


def verificar_token(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    if credentials is None:
        raise HTTPException(
            status_code=401,
            detail="Token não informado"
        )

    token = credentials.credentials
    conexao = conectar_banco()

    try:
        with conexao.cursor() as cursor:
            cursor.execute(
                """
                SELECT id, usuario_id, token, expira_em
                FROM tokens
                WHERE token = %s
                """,
                (token,)
            )

            registro = cursor.fetchone()

            if registro is None or registro["expira_em"] <= datetime.now():
                raise HTTPException(
                    status_code=401,
                    detail="Token inválido ou expirado"
                )

            return registro

    finally:
        conexao.close()


@app.get("/tutores")
def listar_tutores():
    conexao = conectar_banco()

    try:
        with conexao.cursor() as cursor:
            cursor.execute(
                "SELECT id, nome, telefone, email FROM tutores ORDER BY id"
            )
            tutores = cursor.fetchall()

        return tutores

    finally:
        conexao.close()


@app.get("/tutores/{tutor_id}")
def consultar_tutor(tutor_id: int):
    conexao = conectar_banco()

    try:
        with conexao.cursor() as cursor:
            cursor.execute(
                "SELECT id, nome, telefone, email FROM tutores WHERE id = %s",
                (tutor_id,)
            )

            tutor = cursor.fetchone()

        if tutor is None:
            raise HTTPException(
                status_code=404,
                detail="Tutor não encontrado"
            )

        return tutor

    finally:
        conexao.close()
from pydantic import BaseModel, Field, EmailStr

@app.post("/tutores", status_code=status.HTTP_201_CREATED)
def cadastrar_tutor(
    tutor: TutorCreate,
    usuario: dict = Depends(verificar_token)
):
    conexao = conectar_banco()

    try:
        with conexao.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO tutores (nome, telefone, email)
                VALUES (%s, %s, %s)
                """,
                (tutor.nome, tutor.telefone, tutor.email)
            )

            novo_id = cursor.lastrowid

        conexao.commit()

        return {
            "id": novo_id,
            "nome": tutor.nome,
            "telefone": tutor.telefone,
            "email": tutor.email
        }

    except pymysql.err.IntegrityError as erro:
        conexao.rollback()

        if erro.args[0] == 1062:
            raise HTTPException(
                status_code=409,
                detail="Este e-mail já está cadastrado"
            )

        raise

    finally:
        conexao.close()


@app.put("/tutores/{tutor_id}")
def atualizar_tutor(
    tutor_id: int,
    tutor: TutorUpdate,
    usuario: dict = Depends(verificar_token)
):
    conexao = conectar_banco()

    try:
        with conexao.cursor() as cursor:
            cursor.execute(
                "SELECT id FROM tutores WHERE id = %s",
                (tutor_id,)
            )

            existente = cursor.fetchone()

            if existente is None:
                raise HTTPException(
                    status_code=404,
                    detail="Tutor não encontrado"
                )

            cursor.execute(
                """
                UPDATE tutores
                SET nome = %s, telefone = %s, email = %s
                WHERE id = %s
                """,
                (tutor.nome, tutor.telefone, tutor.email, tutor_id)
            )

        conexao.commit()

        return {
            "id": tutor_id,
            "nome": tutor.nome,
            "telefone": tutor.telefone,
            "email": tutor.email
        }

    except pymysql.err.IntegrityError as erro:
        conexao.rollback()

        if erro.args[0] == 1062:
            raise HTTPException(
                status_code=409,
                detail="Este e-mail já está cadastrado"
            )

        raise

    finally:
        conexao.close()

@app.delete("/tutores/{tutor_id}", status_code=204)
def excluir_tutor(
    tutor_id: int,
    usuario: dict = Depends(verificar_token)
):
    conexao = conectar_banco()

    try:
        with conexao.cursor() as cursor:
            cursor.execute(
                "SELECT id FROM tutores WHERE id = %s",
                (tutor_id,)
            )

            tutor = cursor.fetchone()

            if tutor is None:
                raise HTTPException(
                    status_code=404,
                    detail="Tutor não encontrado"
                )

            cursor.execute(
                "SELECT id FROM pets WHERE tutor_id = %s",
                (tutor_id,)
            )

            pets = cursor.fetchall()

            if pets:
                raise HTTPException(
                    status_code=409,
                    detail="Não é possível excluir um tutor que possui pets cadastrados"
                )

            cursor.execute(
                "DELETE FROM tutores WHERE id = %s",
                (tutor_id,)
            )

        conexao.commit()

    finally:
        conexao.close()
@app.get("/tutores/{tutor_id}/pets")
def listar_pets_do_tutor(tutor_id: int):
    conexao = conectar_banco()

    try:
        with conexao.cursor() as cursor:
            cursor.execute(
                "SELECT id FROM tutores WHERE id = %s",
                (tutor_id,)
            )

            tutor = cursor.fetchone()

            if tutor is None:
                raise HTTPException(
                    status_code=404,
                    detail="Tutor não encontrado"
                )

            cursor.execute(
                """
                SELECT id, nome, especie, raca, data_nascimento, peso_kg
                FROM pets
                WHERE tutor_id = %s
                """,
                (tutor_id,)
            )

            pets = cursor.fetchall()

            return pets

    finally:
        conexao.close()

@app.get("/pets")
def listar_pets(especie: str = None):
    conexao = conectar_banco()

    try:
        with conexao.cursor() as cursor:
            if especie:
                cursor.execute(
                    """
                    SELECT id, nome, especie, raca, data_nascimento,
                           peso_kg, tutor_id
                    FROM pets
                    WHERE especie = %s
                    """,
                    (especie,)
                )
            else:
                cursor.execute(
                    """
                    SELECT id, nome, especie, raca, data_nascimento,
                           peso_kg, tutor_id
                    FROM pets
                    """
                )

            pets = cursor.fetchall()
            return pets

    finally:
        conexao.close()

@app.get("/pets/{pet_id}")
def buscar_pet(pet_id: int):
    conexao = conectar_banco()

    try:
        with conexao.cursor() as cursor:
            cursor.execute(
                """
                SELECT
                    pets.id,
                    pets.nome,
                    pets.especie,
                    pets.raca,
                    pets.data_nascimento,
                    pets.peso_kg,
                    pets.tutor_id,
                    tutores.nome AS nome_tutor
                FROM pets
                INNER JOIN tutores
                    ON pets.tutor_id = tutores.id
                WHERE pets.id = %s
                """,
                (pet_id,)
            )

            pet = cursor.fetchone()

            if pet is None:
                raise HTTPException(
                    status_code=404,
                    detail="Pet não encontrado"
                )

            return pet

    finally:
        conexao.close()

@app.post("/pets", status_code=201)
def cadastrar_pet(
    pet: PetCreate,
    usuario: dict = Depends(verificar_token)
):
    conexao = conectar_banco()

    try:
        with conexao.cursor() as cursor:
            cursor.execute(
                "SELECT id FROM tutores WHERE id = %s",
                (pet.tutor_id,)
            )

            tutor = cursor.fetchone()

            if tutor is None:
                raise HTTPException(
                    status_code=422,
                    detail="Tutor informado não existe"
                )

            cursor.execute(
                """
                INSERT INTO pets
                (nome, especie, raca, data_nascimento, peso_kg, tutor_id)
                VALUES (%s, %s, %s, %s, %s, %s)
                """,
                (
                    pet.nome,
                    pet.especie,
                    pet.raca,
                    pet.data_nascimento,
                    pet.peso_kg,
                    pet.tutor_id
                )
            )

            novo_id = cursor.lastrowid

        conexao.commit()

        return {
            "mensagem": "Pet cadastrado com sucesso",
            "id": novo_id
        }

    except Exception:
        conexao.rollback()
        raise

    finally:
        conexao.close()


class PetUpdate(BaseModel):
    nome: str = Field(min_length=2, max_length=60)
    especie: Literal["cachorro", "gato", "ave", "roedor", "outro"]
    raca: str | None = None
    data_nascimento: date
    peso_kg: float = Field(gt=0, le=200)
    tutor_id: int

    @field_validator("data_nascimento")
    @classmethod
    def validar_data_nascimento(cls, valor):
        if valor > date.today():
            raise ValueError("A data de nascimento não pode ser futura")
        return valor

@app.put("/pets/{pet_id}")
def atualizar_pet(
    pet_id: int,
    pet: PetUpdate,
    usuario: dict = Depends(verificar_token)
):
    conexao = conectar_banco()

    try:
        with conexao.cursor() as cursor:
            cursor.execute(
                "SELECT id FROM pets WHERE id = %s",
                (pet_id,)
            )

            pet_existente = cursor.fetchone()

            if pet_existente is None:
                raise HTTPException(
                    status_code=404,
                    detail="Pet não encontrado"
                )

            cursor.execute(
                "SELECT id FROM tutores WHERE id = %s",
                (pet.tutor_id,)
            )

            tutor = cursor.fetchone()

            if tutor is None:
                raise HTTPException(
                    status_code=422,
                    detail="Tutor informado não existe"
                )

            cursor.execute(
                """
                UPDATE pets
                SET nome = %s,
                    especie = %s,
                    raca = %s,
                    data_nascimento = %s,
                    peso_kg = %s,
                    tutor_id = %s
                WHERE id = %s
                """,
                (
                    pet.nome,
                    pet.especie,
                    pet.raca,
                    pet.data_nascimento,
                    pet.peso_kg,
                    pet.tutor_id,
                    pet_id
                )
            )

        conexao.commit()

        return {
            "mensagem": "Pet atualizado com sucesso"
        }

    except Exception:
        conexao.rollback()
        raise

    finally:
        conexao.close()


@app.delete("/pets/{pet_id}", status_code=204)
def excluir_pet(
    pet_id: int,
    usuario: dict = Depends(verificar_token)
):
    conexao = conectar_banco()

    try:
        with conexao.cursor() as cursor:
            cursor.execute(
                "SELECT id FROM pets WHERE id = %s",
                (pet_id,)
            )

            pet = cursor.fetchone()

            if pet is None:
                raise HTTPException(
                    status_code=404,
                    detail="Pet não encontrado"
                )

            cursor.execute(
                "DELETE FROM pets WHERE id = %s",
                (pet_id,)
            )

        conexao.commit()

    except Exception:
        conexao.rollback()
        raise

    finally:
        conexao.close()

@app.post("/login")
def fazer_login(dados: Login):
    conexao = conectar_banco()

    try:
        with conexao.cursor() as cursor:
            cursor.execute(
                "SELECT id, nome, email, senha_hash FROM usuarios WHERE email = %s",
                (dados.email,)
            )

            usuario = cursor.fetchone()

            if usuario is None:
                raise HTTPException(
                    status_code=401,
                    detail="Email ou senha incorretos"
                )

            senha_correta = bcrypt.checkpw(
                dados.senha.encode("utf-8"),
                usuario["senha_hash"].encode("utf-8")
            )

            if not senha_correta:
                raise HTTPException(
                    status_code=401,
                    detail="Email ou senha incorretos"
                )

            token = secrets.token_hex(32)
            expiracao = datetime.now() + timedelta(hours=2)

            cursor.execute(
                """
                INSERT INTO tokens (usuario_id, token, expira_em)
                VALUES (%s, %s, %s)
                """,
                (usuario["id"], token, expiracao)
            )

        conexao.commit()

        return {
            "mensagem": "Login realizado com sucesso",
            "token": token,
            "tipo": "Bearer",
            "expira_em": expiracao
        }

    except Exception:
        conexao.rollback()
        raise

    finally:
        conexao.close()
@app.post("/logout", status_code=204)
def fazer_logout(
    usuario: dict = Depends(verificar_token)
):
    conexao = conectar_banco()

    try:
        with conexao.cursor() as cursor:
            cursor.execute(
                "DELETE FROM tokens WHERE id = %s",
                (usuario["id"],)
            )

        conexao.commit()

    finally:
        conexao.close()