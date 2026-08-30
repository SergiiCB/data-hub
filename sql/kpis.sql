-- kpis.sql
-- Consultas de reporting economico sobre el modelo estrella.

-- 1. Presupuesto total y gasto total por proyecto, con % de ejecucion
SELECT
    p.id_proyecto,
    p.nombre,
    COALESCE(pres.total_presupuestado, 0) AS presupuesto_total,
    COALESCE(g.total_gastado, 0) AS gasto_total,
    ROUND(
        COALESCE(g.total_gastado, 0) / NULLIF(pres.total_presupuestado, 0) * 100,
        1
    ) AS pct_ejecucion,
    COALESCE(pres.total_presupuestado, 0) - COALESCE(g.total_gastado, 0) AS presupuesto_disponible
FROM dim_proyecto p
LEFT JOIN (
    SELECT id_proyecto, SUM(importe_presupuestado) AS total_presupuestado
    FROM fact_presupuesto
    GROUP BY id_proyecto
) pres ON pres.id_proyecto = p.id_proyecto
LEFT JOIN (
    SELECT id_proyecto, SUM(importe) AS total_gastado
    FROM fact_gasto
    GROUP BY id_proyecto
) g ON g.id_proyecto = p.id_proyecto
ORDER BY pct_ejecucion DESC NULLS LAST;


-- 2. Gasto por categoria (toda la organizacion)
SELECT
    c.nombre_categoria,
    SUM(g.importe) AS gasto_total,
    COUNT(*) AS num_gastos
FROM fact_gasto g
JOIN dim_categoria c ON c.id_categoria = g.id_categoria
GROUP BY c.nombre_categoria
ORDER BY gasto_total DESC;


-- 3. Evolucion mensual del gasto
SELECT
    f.anio,
    f.mes,
    f.nombre_mes,
    SUM(g.importe) AS gasto_mes
FROM fact_gasto g
JOIN dim_fecha f ON f.fecha = g.fecha
GROUP BY f.anio, f.mes, f.nombre_mes
ORDER BY f.anio, f.mes;


-- 4. Proyectos con sobrecoste (gasto > presupuesto)
SELECT
    p.id_proyecto,
    p.nombre,
    pres.total_presupuestado AS presupuesto_total,
    g.total_gastado AS gasto_total,
    g.total_gastado - pres.total_presupuestado AS desviacion
FROM dim_proyecto p
JOIN (
    SELECT id_proyecto, SUM(importe_presupuestado) AS total_presupuestado
    FROM fact_presupuesto
    GROUP BY id_proyecto
) pres ON pres.id_proyecto = p.id_proyecto
JOIN (
    SELECT id_proyecto, SUM(importe) AS total_gastado
    FROM fact_gasto
    GROUP BY id_proyecto
) g ON g.id_proyecto = p.id_proyecto
WHERE g.total_gastado > pres.total_presupuestado
ORDER BY desviacion DESC;


-- 5. Coste de personal por proyecto
SELECT
    p.id_proyecto,
    p.nombre,
    SUM(fp.coste_mensual) AS coste_personal_total,
    COUNT(DISTINCT fp.id_empleado) AS num_empleados
FROM dim_proyecto p
JOIN fact_personal fp ON fp.id_proyecto = p.id_proyecto
GROUP BY p.id_proyecto, p.nombre
ORDER BY coste_personal_total DESC;