import app.models as m

print("USED FILE:", m.__file__)

with open(m.__file__, "r", encoding="utf-8") as f:
    content = f.read()

print("HAS mapped_column in Table =", "mapped_column(" in content and "Table(" in content)
