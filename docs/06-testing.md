# مرحله ۶: تست‌نویسی با pytest

## 🎯 هدف
مطمئن شویم API درست کار می‌کند، و هر تغییر بعدی چیزی را خراب نمی‌کند.

## چرا تست؟
بدون تست، بعد از هر تغییر باید دستی همه‌چیز را در `/docs` امتحان کنید. با تست، یک دستور `pytest` در کمتر از یک ثانیه همه را چک می‌کند. **پروژه‌ی گیت‌هابی که تست دارد، در نگاه کارفرما یک سطح بالاتر است.**

## قدم ۱: مشکل — تست‌ها به مدل واقعی وابسته نباشند
اگر تست‌ها به `models/model.joblib` وابسته باشند، روی سیستمی که مدل ندارد (مثلاً سرور CI) شکست می‌خورند. راه‌حل: در تست‌ها یک **مدل کوچک جعلی** روی داده‌ی تصادفی می‌سازیم. ما در تست، **API** را تست می‌کنیم، نه دقت مدل را.

## قدم ۲: fixtureها — [`tests/conftest.py`](../tests/conftest.py)
fixture یعنی «چیزی که تست لازم دارد و pytest خودش آماده می‌کند».

```python
@pytest.fixture(scope="session")
def model_dir(tmp_path_factory):
    # یک LinearRegression کوچک روی داده‌ی تصادفی با همان نام ستون‌ها
    ...
    return path


@pytest.fixture()
def client(model_dir):
    settings = Settings(model_path=model_dir / "model.joblib",
                        metadata_path=model_dir / "metadata.json")
    with TestClient(create_app(settings)) as c:
        yield c
```
اینجاست که **Application Factory** (مرحله‌ی ۵) به کار می‌آید: به `create_app` تنظیمات مخصوص تست می‌دهیم.

> ⚠️ `with TestClient(...)` مهم است. بدون `with`، رویداد lifespan اجرا نمی‌شود و مدل بارگذاری نمی‌شود.

## قدم ۳: نوشتن تست — [`tests/test_api.py`](../tests/test_api.py)

```python
def test_predict_returns_price(client, house):
    response = client.post("/predict", json=house)
    assert response.status_code == 200
    assert response.json()["model_version"] == "test"


def test_predict_rejects_out_of_range(client, house):
    house["latitude"] = 10
    assert client.post("/predict", json=house).status_code == 422
```

**چه چیزهایی را تست کنیم؟**

| نوع | مثال در پروژه |
|---|---|
| مسیر موفق (happy path) | پیش‌بینی تکی و دسته‌ای |
| ورودی نامعتبر | فیلد جاافتاده، عدد خارج از محدوده، اتاق‌خواب بیشتر از اتاق |
| حالت‌های مرزی | batch خالی، batch بیشتر از ۱۰۰ |
| خرابی | نبودن فایل مدل → 503 |

یک قاعده‌ی خوب: **برای هر قانون اعتبارسنجی، حداقل یک تست بنویسید.**

## اجرا
```bash
pytest
```
خروجی:
```text
tests/test_api.py ...........        [ 84%]
tests/test_schemas.py ..             [100%]
======== 13 passed in 0.2s ========
```

دستورهای مفید:
```bash
pytest -k batch          # فقط تست‌هایی که اسمشان batch دارد
pytest -x                # با اولین شکست متوقف شو
pytest --lf              # فقط تست‌هایی که دفعه‌ی قبل شکست خوردند
```

## ✅ چک‌پوینت
- همه‌ی تست‌ها سبز هستند.
- عمداً یک باگ بسازید (مثلاً در `to_usd` به‌جای ۱۰۰۰۰۰ بنویسید ۱۰۰۰) و ببینید کدام تست قرمز می‌شود. بعد برگردانید.

## 🏋️ تمرین
1. `pytest-cov` نصب کنید و `pytest --cov=app` بزنید. پوشش کد (coverage) چند درصد است؟
2. یک تست برای `ml/train.py` بنویسید که تابع `evaluate` را روی داده‌ی کوچک چک کند.

## 📝 کامیت پیشنهادی
`test: add API and schema tests with fake model fixture`
