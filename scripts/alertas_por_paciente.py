import collections, json, os, subprocess
out = subprocess.run(
    ["docker", "exec", "clinsense-localstack", "awslocal", "dynamodb", "scan",
     "--table-name", "clinsense_alertas", "--projection-expression", "patient_id"],
    capture_output=True, text=True)
itens = json.loads(out.stdout)["Items"]
c = collections.Counter(i["patient_id"]["S"] for i in itens)
print("total de alertas:", sum(c.values()))
print("pacientes com alerta:", len(c))
for p, n in c.most_common():
    print("  %-6s %4d" % (p, n))
