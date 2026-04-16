def reservar_puesto(puesto, usuario, fecha):
    
    if puesto.estado == "disponible":
        puesto.reservar(usuario, fecha)
        return True
    
    return False
