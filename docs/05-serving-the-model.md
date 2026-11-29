# مرحله ۵: سرو کردن مدل با FastAPI

## 🎯 هدف
مدل را **یک بار** هنگام شروع سرور بارگذاری کنیم و endpointهای پیش‌بینی را به شکلی تمیز و قابل تست بسازیم.

فایل‌های این مرحله:
```text
app/
├── config.py          # تنظیمات
├── model_service.py   # بارگذاری مدل و پیش‌بینی
├── dependencies.py    # تزریق وابستگی
├── routers/
│   ├── health.py
│   └── predict.py
└── main.py            # ساخت اپلیکیشن
```

## قدم ۱: تنظیمات با pydantic-settings — [`app/config.py`](../app/config.py)

```python
class Settings(BaseSettings):
    model_path: Path = Path("models/model.joblib")
    log_level: str = "INFO"
    max_batch_size: int = 100

    model_config = SettingsConfigDict(env_prefix="APP_", env_file=".env")
```
هر فیلد را می‌توان با متغیر محیطی عوض کرد، بدون دست زدن به کد:
```bash
APP_LOG_LEVEL=DEBUG uvicorn app.main:app
```
> 💡 این اصل «**تنظیمات بیرون از کد**» است (از اصول 12-Factor App). در داکر و سرور واقعی خیلی به کار می‌آید.

## قدم ۲: سرویس مدل — [`app/model_service.py`](../app/model_service.py)

یک کلاس که فقط یک مسئولیت دارد: مدل را بخواند و پیش‌بینی کند.

```python
class ModelService:
    def load(self): ...                    # خواندن model.joblib و metadata.json
    def predict(self, rows) -> list[float]: ...
```
نکته‌ی مهم داخل `predict`:
```python
frame = pd.DataFrame(rows, columns=self.metadata["features"])
```
ستون‌ها **دقیقاً به ترتیب زمان آموزش** چیده می‌شوند. ترتیب اشتباه ستون‌ها یکی از بی‌صداترین و خطرناک‌ترین باگ‌های ML در production است: هیچ خطایی نمی‌دهد، فقط پیش‌بینی‌ها غلط می‌شوند.

## قدم ۳: بارگذاری مدل با lifespan — [`app/main.py`](../app/main.py)

❌ اشتباه رایج: بارگذاری مدل داخل endpoint. یعنی با هر درخواست، فایل مدل از دیسک خوانده می‌شود. خیلی کند!

✅ درست: یک بار هنگام شروع:
```python
@asynccontextmanager
async def lifespan(app: FastAPI):
    service = ModelService(settings.model_path, settings.metadata_path)
    service.load()
    app.state.model_service = service
    yield              # ← اینجا سرور درخواست‌ها را جواب می‌دهد
    # کدهای بعد از yield هنگام خاموش شدن اجرا می‌شوند
```

اگر فایل مدل وجود نداشته باشد، سرور **کرش نمی‌کند**؛ بالا می‌آید ولی `/health` می‌گوید `degraded` و `/predict` کد 503 برمی‌گرداند. این رفتار برای مانیتورینگ خیلی بهتر از کرش کردن است.

## قدم ۴: Dependency Injection — [`app/dependencies.py`](../app/dependencies.py)

```python
def get_model_service(request: Request) -> ModelService:
    service = getattr(request.app.state, "model_service", None)
    if service is None or not service.is_loaded:
        raise HTTPException(status_code=503, detail="Model is not available")
    return service
```
و در endpoint:
```python
ServiceDep = Annotated[ModelService, Depends(get_model_service)]

@router.post("/predict", response_model=PredictionResponse)
def predict(house: HouseFeatures, service: ServiceDep):
    [value] = service.predict([house.to_model_row()])
    ...
```

**چرا Depends؟**
- endpoint نمی‌داند مدل از کجا می‌آید؛ فقط آن را «می‌خواهد».
- منطق «مدل آماده است؟» یک جا نوشته می‌شود، نه در همه‌ی endpointها.
- در تست‌ها راحت می‌شود یک مدل جعلی جایگزین کرد.

## قدم ۵: Routerها — [`app/routers/`](../app/routers/)
به‌جای اینکه همه‌ی endpointها در `main.py` باشند، دسته‌بندی‌شان می‌کنیم:
```python
router = APIRouter(tags=["prediction"])
# ...
app.include_router(predict.router)
```
`tags` در `/docs` گروه‌بندی ایجاد می‌کند.

## قدم ۶: Middleware برای لاگ و زمان پاسخ
```python
@app.middleware("http")
async def add_process_time(request, call_next):
    start = time.perf_counter()
    response = await call_next(request)
    response.headers["X-Process-Time-ms"] = f"{(time.perf_counter() - start) * 1000:.2f}"
    return response
```
هر درخواست لاگ می‌شود و زمان پاسخ در هدر برمی‌گردد. در دنیای واقعی، «مدل چقدر سریع جواب می‌دهد» به اندازه‌ی «چقدر دقیق است» مهم است.

## قدم ۷: الگوی Application Factory
```python
def create_app(settings: Settings | None = None) -> FastAPI: ...
app = create_app()
```
به‌جای یک `app` سراسری ثابت، تابعی داریم که اپ را می‌سازد. این کار تست‌نویسی را خیلی راحت می‌کند (مرحله‌ی بعد می‌بینید چرا).

## اجرا و تست دستی
```bash
python -m ml.train          # اگر قبلاً نکرده‌اید
uvicorn app.main:app --reload
```

با curl:
```bash
curl -X POST http://127.0.0.1:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"med_inc": 8.3252, "house_age": 41, "ave_rooms": 6.98, "ave_bedrms": 1.02,
       "population": 322, "ave_occup": 2.56, "latitude": 37.88, "longitude": -122.23}'
```
پاسخ (تقریبی):
```json
{"predicted_value": 4.13, "predicted_price_usd": 413122.15, "model_version": "1.0.0"}
```

با پایتون:
```python
import httpx
r = httpx.post("http://127.0.0.1:8000/predict", json={...})
print(r.json())
```

| Endpoint | متد | کار |
|---|---|---|
| `/` | GET | پیام خوش‌آمد |
| `/health` | GET | وضعیت سرویس و مدل |
| `/model/info` | GET | نسخه، الگوریتم، معیارها |
| `/predict` | POST | پیش‌بینی یک خانه |
| `/predict/batch` | POST | پیش‌بینی چند خانه (حداکثر ۱۰۰) |

## ✅ چک‌پوینت
- `/health` → `{"status": "ok", "model_loaded": true}`
- پوشه‌ی `models/` را موقتاً تغییر نام دهید و سرور را ری‌استارت کنید: `/health` باید `degraded` شود و `/predict` کد 503 بدهد.

## 🏋️ تمرین
1. یک endpoint `POST /model/reload` بسازید که مدل را بدون ری‌استارت سرور دوباره بارگذاری کند.
2. تعداد کل پیش‌بینی‌ها را بشمارید و در `/model/info` نمایش دهید.

## 📝 کامیت پیشنهادی
`feat(api): serve model with lifespan, routers and dependency injection`
