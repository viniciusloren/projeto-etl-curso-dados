import os
import time
from datetime import datetime
import schedule
from utils import setup_logger
from extract import ExtractorIBGE_SIDRA
from conversion import IBGESidraProcessor
import load  



ETL_DAILY_TIME = os.getenv("ETL_DAILY_TIME", "09:00")
ETL_RUN_ON_START = os.getenv("ETL_RUN_ON_START", "1") == "1"


def run_pipeline():
    logger = setup_logger()
    start_ts = datetime.now()
    logger.info("Iniciando pipeline ETL...")

    try:
        logger.info("[EXTRACT] Iniciando extração da API IBGE/SIDRA")
        extractor = ExtractorIBGE_SIDRA(
        api_url="https://apisidra.ibge.gov.br/values/t/1419/n6/all",
        output_path="../data/raw/ibge_sidra_raw.json",
    )
        extractor.run()
        logger.info("[EXTRACT] Concluída")

        logger.info("[TRANSFORM] Iniciando transformação e limpeza")
        processor = IBGESidraProcessor(
            input_path="../data/raw/ibge_sidra_raw.json",
            output_dir="../data/staging",
            output_filename="ibge_sidra_staging.csv",
        )
        processor.run()
        logger.info("[TRANSFORM] Concluída")

        logger.info("[LOAD] Iniciando carga no SQLite")
        load.main()
        logger.info("[LOAD] Concluída")

        elapsed = (datetime.now() - start_ts).total_seconds()
        logger.info(f"Pipeline finalizada com sucesso em {elapsed:.1f}s")

    except Exception as e:
        setup_logger().exception(f"Falha geral na pipeline: {e}")
       


def start_scheduler():
    logger = setup_logger()
    logger.info("Iniciando scheduler...")

    if ETL_RUN_ON_START:
        logger.info("▶Execução imediata habilitada (ETL_RUN_ON_START=1)")
        run_pipeline()

    schedule.every().day.at(ETL_DAILY_TIME).do(run_pipeline)
    logger.info(f"Pipeline agendada diariamente às {ETL_DAILY_TIME}")

    try:
        while True:
            schedule.run_pending()
            time.sleep(60)
    except KeyboardInterrupt:
        logger.info("Encerrando scheduler (Ctrl+C detectado)")


if __name__ == "__main__":
    start_scheduler()