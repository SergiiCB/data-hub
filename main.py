"""
main.py
Orquesta el pipeline completo: EXTRACT -> TRANSFORM -> VALIDATE -> LOAD.
Ejecutar con: python3 main.py
"""
import sys
import logging
import os

sys.path.insert(0, "src")

from extract.extract import extraer_todas_las_fuentes
from transform.transform import transformar_todas_las_fuentes
from validate.validate import validar_todas_las_fuentes
from load.load import guardar_resultados

os.makedirs("logs", exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.FileHandler("logs/pipeline.log"),
        logging.StreamHandler(sys.stdout),
    ],
)
logger = logging.getLogger("main")


def main():
    logger.info("=== Iniciando pipeline ETL ===")

    logger.info("--- EXTRACT ---")
    datos_crudos = extraer_todas_las_fuentes()

    logger.info("--- TRANSFORM ---")
    datos_limpios = transformar_todas_las_fuentes(datos_crudos)

    logger.info("--- VALIDATE ---")
    resultados = validar_todas_las_fuentes(datos_limpios)

    logger.info("--- LOAD ---")
    guardar_resultados(resultados)

    logger.info("=== Pipeline finalizado correctamente ===")


if __name__ == "__main__":
    main()
