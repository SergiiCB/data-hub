"""
generate_data.py
Genera datos ficticios de 4 sistemas de origen simulados, con problemas
de calidad de datos introducidos a propósito, para practicar ETL.

Fuentes simuladas:
  - API -> proyectos.csv
  - Excel -> presupuestos.csv
  - ERP -> gastos.csv
  - RRHH -> empleados.csv
  - ERP -> proveedores.csv
"""
import csv
import random
from datetime import date, timedelta

random.seed(42)  # reproducible

OUT = "./data"

DEPARTAMENTOS = ["Investigacion", "Administracion", "Comunicacion", "Operaciones", "Direccion"]
RESPONSABLES = ["Marta Soler", "Joan Puig", "Laura Vidal", "Carles Roig", "Anna Fabra",
                "David Serra", "Nuria Camps", "Pol Riera"]
CATEGORIAS = ["Marketing", "Personal", "Material", "Viajes", "Formacion", "Suministros"]

def id_proyecto_variant(i):
    """A veces el mismo id de proyecto se escribe de forma distinta (suciedad a propósito)."""
    base = f"P{i:03d}"
    r = random.random()
    if r < 0.15:
        return base.lower()          # "p003"
    if r < 0.25:
        return f" {base} "           # espacios extra
    if r < 0.30:
        return f"PROY-{i:03d}"       # formato distinto (Excel)
    return base

def fecha_variant(d: date):
    """Simula formatos de fecha distintos según el sistema de origen."""
    r = random.random()
    if r < 0.3:
        return d.strftime("%d/%m/%Y")
    if r < 0.5:
        return d.strftime("%d-%b-%Y")
    if r < 0.6:
        return ""  # nulo
    return d.strftime("%Y-%m-%d")

def importe_variant(valor: float):
    """Simula importes almacenados como texto en formatos distintos."""
    r = random.random()
    txt_es = f"{valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    if r < 0.3:
        return f"{txt_es} €"
    if r < 0.5:
        return f"{valor:.2f}"
    if r < 0.6:
        return f"${valor:,.2f}"
    return f"{valor:.2f}"

def texto_sucio(s: str):
    """Espacios y mayúsculas/minúsculas inconsistentes."""
    r = random.random()
    if r < 0.2:
        return f"  {s.upper()}"
    if r < 0.4:
        return s.lower() + " "
    return s

N_PROYECTOS = 15
N_EMPLEADOS = 45
N_PROVEEDORES = 18

# ---------- PROYECTOS (simula API) ----------
proyectos = []
for i in range(1, N_PROYECTOS + 1):
    inicio = date(2023, random.randint(1, 6), random.randint(1, 28))
    fin = inicio + timedelta(days=random.randint(180, 720))
    proyectos.append({
        "id_proyecto": f"P{i:03d}",
        "nombre": f"Proyecto {random.choice(['Atlas','Nexus','Delta','Aurora','Vector','Prisma','Orion','Zenit'])} {i}",
        "departamento": random.choice(DEPARTAMENTOS),
        "responsable": random.choice(RESPONSABLES),
        "fecha_inicio": inicio.isoformat(),
        "fecha_fin": fin.isoformat(),
        "estado": random.choice(["Activo", "Activo", "Finalizado", "En pausa"]),
    })

with open(f"{OUT}/proyectos.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=proyectos[0].keys())
    w.writeheader()
    w.writerows(proyectos)

# ---------- PRESUPUESTOS (simula Excel) ----------
presupuestos = []
for p in proyectos:
    for anio in [2023, 2024]:
        for cat in random.sample(CATEGORIAS, k=random.randint(2, 4)):
            presupuestos.append({
                "Proyecto": id_proyecto_variant(int(p["id_proyecto"][1:])),  # nombre de columna distinto a gastos.csv
                "Anio": anio,
                "categoria_gasto": texto_sucio(cat),
                "importe_presupuestado": importe_variant(round(random.uniform(2000, 40000), 2)),
            })

with open(f"{OUT}/presupuestos.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=presupuestos[0].keys())
    w.writeheader()
    w.writerows(presupuestos)

# ---------- PROVEEDORES (simula ERP) ----------
nombres_prov = ["ACME Suministros", "Tecnodata SL", "Global Office", "Nexo Formacion",
                 "Viatges Catalunya", "InfraSys", "Papeleria Marti", "ConsultCat",
                 "Impresa Digital", "LogiTrans", "EventoPro", "DataCore Solutions",
                 "Mobiliari Oficina", "Neteja Integral", "Seguretat Nord", "TransFast",
                 "CloudIB", "Assessoria Puig"]
proveedores = []
for i, nom in enumerate(nombres_prov[:N_PROVEEDORES], start=1):
    proveedores.append({
        "id_proveedor": f"PR{i:03d}",
        "nombre": nom,
        "categoria_servicio": random.choice(["Material", "Servicios", "Formacion", "Transporte", "Tecnologia"]),
    })

with open(f"{OUT}/proveedores.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=proveedores[0].keys())
    w.writeheader()
    w.writerows(proveedores)

# ---------- EMPLEADOS (simula RRHH) ----------
nombres_emp = ["Marc", "Laia", "Jordi", "Elena", "Xavi", "Nuria", "Oriol", "Clara",
               "Sergi", "Meritxell", "Toni", "Judit", "Bernat", "Alba", "Ferran"]
apellidos_emp = ["Soler", "Puig", "Vidal", "Roig", "Fabra", "Serra", "Camps", "Riera", "Bosch"]

empleados = []
for i in range(1, N_EMPLEADOS + 1):
    nombre_completo = f"{random.choice(nombres_emp)} {random.choice(apellidos_emp)}"
    dept = random.choice(DEPARTAMENTOS)
    proyecto_asignado = random.choice(proyectos)["id_proyecto"] if random.random() > 0.1 else ""
    row = {
        "id_empleado": f"E{i:03d}",
        "nombre": texto_sucio(nombre_completo) if random.random() < 0.15 else nombre_completo,
        "departamento": dept if random.random() > 0.05 else "",  # algún nulo
        "id_proyecto_asignado": proyecto_asignado,
        "coste_mensual": importe_variant(round(random.uniform(1800, 4200), 2)),
    }
    empleados.append(row)

# duplicar un par de empleados a propósito (duplicados)
empleados.append(dict(empleados[3]))
empleados.append(dict(empleados[10]))

with open(f"{OUT}/empleados.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=empleados[0].keys())
    w.writeheader()
    w.writerows(empleados)

# ---------- GASTOS (simula ERP) ----------
N_GASTOS = 600
gastos = []
for i in range(1, N_GASTOS + 1):
    p = random.choice(proyectos)
    inicio = date.fromisoformat(p["fecha_inicio"])
    fin = date.fromisoformat(p["fecha_fin"])
    dias_rango = max((fin - inicio).days, 1)
    fecha_gasto = inicio + timedelta(days=random.randint(0, dias_rango))
    prov = random.choice(proveedores)
    proveedor_ref = prov["nombre"] if random.random() < 0.7 else prov["id_proveedor"]

    row = {
        "id_gasto": f"G{i:04d}",
        "id_proyecto": id_proyecto_variant(int(p["id_proyecto"][1:])),
        "fecha": fecha_variant(fecha_gasto),
        "categoria": texto_sucio(random.choice(CATEGORIAS)) if random.random() < 0.3 else random.choice(CATEGORIAS),
        "proveedor": proveedor_ref,
        "importe": importe_variant(round(random.uniform(50, 8000), 2)),
        "descripcion": random.choice(["Material oficina", "Servicio externo", "Desplazamiento",
                                        "Curso formacion", "Campaña difusion", "Mantenimiento", ""]),
    }
    gastos.append(row)

# duplicar unas filas exactas
gastos.append(dict(gastos[50]))
gastos.append(dict(gastos[200]))

with open(f"{OUT}/gastos.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=gastos[0].keys())
    w.writeheader()
    w.writerows(gastos)

print("Generados:")
print(f"  proyectos.csv     -> {len(proyectos)} filas")
print(f"  presupuestos.csv  -> {len(presupuestos)} filas")
print(f"  proveedores.csv   -> {len(proveedores)} filas")
print(f"  empleados.csv     -> {len(empleados)} filas (incluye 2 duplicados)")
print(f"  gastos.csv        -> {len(gastos)} filas (incluye 2 duplicados)")
