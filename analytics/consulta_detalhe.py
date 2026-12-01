import os
import sys

import duckdb

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

for linha in open(".env", encoding="utf-8"):
    linha = linha.strip()
    if linha and "=" in linha and not linha.startswith("#"):
        k, v = linha.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))

usuario = os.environ["MINIO_ROOT_USER"]
senha = os.environ["MINIO_ROOT_PASSWORD"]

con = duckdb.connect()
try:
    con.execute("INSTALL httpfs;")
except Exception:
    pass
con.execute("LOAD httpfs;")
con.execute("SET s3_endpoint='127.0.0.1:9000'")
con.execute("SET s3_access_key_id='%s'" % usuario)
con.execute("SET s3_secret_access_key='%s'" % senha)
con.execute("SET s3_use_ssl=false")
con.execute("SET s3_url_style='path'")
con.execute("SET s3_region='us-east-1'")

consulta = """
SELECT patient_id,
       COUNT(*) AS leituras,
       ROUND(AVG(TRY_CAST(bpm AS INTEGER)), 1) AS bpm_medio,
       MAX(TRY_CAST(bpm AS INTEGER)) AS bpm_max,
       MIN(TRY_CAST(spo2 AS INTEGER)) AS spo2_min,
       SUM(CASE WHEN TRY_CAST(bpm AS INTEGER) > 120
                 AND TRY_CAST(spo2 AS INTEGER) < 92
                THEN 1 ELSE 0 END) AS anomalias
FROM read_json_auto('s3://clinsense-raw/leituras/**/*.json')
GROUP BY patient_id
ORDER BY anomalias DESC, bpm_medio DESC
"""

linhas = con.sql(consulta).fetchall()

print("%-9s %9s %11s %8s %9s %10s" % (
    "paciente", "leituras", "bpm_medio", "bpm_max", "spo2_min", "anomalias"))
print("-" * 62)
for p, n, bm, bx, smin, a in linhas:
    print("%-9s %9d %11.1f %8d %9d %10d" % (p, n, bm, bx, smin, a))
print("-" * 62)
print("total de pacientes: %d" % len(linhas))
