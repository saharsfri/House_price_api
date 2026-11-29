# مرحله ۴: اعتبارسنجی ورودی با Pydantic

## 🎯 هدف
مشخص کنیم API دقیقاً چه داده‌ای قبول می‌کند و چه چیزی برمی‌گرداند. فایل: [`app/schemas.py`](../app/schemas.py)

## چرا اعتبارسنجی مهم است؟
مدل ML هر عددی بدهید، یک عدد برمی‌گرداند؛ حتی اگر ورودی بی‌معنی باشد (مثلاً درآمد منفی یا خانه‌ای در وسط اقیانوس). **مدل اعتراض نمی‌کند، پس API باید اعتراض کند.** این یکی از مهم‌ترین تفاوت‌های پروژه‌ی آموزشی و حرفه‌ای است.

## قدم ۱: مدل ورودی

```python
from pydantic import BaseModel, Field

class HouseFeatures(BaseModel):
    med_inc: float = Field(..., gt=0, le=20, description="Median income (in $10,000s)")
    house_age: float = Field(..., ge=0, le=100)
    latitude: float = Field(..., ge=32.0, le=42.5)
    longitude: float = Field(..., ge=-124.5, le=-114.0)
    # ... بقیه‌ی فیلدها
```

- `...` یعنی فیلد **اجباری** است.
- `gt` / `ge` / `lt` / `le` = بزرگ‌تر / بزرگ‌تر مساوی / کوچک‌تر / کوچک‌تر مساوی
- `description` در `/docs` نمایش داده می‌شود.
- محدوده‌ها را از EDA مرحله‌ی ۲ درآوردیم: عرض و طول جغرافیایی باید در کالیفرنیا باشد، چون مدل فقط آن‌جا را دیده.

## قدم ۲: اعتبارسنجی بین فیلدها

بعضی قوانین به چند فیلد با هم مربوط‌اند. مثلاً تعداد اتاق‌خواب نمی‌تواند بیشتر از کل اتاق‌ها باشد:

```python
from pydantic import model_validator

@model_validator(mode="after")
def bedrooms_not_more_than_rooms(self):
    if self.ave_bedrms > self.ave_rooms:
        raise ValueError("ave_bedrms cannot be greater than ave_rooms")
    return self
```

## قدم ۳: نام‌گذاری API در برابر نام ستون‌های مدل
مدل با نام‌هایی مثل `MedInc` آموزش دیده، ولی در API از سبک استاندارد `snake_case` (مثل `med_inc`) استفاده می‌کنیم. یک دیکشنری نگاشت داریم:

```python
FEATURE_MAP = {"med_inc": "MedInc", "house_age": "HouseAge", ...}

def to_model_row(self) -> dict[str, float]:
    return {FEATURE_MAP[k]: v for k, v in self.model_dump().items()}
```
این‌طوری **قرارداد API** از **جزئیات داخلی مدل** جدا می‌شود. اگر فردا مدل را عوض کنید، مصرف‌کنندگان API چیزی نمی‌فهمند.

## قدم ۴: مدل‌های خروجی

```python
class PredictionResponse(BaseModel):
    predicted_value: float
    predicted_price_usd: float
    model_version: str
```
با `response_model=PredictionResponse` در endpoint، FastAPI تضمین می‌کند خروجی همین شکل را دارد و در `/docs` هم نمایش می‌دهد.

برای درخواست دسته‌ای:
```python
class BatchPredictionRequest(BaseModel):
    houses: list[HouseFeatures] = Field(..., min_length=1)
```

## قدم ۵: مثال در مستندات
```python
model_config = ConfigDict(json_schema_extra={"examples": [EXAMPLE_HOUSE]})
```
با این کار در `/docs` یک نمونه‌ی آماده نمایش داده می‌شود و تست دستی خیلی راحت‌تر است.

## خطای 422 چه شکلی است؟
```json
{
  "detail": [{
    "type": "greater_than",
    "loc": ["body", "med_inc"],
    "msg": "Input should be greater than 0",
    "input": -1
  }]
}
```
`loc` دقیقاً می‌گوید کدام فیلد مشکل دارد. این را خودتان ننوشتید؛ Pydantic و FastAPI رایگان می‌دهند.

## ✅ چک‌پوینت
در Python shell:
```python
from app.schemas import HouseFeatures, EXAMPLE_HOUSE
HouseFeatures(**EXAMPLE_HOUSE).to_model_row()
HouseFeatures(**{**EXAMPLE_HOUSE, "latitude": 10})   # باید ValidationError بدهد
```

## 🏋️ تمرین
1. یک فیلد اختیاری `request_id: str | None = None` اضافه کنید و در پاسخ برگردانید.
2. قانونی بنویسید که `population / ave_occup` (تعداد تقریبی خانوار) حداقل ۱ باشد.

## 📝 کامیت پیشنهادی
`feat(api): add request/response schemas with validation`
