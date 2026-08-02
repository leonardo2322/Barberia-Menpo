from bcrypt import hashpw, gensalt

class Base_services:
    def __init__(self, repository):
        self.repository = repository

    def get_by_id(self, id):
        if isinstance(id, int) and id > 0:
            return self.repository.get_by_id(id)
        raise ValueError("ID inválido")

    def create(self, usuario, contrasena):
        if self.repository.exists_by_field("nombre", usuario):
            raise ValueError("El usuario ya existe")
        return self.repository.create(nombre=usuario, contraseña=contrasena)

    def get_all(self, offset: int = 0, limit: int = 20):  # ✅ corregido: offset directo
        return self.repository.get_all(offset, limit)

    def count(self) -> int:  # ✅ nuevo
        return self.repository.count()

    async def update(self, usuario_antiguo, datos: dict):
        cambios = False
        for key, value in datos.items():
            if key == "contraseña":
                if value:
                    cambios = True
                    hashed = hashpw(value.encode('utf-8'), gensalt()).decode('utf-8')
                    setattr(usuario_antiguo, key, hashed)
            elif key == "nombre":
                if value != usuario_antiguo.nombre:
                    cambios = True
                    setattr(usuario_antiguo, key, value)
            else:
                cambios = True
                setattr(usuario_antiguo, key, value)

        if cambios:
            self.repository.update(usuario_antiguo)
            cambios = False
            return True
        raise ValueError("No se realizaron cambios")

    def delete(self, id):
        user = self.repository.get_by_id(id)
        if not user:
            raise ValueError("Usuario no encontrado")
        self.repository.delete(user)
        return {"success": True, "message": "Usuario eliminado exitosamente"}