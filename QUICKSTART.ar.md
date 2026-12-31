# هيولى (Hayula AI Lab) — دليل البدء السريع

> **المادة تأخذ شكلها** · ذكاء اصطناعي محلي وسيادي · English: [QUICKSTART.md](QUICKSTART.md)

شغّل الذكاء الاصطناعي المحلي ووكلاء البرمجة على جهازك في دقائق — حتى لو كانت أول مرة لك.

---

## 1. ماك (macOS) أو لينكس (Linux)

افتح **الطرفية (Terminal)** والصق الأمر التالي:

```bash
curl -fsSL https://raw.githubusercontent.com/yahyasaqban-lab/hayula-stack/main/install.sh | bash
```

سيقوم السكربت تلقائياً بـ:
- تثبيت **Uta** و **Hayula Agents** و **`hayula-stack`**
- فحص الرام والمعالج وتثبيت/تحميل **أفضل نموذج محلي مناسب لجهازك**
- ربط أدوات البرمجة (27 أداة) بين Uta و Hayula تلقائياً
- تشغيل جميع الخدمات (`:8765`، `:8650`، `:5050`) وطباعة رابط لوحة التحكم مع رمز الدخول
- فتح القائمة التفاعلية (`hayula-stack`)

---

## 2. ويندوز (Windows)

افتح **PowerShell** والصق الأمر التالي:

```powershell
irm https://raw.githubusercontent.com/yahyasaqban-lab/hayula-stack/main/install.ps1 | iex
```

يتم تثبيت Python 3.13 و Ollama تلقائياً عبر `winget` إن لم يكونا موجودين.

---

## 3. أندرويد (Termux)

1. ثبّت تطبيق **Termux** (من F-Droid أو GitHub Releases — وتجنّب نسخة متجر Play القديمة).
2. افتح Termux والصق:
   ```bash
   curl -fsSL https://raw.githubusercontent.com/yahyasaqban-lab/hayula-stack/main/install.sh | bash
   ```
3. انسخ رابط `http://127.0.0.1:5050/#token=...` الذي سيظهر وافتحه في متصفح الهاتف لفتح **لوحة تحكم Hayula**.
4. لأسرع أداء محلي على أندرويد، ثبّت تطبيق **Local AI Studio** (`.apk`)، حمّل نموذج **`Qwen2.5-1.5B-Instruct Q4_K_M`**، شغّل **Provider Server (`:8080`)**، ثم في Termux اكتب:
   ```bash
   hayula-stack up --base-url http://localhost:8080/v1
   ```

---

## 4. آيفون وآيباد (iOS)

نظام iOS لا يسمح بتشغيل خدمات Python بالخلفية مثل Termux. أفضل إعداد هو:

1. **النماذج المحلية على الآيفون/الآيباد:** ثبّت تطبيق **[Local AI Studio](https://github.com/yahyasaqban-lab/local-ai-studio)** (`apple/` — يعمل بمعالج رسوميات Apple Metal).
2. **تشغيل الوكلاء على الكمبيوتر أو هاتف أندرويد:** ثبّت `hayula-stack` من القسم 1 أو 2 أو 3 على جهاز متصل بنفس شبكة Wi-Fi.
3. **الاتصال من الآيفون:**
   - شغّل لوحة تحكم Hayula بعنوان الشبكة المحلية: `hayula dashboard --host 192.168.1.25`
   - الصق رابط `http://192.168.1.25:5050/#token=...` داخل **Local AI Studio → Agents Hub**
   - أو تحكم بوكلائك من أي مكان عبر **بوت تلجرام** (القسم 5 أدناه).

---

## 5. إضافة رمز بوت تلجرام (أو مفاتيح API السحابية)

1. راسل **`@BotFather`** في تلجرام → أرسل `/newbot` → انسخ التوكن.
2. في الطرفية اكتب:
   ```bash
   hayula-stack
   ```
3. اختر **`7) 🔑 Bot Tokens & API Keys`** والصق التوكن (يُحفظ بشكل مخفي وآمن في `~/.uta/secrets.env` بصلاحية `0600`).

---

## الأوامر المهمة

| الأمر | الوظيفة |
| :--- | :--- |
| `hayula-stack` | فتح القائمة التفاعلية |
| `hayula-stack doctor` | فحص الجهاز والأدوات والخدمات الشغالة |
| `hayula-stack recommend` | عرض أفضل النماذج المحلية المناسبة لجهازك |
| `hayula-stack status` | حالة الخدمات ورابط لوحة التحكم |
| `hayula-stack stop` | إيقاف جميع الخدمات الخلفية |
