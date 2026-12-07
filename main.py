from fastapi import FastAPI, Path, Query, Request, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.encoders import jsonable_encoder
from fastapi.security import HTTPBearer
from pydantic import BaseModel, Field
from typing import Optional

from user_jwt import createToken, validateToken
from bd.database import Session, engine, Base
from models.movie import Movie as ModelMovie

app = FastAPI(
    title='Aprendiendo FastAPI',
    description='API de películas con CRUD, JWT, SQLAlchemy y CORS',
    version='1.0.0'
)

# --- Configuración de CORS ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Crea las tablas en movies.sqlite al iniciar
Base.metadata.create_all(bind=engine)


# --- Seguridad (JWT) ---
class BearerJWT(HTTPBearer):
    async def __call__(self, request: Request):
        auth = await super().__call__(request)
        try:
            data = validateToken(auth.credentials)
        except Exception:
            raise HTTPException(status_code=403, detail='Token inválido o expirado')
        if data.get('email') != 'admin@gmail.com':
            raise HTTPException(status_code=403, detail='Credenciales incorrectas')


# --- Esquemas Pydantic ---
class User(BaseModel):
    email: str = Field(default='admin@gmail.com')
    password: str = Field(default='123')


class Movie(BaseModel):
    id: Optional[int] = None
    title: str = Field(default='Titulo de la pelicula', min_length=5, max_length=60)
    overview: str = Field(default='Descripcion de la pelicula', min_length=15, max_length=200)
    year: int = Field(default=2023)
    rating: float = Field(ge=1, le=10, default=8.5)
    category: str = Field(min_length=3, max_length=25, default='Accion')


# --- Rutas ---
@app.post('/login', tags=['authentication'])
def login(user: User):
    if user.email == 'admin@gmail.com' and user.password == '123':
        token: str = createToken(user.model_dump())
        return JSONResponse(status_code=200, content=token)
    raise HTTPException(status_code=401, detail='Credenciales inválidas')


@app.get('/', tags=['inicio'])
def read_root():
    return HTMLResponse('<h2>API FastAPI desplegada correctamente</h2><p>Visita <a href="/docs">/docs</a></p>')


@app.get('/movies', tags=['Movies'], dependencies=[Depends(BearerJWT())])
def get_movies():
    db = Session()
    data = db.query(ModelMovie).all()
    db.close()
    return JSONResponse(status_code=200, content=jsonable_encoder(data))


@app.get('/movies/{id}', tags=['Movies'], status_code=200)
def get_movie(id: int = Path(ge=1, le=1000)):
    db = Session()
    data = db.query(ModelMovie).filter(ModelMovie.id == id).first()
    db.close()
    if not data:
        return JSONResponse(status_code=404, content={'message': 'Recurso no encontrado'})
    return JSONResponse(status_code=200, content=jsonable_encoder(data))


@app.get('/movies/', tags=['Movies'])
def get_movies_by_category(category: str = Query(min_length=3, max_length=25)):
    db = Session()
    data = db.query(ModelMovie).filter(ModelMovie.category == category).all()
    db.close()
    if not data:
        return JSONResponse(status_code=404, content={'message': 'No se encontraron películas en esa categoría'})
    return JSONResponse(status_code=200, content=jsonable_encoder(data))


@app.post('/movies', tags=['Movies'], status_code=201)
def create_movie(movie: Movie):
    db = Session()
    newMovie = ModelMovie(**movie.model_dump(exclude_none=True))
    db.add(newMovie)
    db.commit()
    db.refresh(newMovie)
    result = jsonable_encoder(newMovie)
    db.close()
    return JSONResponse(
        status_code=201,
        content={'message': 'Se ha cargado una nueva pelicula', 'movie': result}
    )


@app.put('/movies/{id}', tags=['Movies'], status_code=200)
def update_movie(id: int, movie: Movie):
    db = Session()
    data = db.query(ModelMovie).filter(ModelMovie.id == id).first()
    if not data:
        db.close()
        return JSONResponse(status_code=404, content={'message': 'No se encontró la película'})
    data.title = movie.title
    data.overview = movie.overview
    data.year = movie.year
    data.rating = movie.rating
    data.category = movie.category
    db.commit()
    db.close()
    return JSONResponse(status_code=200, content={'message': 'Se ha modificado la película'})


@app.delete('/movies/{id}', tags=['Movies'], status_code=200)
def delete_movie(id: int):
    db = Session()
    data = db.query(ModelMovie).filter(ModelMovie.id == id).first()
    if not data:
        db.close()
        return JSONResponse(status_code=404, content={'message': 'No se encontró la película'})
    db.delete(data)
    db.commit()
    db.close()
    return JSONResponse(status_code=200, content={'message': 'Se ha eliminado la película'})