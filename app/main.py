from fastapi import FastAPI
from app.schemas import UserRequest, FindingDetails, ClauseResponse
from openai import AsyncOpenAI
import os
from dotenv import load_dotenv

load_dotenv()


app=FastAPI()



api_key=os.getenv("OPENAI_API_KEY")
base_url = os.getenv("OPENAI_BASE_URL")
model_name = os.getenv("OPENAI_MODEL")

client=AsyncOpenAI(api_key=api_key, base_url=base_url)

@app.get('/health')
def status_check():
    return {'status': 'ok'}

@app.post('/api/v1/clause', response_model=ClauseResponse)
async def clause_text(request: UserRequest):
    completion = await client.beta.chat.completions.parse(
        model=model_name,
        temperature=request.temperature,
        response_format=ClauseResponse,
        messages=[
            {
             "role": "system",
                "content": (
                 "Ты юрист компании Paragraf. Твоя задача — проверять текст на наличие опасностей. "
                    "Соотноси опасности с кодексом РФ, тебе нужно находить пункты, которые выглядят опасно или подозрительно. "
                    "Если не хватает контекста и ты не уверен в наличии ошибки, укажи, что контекста недостаточно. "
                    "Обязательно предложи безопасное исправление."
                ),
            },
            {
                "role": "user",
                "content": f"Роль: {request.user_role}\nСам текст:\n```\n{request.clause_str}\nТип договора:{request.contract_type}```",
            },
        ],
        
    )
    result = completion.choices[0].message.parsed
    return result

