# مرحله ۱: راه‌اندازی محیط و ساختار پروژه

## 🎯 هدف
یک پوشه‌ی پروژه با محیط مجازی پایتون، گیت و ساختار پوشه‌بندی استاندارد.

## پیش‌نیازها
- Python 3.11 یا جدیدتر (`python --version`)
- Git (`git --version`)
- یک ادیتور (VS Code پیشنهاد می‌شود)
- حساب GitHub

## قدم ۱: ساخت پوشه و محیط مجازی

**چرا محیط مجازی؟** هر پروژه کتابخانه‌ها و نسخه‌های خودش را لازم دارد. venv باعث می‌شود پکیج‌های این پروژه با پروژه‌های دیگر قاطی نشوند.

```bash
mkdir house-price-api
cd house-price-api
python -m venv .venv
```

فعال‌سازی:
```bash
# Linux / macOS
source .venv/bin/activate

# Windows (PowerShell)
.venv\Scripts\Activate.ps1
```
بعد از فعال‌سازی، اول خط ترمینال `(.venv)` می‌بینید.

## قدم ۲: ساختار پوشه‌ها

```text
house-price-api/
├── app/              # کد API (FastAPI)
│   └── routers/      # مسیرهای API دسته‌بندی‌شده
├── ml/               # کد آموزش مدل
├── models/           # خروجی مدل آموزش‌دیده (در گیت ذخیره نمی‌شود)
├── tests/            # تست‌ها
└── docs/             # همین راهنما
```

```bash
mkdir -p app/routers ml models tests docs
touch app/__init__.py app/routers/__init__.py ml/__init__.py tests/__init__.py models/.gitkeep
```

> 💡 **چرا `ml` و `app` جدا هستند؟** آموزش مدل و سرو کردن مدل دو کار متفاوت‌اند. آموزش یک بار (یا گاهی) اجرا می‌شود، API همیشه روشن است. این جداسازی در پروژه‌های واقعی خیلی رایج است.
>
> فایل‌های خالی `__init__.py` به پایتون می‌گویند این پوشه یک «پکیج» است تا بتوانیم بنویسیم `from app.schemas import ...`.

## قدم ۳: وابستگی‌ها

فایل `requirements.txt` (برای اجرای برنامه):
```text
fastapi>=0.115,<1.0
uvicorn[standard]>=0.30
pydantic>=2.7,<3.0
pydantic-settings>=2.3
scikit-learn>=1.5,<2.0
pandas>=2.2
joblib>=1.4
```

فایل `requirements-dev.txt` (فقط برای توسعه و تست):
```text
-r requirements.txt
pytest>=8.0
httpx>=0.27
ruff>=0.6
```

```bash
pip install -r requirements-dev.txt
```

> 💡 جدا کردن وابستگی‌های dev یعنی ایمیج داکر نهایی pytest و ruff را ندارد و سبک‌تر است.

## قدم ۴: گیت

فایل `.gitignore` بسازید (نسخه‌ی کامل در ریپو هست). مهم‌ترین خط‌ها:
```text
.venv/
__pycache__/
.env
models/*
!models/.gitkeep
```

**چرا مدل را در گیت نمی‌گذاریم؟** فایل مدل باینری و معمولاً حجیم است و با هر بار آموزش عوض می‌شود. به‌جایش **کدی که مدل را می‌سازد** در گیت است؛ هر کس می‌تواند مدل را دوباره بسازد.

```bash
git init
git add .
git commit -m "chore: initial project structure"
```

## قدم ۵ (اختیاری ولی حرفه‌ای): ruff

`ruff` کد شما را از نظر خطاهای رایج و قالب‌بندی بررسی می‌کند. تنظیماتش در `pyproject.toml` است:
```toml
[tool.ruff]
line-length = 100
target-version = "py311"

[tool.ruff.lint]
select = ["E", "F", "I", "B", "UP"]
```
```bash
ruff check .      # پیدا کردن مشکل
ruff format .     # مرتب کردن کد
```

## ✅ چک‌پوینت
- `python -c "import fastapi, sklearn; print('ok')"` خروجی `ok` می‌دهد.
- `git log` یک کامیت نشان می‌دهد.

## 📝 کامیت پیشنهادی
`chore: initial project structure and dependencies`
