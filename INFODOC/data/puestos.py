from models.puesto import Puesto

puestos = []

# CYBER
for i in range(70, 60, -1):
    puestos.append(Puesto(f"CYBER {i}", "CYBER"))

# SSC
for i in range(60, 55, -1):
    puestos.append(Puesto(f"SSC {i}", "SSC"))

# CLOUD
for i in range(54, 44, -1):
    puestos.append(Puesto(f"CLOUD {i}", "CLOUD"))
