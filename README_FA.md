# ربات صبح‌بخیر تلگرام

این ربات هر روز ساعت ۷ صبح به وقت ایران به افرادی که `/start` زده‌اند پیام می‌دهد:

`سلام صبح بخیر،روز خوبی داشته باشی`

## فایل‌ها
- `bot.py`: کد اصلی ربات
- `requirements.txt`: کتابخانه موردنیاز
- `state.json`: فهرست افراد عضو و وضعیت ارسال
- `.github/workflows/morning.yml`: اجرای خودکار هر ۵ دقیقه با GitHub Actions

## راه‌اندازی ساده

1. در GitHub یک repository جدید بساز.
2. همه فایل‌های این پوشه را در ریشه repository آپلود کن؛ پوشه `.github/workflows` هم باید حفظ شود.
3. در repository برو به:
   `Settings → Secrets and variables → Actions → New repository secret`
4. نام Secret را دقیقاً `BOT_TOKEN` بگذار و توکنی را که BotFather داده در Value قرار بده.
5. در بخش `Settings → Actions → General`، قسمت Workflow permissions را روی
   `Read and write permissions` بگذار و Save کن.
6. از تب Actions، workflow با نام `Morning Greeting Bot` را یک بار دستی اجرا کن.
7. در تلگرام به ربات برو و `/start` بزن. هر شخصی که پیام می‌خواهد باید خودش هم `/start` بزند.

## دستورها
- `/start` عضویت
- `/stop` لغو عضویت
- `/help` راهنما

## نکته مهم
GitHub Actions زمان‌بندی را تضمین‌شده و دقیق تا ثانیه اجرا نمی‌کند؛ ممکن است پیام چند دقیقه دیرتر برسد. Workflow هر ۵ دقیقه اجرا می‌شود و زمان ایران را بررسی می‌کند. توکن ربات را در کد یا پیام عمومی قرار نده.
