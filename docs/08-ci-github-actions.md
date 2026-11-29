# مرحله ۸: CI با GitHub Actions

## 🎯 هدف
با هر push یا Pull Request، گیت‌هاب خودش کد را lint و تست کند و ایمیج داکر را بسازد.

## CI چیست؟
**Continuous Integration** = «هر تغییر، خودکار بررسی شود». اگر کسی (حتی خودتان!) کدی بزند که تست‌ها را خراب کند، فوراً با علامت ❌ قرمز می‌فهمید.

## فایل workflow — [`.github/workflows/ci.yml`](../.github/workflows/ci.yml)

```yaml
name: CI

on:
  push:
    branches: [main]
  pull_request:

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4            # گرفتن کد
      - uses: actions/setup-python@v5        # نصب پایتون
        with:
          python-version: "3.11"
          cache: pip                         # کش پکیج‌ها برای سرعت
      - run: pip install -r requirements-dev.txt
      - run: ruff check .                    # lint
      - run: ruff format --check .           # چک قالب‌بندی
      - run: pytest                          # تست‌ها

  docker:
    needs: test                              # فقط اگر تست‌ها پاس شدند
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: docker build -t house-price-api .
```

**مفاهیم کلیدی:**
- `on`: چه زمانی اجرا شود.
- `jobs`: کارهای مستقل؛ هر کدام روی یک ماشین مجازی تازه.
- `needs`: ترتیب و وابستگی بین jobها.
- `steps`: دستورها به ترتیب؛ اگر یکی شکست بخورد، job قرمز می‌شود.

> 💡 اینجا می‌بینید چرا در مرحله‌ی ۶ تست‌ها را مستقل از مدل واقعی نوشتیم: ماشین CI فایل مدل ندارد.

## دیدن نتیجه
بعد از push، در ریپو به تب **Actions** بروید.

## Badge برای README
در README این خط را بگذارید (`YOUR_USERNAME` را عوض کنید):
```markdown
![CI](https://github.com/YOUR_USERNAME/house-price-api/actions/workflows/ci.yml/badge.svg)
```
یک نشان سبز «CI passing» بالای README نمایش داده می‌شود. کوچک است، ولی به بیننده می‌گوید شما با شیوه‌ی کار حرفه‌ای آشنایید.

## ✅ چک‌پوینت
- بعد از push، تب Actions تیک سبز نشان می‌دهد.
- یک تست را عمداً خراب کنید، push کنید، قرمز شدن را ببینید، بعد درستش کنید.

## 🏋️ تمرین
1. به `test` یک **matrix** اضافه کنید تا روی Python 3.11 و 3.12 همزمان تست شود.
2. یک job جدا بسازید که `python -m ml.train` را اجرا کند و MAE را چک کند (مثلاً اگر از 0.4 بیشتر شد، شکست بخورد). این یعنی «تست کیفیت مدل».

## 📝 کامیت پیشنهادی
`ci: add GitHub Actions workflow for lint, tests and docker build`
