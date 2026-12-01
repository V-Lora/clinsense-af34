import os, boto3

def carregar_env():
    for base in (".", ".."):
        p = os.path.join(base, ".env")
        if os.path.exists(p):
            for linha in open(p, encoding="utf-8"):
                linha = linha.strip()
                if linha and not linha.startswith("#") and "=" in linha:
                    k, v = linha.split("=", 1)
                    os.environ.setdefault(k.strip(), v.strip().strip(chr(34)).strip(chr(39)))
            return p
    raise SystemExit("ERRO: .env nao encontrado, rode na raiz do projeto")

carregar_env()

s3 = boto3.client("s3", endpoint_url="http://127.0.0.1:9000", region_name="us-east-1",
                  aws_access_key_id=os.environ["MINIO_ROOT_USER"],
                  aws_secret_access_key=os.environ["MINIO_ROOT_PASSWORD"])

print("== MinIO ==")
r = s3.list_objects_v2(Bucket="clinsense-raw", MaxKeys=20)
print("objetos:", r.get("KeyCount", 0))
for o in r.get("Contents", []):
    print("  ", o["Key"], o["Size"], "bytes")

ddb = boto3.client("dynamodb", endpoint_url="http://127.0.0.1:4566", region_name="us-east-1",
                   aws_access_key_id="test", aws_secret_access_key="test")

print("== DynamoDB ==")
for tabela in ("clinsense_quente", "clinsense_alertas"):
    try:
        total = ddb.scan(TableName=tabela, Select="COUNT")["Count"]
        print(tabela, "->", total, "itens")
        if total:
            itens = ddb.scan(TableName=tabela, Limit=5)["Items"]
            for it in itens:
                resumo = {k: list(v.values())[0] for k, v in it.items()
                          if k in ("patient_id", "ts", "bpm", "spo2", "motivo")}
                print("   ", resumo)
    except Exception as e:
        print(tabela, "-> ERRO:", e)
