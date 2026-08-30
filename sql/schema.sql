-- schema.sql
-- Modelo estrella: dimensiones + hechos para reporting economico.
-- Ejecutar con: psql reporting_economico -f sql/schema.sql

-- ===================== DIMENSIONES =====================

CREATE TABLE dim_proyecto (
    id_proyecto     VARCHAR(10) PRIMARY KEY,
    nombre          VARCHAR(100) NOT NULL,
    departamento    VARCHAR(50),
    responsable     VARCHAR(100),
    fecha_inicio    DATE,
    fecha_fin       DATE,
    estado          VARCHAR(20)
);

CREATE TABLE dim_empleado (
    id_empleado             VARCHAR(10) PRIMARY KEY,
    nombre                  VARCHAR(100) NOT NULL,
    departamento            VARCHAR(50),
    id_proyecto_asignado    VARCHAR(10) REFERENCES dim_proyecto(id_proyecto),
    coste_mensual           NUMERIC(10,2) CHECK (coste_mensual > 0)
);

CREATE TABLE dim_proveedor (
    id_proveedor        VARCHAR(10) PRIMARY KEY,
    nombre              VARCHAR(100) NOT NULL,
    categoria_servicio  VARCHAR(50)
);

CREATE TABLE dim_categoria (
    id_categoria    SERIAL PRIMARY KEY,
    nombre_categoria VARCHAR(50) UNIQUE NOT NULL
);

CREATE TABLE dim_fecha (
    fecha           DATE PRIMARY KEY,
    anio            INT NOT NULL,
    mes             INT NOT NULL,
    trimestre       INT NOT NULL,
    dia_semana      VARCHAR(15) NOT NULL,
    nombre_mes      VARCHAR(15) NOT NULL
);

-- ===================== HECHOS =====================

CREATE TABLE fact_gasto (
    id_gasto        VARCHAR(10) PRIMARY KEY,
    id_proyecto     VARCHAR(10) NOT NULL REFERENCES dim_proyecto(id_proyecto),
    id_proveedor    VARCHAR(10) REFERENCES dim_proveedor(id_proveedor),
    id_categoria    INT REFERENCES dim_categoria(id_categoria),
    fecha           DATE NOT NULL REFERENCES dim_fecha(fecha),
    importe         NUMERIC(10,2) NOT NULL CHECK (importe > 0),
    descripcion     TEXT
);

CREATE TABLE fact_presupuesto (
    id_presupuesto          SERIAL PRIMARY KEY,
    id_proyecto             VARCHAR(10) NOT NULL REFERENCES dim_proyecto(id_proyecto),
    id_categoria            INT REFERENCES dim_categoria(id_categoria),
    anio                    INT NOT NULL,
    importe_presupuestado   NUMERIC(10,2) NOT NULL CHECK (importe_presupuestado > 0)
);

CREATE TABLE fact_personal (
    id_registro     SERIAL PRIMARY KEY,
    id_empleado     VARCHAR(10) NOT NULL REFERENCES dim_empleado(id_empleado),
    id_proyecto     VARCHAR(10) REFERENCES dim_proyecto(id_proyecto),
    anio            INT NOT NULL,
    mes             INT NOT NULL,
    coste_mensual   NUMERIC(10,2) NOT NULL CHECK (coste_mensual > 0)
);

-- Indices para acelerar los JOIN/GROUP BY mas habituales en reporting
CREATE INDEX idx_fact_gasto_proyecto ON fact_gasto(id_proyecto);
CREATE INDEX idx_fact_gasto_fecha ON fact_gasto(fecha);
CREATE INDEX idx_fact_presupuesto_proyecto ON fact_presupuesto(id_proyecto);
CREATE INDEX idx_fact_personal_proyecto ON fact_personal(id_proyecto);
