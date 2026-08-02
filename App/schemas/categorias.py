from pydantic import BaseModel, Field, field_validator


class Categoria_validador(BaseModel):
    nombre: str = Field(..., max_length=100, description="Nombre de la categoría")
    

    @field_validator('nombre')
    @classmethod
    def convertir_minusculas(cls, valor: str) -> str:
        return valor.lower()