# Подключение Groq API

Для AI-анализа проекта используется Groq API. Этот ключ не связан с OAuth amoCRM.

## Где получить ключ

1. Откройте https://console.groq.com/keys.
2. Войдите или создайте аккаунт Groq.
3. Создайте API key.
4. Сохраните ключ в менеджере паролей. Не публикуйте его и не отправляйте в чаты.

## Где хранить ключ

Для проверки через GitHub Actions добавьте секрет репозитория с точным именем `GROQ_API_KEY`:

Settings → Secrets and variables → Actions → New repository secret.

Для будущего запуска самого приложения на сервере этот же ключ нужно будет отдельно добавить в переменные окружения/Secrets сервера. GitHub Actions secrets автоматически на сервер не переносятся.

## Модель

По умолчанию используется `qwen/qwen3.8-27b`. Список доступных моделей Groq может меняться; проверяйте его в официальной документации.

## Безопасность

Не вставляйте реальный ключ в GitHub-файлы, исходный код или Telegram. Если ключ случайно стал публичным, отзовите его в Groq Console и создайте новый.

- Groq API key используется для анализа текстов моделью Groq.
- amoCRM отдельно выдаёт OAuth Client ID, Client Secret, authorization code и access/refresh tokens.
- Ключи Groq и amoCRM нельзя подменять друг другом.
- Расходы на Groq API регулируются тарифами Groq и отдельно от подписки ChatGPT.
- Проект использует Chat Completions API: `https://api.groq.com/openai/v1/chat/completions`.
