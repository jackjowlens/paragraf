from fastapi import FastAPI, HTTPException
from openai import APITimeoutError, AsyncOpenAI, RateLimitError
from app.schemas import UserRequest, FindingDetails, ClauseResponse
import os
from dotenv import load_dotenv

load_dotenv()


app = FastAPI()


api_key = os.getenv("OPENAI_API_KEY")
base_url = os.getenv("OPENAI_BASE_URL")
model_name = os.getenv("OPENAI_MODEL")

client = AsyncOpenAI(
    api_key=api_key,
    base_url=base_url,
    timeout=40.0,
    max_retries=0,
)

@app.get('/health')
def status_check():
    return {'status': 'ok'}


@app.post('/api/v1/clause', response_model=ClauseResponse)
async def clause_text(request: UserRequest):
    print("AUDIT: вошли в обработчик", flush=True)
    try:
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
    except RateLimitError as error:
        retry_after = error.response.headers.get("Retry-After")
        headers = {"Retry-After": retry_after} if retry_after else None
        raise HTTPException(
            status_code=429,
            detail="OpenRouter ограничил запросы",
            headers=headers,
        ) from error

    except APITimeoutError as error:
       raise HTTPException(
            status_code=504,
            detail="Истекло время ожидания ответа модели",
        ) from error
    result = completion.choices[0].message.parsed
    return result
