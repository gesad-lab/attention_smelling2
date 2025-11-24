from openai import OpenAI

client = OpenAI(api_key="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")

# listar modelos disponíveis
models = client.models.list()
for model in models:
    print(model.id)
