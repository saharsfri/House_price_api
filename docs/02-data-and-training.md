# مرحله ۲: داده و آموزش مدل

## 🎯 هدف
داده را بشناسیم، چند مدل را مقایسه کنیم، بهترین را همراه با اطلاعاتش (metadata) ذخیره کنیم.

## قدم ۱: شناخت داده (EDA)

قبل از هر مدلی، داده را نگاه کنید. در یک Python shell یا Jupyter:

```python
from sklearn.datasets import fetch_california_housing

data = fetch_california_housing(as_frame=True)
df = data.frame
print(df.shape)          # (20640, 9)
print(df.head())
print(df.describe().T)
print(df.isna().sum())   # مقدار گمشده نداریم
print(df.corr()["MedHouseVal"].sort_values())
```

| ستون | معنی |
|---|---|
| `MedInc` | میانه‌ی درآمد منطقه (واحد: ۱۰ هزار دلار) |
| `HouseAge` | میانه‌ی عمر خانه‌ها |
| `AveRooms` / `AveBedrms` | میانگین اتاق / اتاق‌خواب در هر خانوار |
| `Population` | جمعیت منطقه |
| `AveOccup` | میانگین تعداد افراد هر خانوار |
| `Latitude` / `Longitude` | موقعیت جغرافیایی |
| `MedHouseVal` | **هدف**: میانه‌ی قیمت خانه (واحد: ۱۰۰ هزار دلار) |

**چیزهایی که باید ببینید:**
- `MedInc` بیشترین همبستگی را با قیمت دارد (منطقی است).
- بعضی ستون‌ها مقادیر پرت (outlier) شدید دارند، مثلاً `AveOccup` تا بالای ۱۰۰۰. این را بعداً در اعتبارسنجی API در نظر می‌گیریم.
- سقف قیمت‌ها حدود 5.0 است؛ یعنی داده در ۵۰۰ هزار دلار «بریده شده».

## قدم ۲: تقسیم داده به train و test

```python
from sklearn.model_selection import train_test_split
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
```

> ⚠️ **قانون طلایی:** مدل هیچ‌وقت نباید داده‌ی test را در زمان آموزش ببیند. وگرنه نمره‌اش دروغ است.
>
> `random_state=42` باعث می‌شود هر بار همان تقسیم را بگیریم (تکرارپذیری).

## قدم ۳: Baseline و مقایسه

یک مهندس ML حرفه‌ای همیشه با یک **مدل ساده (baseline)** شروع می‌کند تا بداند مدل پیچیده واقعاً ارزشش را دارد یا نه. ما دو مدل را مقایسه می‌کنیم:

1. **Linear Regression** (همراه با StandardScaler) → baseline
2. **HistGradientBoostingRegressor** → مدل قوی‌تر مبتنی بر درخت

هر دو را داخل `Pipeline` می‌گذاریم:
```python
Pipeline([("scaler", StandardScaler()), ("model", LinearRegression())])
```

**چرا Pipeline؟** چون پیش‌پردازش (مثلاً scale کردن) و مدل با هم ذخیره می‌شوند. در API فقط داده‌ی خام می‌دهیم و Pipeline خودش بقیه را انجام می‌دهد. این جلوی یک باگ خیلی رایج را می‌گیرد: «در آموزش scale کردیم ولی در production یادمان رفت».

## قدم ۴: معیارهای ارزیابی

| معیار | معنی | بهتر است |
|---|---|---|
| MAE | میانگین قدر مطلق خطا | کمتر |
| RMSE | ریشه‌ی میانگین مربع خطا (به خطاهای بزرگ حساس‌تر) | کمتر |
| R² | چه نسبتی از تغییرات داده توضیح داده شده | نزدیک‌تر به ۱ |

نتیجه‌ای که تقریباً باید بگیرید:

| مدل | MAE | RMSE | R² |
|---|---|---|---|
| linear_regression | 0.53 | 0.75 | 0.58 |
| hist_gradient_boosting | **0.30** | **0.45** | **0.84** |

یعنی مدل بوستینگ به‌طور میانگین حدود ۳۰ هزار دلار خطا دارد، در حالی که baseline حدود ۵۳ هزار دلار.

## قدم ۵: ذخیره‌ی مدل و metadata

فایل کامل: [`ml/train.py`](../ml/train.py). دو خروجی دارد:

- `models/model.joblib` → خود Pipeline آموزش‌دیده
- `models/metadata.json` → اطلاعات مدل:

```json
{
  "model_version": "1.0.0",
  "algorithm": "hist_gradient_boosting",
  "trained_at": "...",
  "sklearn_version": "1.x",
  "features": ["MedInc", "HouseAge", "..."],
  "metrics": {"mae": 0.30, "rmse": 0.45, "r2": 0.84}
}
```

**چرا metadata مهم است؟**
- `features`: ترتیب ستون‌ها را در API دقیقاً مثل زمان آموزش می‌سازیم.
- `sklearn_version`: مدلی که با یک نسخه‌ی scikit-learn ذخیره شده، ممکن است با نسخه‌ی دیگر درست باز نشود. API در این حالت هشدار می‌دهد.
- `metrics` و `trained_at`: هر کس از API بپرسد «این مدل چقدر خوب است و کی ساخته شده؟» جواب دارد.

اجرا:
```bash
python -m ml.train
```

> 💡 `python -m ml.train` (به‌جای `python ml/train.py`) اسکریپت را به‌عنوان ماژول اجرا می‌کند؛ این‌طوری importها از ریشه‌ی پروژه درست کار می‌کنند.

## ✅ چک‌پوینت
- پوشه‌ی `models/` شامل `model.joblib` و `metadata.json` است.
- در لاگ، MAE مدل بهتر از baseline است.

## 🏋️ تمرین
1. `RandomForestRegressor` را هم به `build_candidates` اضافه کنید و مقایسه کنید.
2. به‌جای یک بار تقسیم، از `cross_val_score` با ۵ fold استفاده کنید.
3. یک ویژگی جدید بسازید، مثلاً `rooms_per_person = AveRooms / AveOccup`. بهتر شد؟ (یادتان باشد API هم باید عوض شود!)

## 📝 کامیت پیشنهادی
`feat(ml): add training script with baseline comparison`
