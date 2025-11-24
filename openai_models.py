from openai import OpenAI

client = OpenAI(api_key="")

# listar modelos disponíveis
models = client.models.list()
for model in models:
    print(model.id)
