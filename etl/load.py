import os
import csv
import sqlite3
import pandas as pd

DB_PATH = os.path.join("..", "data", "database.db")
CSV_PATH = os.path.join("..", "data", "staging", "ibge_sidra_staging.csv")

DDL_INDICADORES_API = """
CREATE TABLE IF NOT EXISTS indicadores_api (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    cod_ibge TEXT,              -- se disponível na transformação
    municipio TEXT,
    month TEXT,                 -- ISO: YYYY-MM-DD
    value REAL,
    variable TEXT
);
"""

DDL_MUNICIPIOS = """
CREATE TABLE IF NOT EXISTS municipios (
    cod_ibge TEXT PRIMARY KEY,
    nome TEXT
);
"""

def get_connection(db_path=DB_PATH):
    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA synchronous=NORMAL;")
    return conn

def create_tables(conn):
    cur = conn.cursor()
    cur.execute(DDL_INDICADORES_API)
    cur.execute(DDL_MUNICIPIOS)
    conn.commit()

def load_staging_csv(csv_path=CSV_PATH):
    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"CSV não encontrado em: {csv_path}")

    df = pd.read_csv(csv_path, sep=';', dtype=str)  #
    df = df.rename(columns={
        'Municipio': 'municipio',
        'Month': 'month',
        'Value': 'value',
        'Variable': 'variable'
    })

    df['month'] = pd.to_datetime(df['month'], errors='coerce').dt.strftime('%Y-%m-%d')
    df['value'] = (
        df['value']
        .astype(str)
        .str.replace(',', '.', regex=False)
        .astype(float)
    )

    if 'cod_ibge' not in df.columns:
        df['cod_ibge'] = None

    df = df[['cod_ibge', 'municipio', 'month', 'value', 'variable']]

    df = df.dropna(subset=['month', 'value'])

    return df

def insert_indicadores_api(conn, df):
    cur = conn.cursor()
    rows = list(df.itertuples(index=False, name=None))
    cur.execute("BEGIN;")
    cur.executemany("""
        INSERT INTO indicadores_api (cod_ibge, municipio, month, value, variable)
        VALUES (?, ?, ?, ?, ?)
    """, rows)
    conn.commit()
    return len(rows)

def upsert_municipios(conn, df):
    if df['cod_ibge'].notna().any():
        cur = conn.cursor()
        cur.execute("BEGIN;")
        for cod_ibge, nome in df[['cod_ibge', 'municipio']].dropna().drop_duplicates().itertuples(index=False, name=None):
            cur.execute("""
                INSERT INTO municipios (cod_ibge, nome)
                VALUES (?, ?)
                ON CONFLICT(cod_ibge) DO UPDATE SET nome=excluded.nome;
            """, (str(cod_ibge), nome))
        conn.commit()

def validate(conn):
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM indicadores_api;")
    total = cur.fetchone()[0]

    
    cur.execute("""
        SELECT municipio, month, value, variable
        FROM indicadores_api
        ORDER BY id DESC
        LIMIT 5;
    """)
    sample = cur.fetchall()

    cur.execute("SELECT DISTINCT variable FROM indicadores_api;")
    variables = [row[0] for row in cur.fetchall()]

    print(f"[VALIDAÇÃO] Registros em indicadores_api: {total}")
    print(f"[VALIDAÇÃO] Variáveis distintas: {variables}")
    print("[VALIDAÇÃO] Amostra (5 últimas linhas):")
    for r in sample:
        print("  ", r)

def main():
    print("Iniciando carga no SQLite…")
    conn = get_connection()
    try:
        create_tables(conn)
        df = load_staging_csv()
        inserted = insert_indicadores_api(conn, df)
        upsert_municipios(conn, df)
        print(f"Linhas inseridas em indicadores_api: {inserted}")
        validate(conn)
        print("Carga finalizada com sucesso.")
    except Exception as e:
        print(f"[ERRO] {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    main()
