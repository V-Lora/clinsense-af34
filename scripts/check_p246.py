import os, boto3
for line in open(".env", encoding="utf-8"):
    line = line.strip()
    if line and "=" in line and not line.startswith("#"):
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))

ddb = boto3.client("dynamodb", endpoint_url="http://127.0.0.1:4566", region_name="us-east-1",
                   aws_access_key_id="test", aws_secret_access_key="test")

def contar(tabela, paciente=None):
    kw = {"TableName": tabela}
    if paciente:
        kw["FilterExpression"] = "patient_id = :p"
        kw["ExpressionAttributeValues"] = {":p": {"S": paciente}}
    total, itens = 0, []
    while True:
        r = ddb.scan(**kw)
        total += r["Count"]
        itens.extend(r["Items"])
        if "LastEvaluatedKey" not in r:
            return total, itens
        kw["ExclusiveStartKey"] = r["LastEvaluatedKey"]

n, _ = contar("clinsense_quente")
print("clinsense_quente:", n, "registros")

n, _ = contar("clinsense_alertas")
print("clinsense_alertas:", n, "alertas")

n, itens = contar("clinsense_alertas", "P246")
print("alertas do P246:", n)
for it in itens[:5]:
    print("  ", {k: list(v.values())[0] for k, v in it.items()
                 if k in ("patient_id", "ts", "bpm", "spo2", "motivo")})
