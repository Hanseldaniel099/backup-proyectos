class Puesto:

    def __init__(self, nombre, zona):
        self.nombre = nombre
        self.zona = zona
        self.estado = "disponible"
        self.usuario = None
        self.fecha = None

    def reservar(self, usuario, fecha):
        self.estado = "reservado"
        self.usuario = usuario
        self.fecha = fecha

    def liberar(self):
        self.estado = "disponible"
        self.usuario = None
        self.fecha = None