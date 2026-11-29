# مرحله ۷: داکر

## 🎯 هدف
پروژه را طوری بسته‌بندی کنیم که روی هر سیستمی با یک دستور اجرا شود.

## داکر به زبان ساده
«روی سیستم من کار می‌کنه!» — داکر این مشکل را حل می‌کند. **ایمیج (image)** یک بسته‌ی کامل است: سیستم‌عامل سبک + پایتون + کتابخانه‌ها + کد + مدل. **کانتینر (container)** یک نسخه‌ی در حال اجرای آن ایمیج است.

نصب: [Docker Desktop](https://www.docker.com/products/docker-desktop/) برای ویندوز و مک.

## Dockerfile چندمرحله‌ای — [`Dockerfile`](../Dockerfile)

```dockerfile
# مرحله ۱: پایه با وابستگی‌ها
FROM python:3.11-slim AS base
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

# مرحله ۲: آموزش مدل
FROM base AS trainer
COPY ml/ ml/
RUN python -m ml.train --output-dir models

# مرحله ۳: ایمیج نهایی
FROM base AS runtime
RUN useradd --create-home --uid 1001 appuser
COPY --chown=appuser:appuser app/ app/
COPY --from=trainer --chown=appuser:appuser /app/models/ models/
USER appuser
EXPOSE 8000
HEALTHCHECK ... CMD python -c "...urlopen('http://localhost:8000/health')"
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### هر بخش چرا این‌طوری است؟

| تصمیم | دلیل |
|---|---|
| `python:3.11-slim` | ایمیج پایه‌ی سبک (چند صد مگابایت کمتر از نسخه‌ی کامل) |
| اول `requirements.txt`، بعد کد | **کش لایه‌ها**: تا وقتی وابستگی‌ها عوض نشده‌اند، داکر نصبشان را تکرار نمی‌کند و build خیلی سریع‌تر می‌شود |
| مرحله‌ی `trainer` جدا | مدل هنگام build ساخته می‌شود و فقط فایل نهایی‌اش به ایمیج آخر منتقل می‌شود؛ کد آموزش در ایمیج نهایی نیست |
| `USER appuser` | اجرا با کاربر غیر root؛ اگر کسی به کانتینر نفوذ کند، دسترسی کامل ندارد |
| `HEALTHCHECK` | داکر خودش هر ۳۰ ثانیه `/health` را چک می‌کند |
| `--host 0.0.0.0` | بدون این، سرور فقط از داخل کانتینر در دسترس است |
| `.dockerignore` | تست‌ها، venv، گیت و … وارد ایمیج نمی‌شوند |

## اجرا

```bash
docker build -t house-price-api .
docker run --rm -p 8000:8000 house-price-api
```
`-p 8000:8000` یعنی پورت ۸۰۰۰ سیستم شما به پورت ۸۰۰۰ کانتینر وصل شود. حالا http://localhost:8000/docs باز می‌شود.

یا با docker compose:
```bash
docker compose up --build
```

دستورهای مفید:
```bash
docker images                 # لیست ایمیج‌ها و حجمشان
docker ps                     # کانتینرهای در حال اجرا (ستون STATUS سلامت را نشان می‌دهد)
docker logs <container_id>    # لاگ‌ها
```

## ✅ چک‌پوینت
- `docker ps` وضعیت `(healthy)` نشان می‌دهد.
- `/predict` از داخل کانتینر جواب می‌دهد.

## 🏋️ تمرین
1. با `-e APP_LOG_LEVEL=DEBUG` کانتینر را اجرا کنید و تفاوت لاگ‌ها را ببینید.
2. حجم ایمیج را با `docker images` ببینید. با `python:3.11` (غیر slim) مقایسه کنید.

## 📝 کامیت پیشنهادی
`build: add multi-stage Dockerfile and docker compose`
