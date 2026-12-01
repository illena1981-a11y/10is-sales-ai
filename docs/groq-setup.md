# Подключение Groq API

Для AI-анализа проекта используется Groq API. Этот ключ не связан с OAuth amoCRM.

## Где получить ключ

1. Откройте https://console.groq.com/keys.
2. Войдите или создайте аккаунт Groq.
3. Создайте API key.
4. Сохраните ключ в менеджере паролей. Не публикуйте его и не отправляйте в чаты.

## Как добавить ключ в проект

В локальном файле `.env` или в Secrets/Environment Variables на сервере задайте:

```dotenv
GROQ_API_KEY=ваш_секретный_ключ
GROQ_MODEL=llama-3.3-70b-versatile
GROQ_BASE_URL=https://api.groq.com/openai/v1
```

Не вставляйте реальный ключ в GitHub, исходный код или Telegram. Если ключ случайно стал публичным, отзовите его в Groq Console и создайте новый.

## Важно

- Groq API key используется для анализа текстов моделью Groq.
- amoCRM отдельно выдаёт OAuth Client ID, Client Secret, authorization code и access/refresh tokens.
- Ключи Groq и amoCRM нельзя подменять друг другом.
- Расходы на Groq API регулируются тарифами Groq и отдельно от подписки ChatGPT.
- Проект использует Chat Completions API по адресу `https://api.groq.com/openai/v1/chat/completions`.
