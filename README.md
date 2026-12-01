# Clinic Management API

المرحلة الأولى من تدريب Quazelle. المسار المنفذ هو `POST /specialties`. عرض التخصصات وتعديلها وحذفها، وإدارة الأطباء والمرضى والمواعيد مؤجلة للمراحل التالية.

## الإعداد والتشغيل

يتطلب المشروع Python 3.10 أو أحدث. من داخل مجلد المستودع على Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app
```

ينشئ التطبيق جدول `specialties` داخل `data/clinic.sqlite3` عند التشغيل. يستخدم كل إدخال معاملة SQLite تُحفظ عند النجاح وتُلغى عند الفشل، ثم يُغلق الاتصال. يستبعد Git ملف القاعدة والبيئة الافتراضية.

## إنشاء تخصص

أرسل `POST http://127.0.0.1:8000/specialties` مع `Content-Type: application/json`.

```json
{
  "name": "  Demo Cardiology  ",
  "description": "Fictional training specialty."
}
```

مثال على رد `201 Created`:

```json
{
  "id": 1,
  "name": "Demo Cardiology",
  "description": "Fictional training specialty."
}
```

يولّد SQLite المعرّف. تُزال الفراغات من طرفي الاسم ويُرفض الاسم الفارغ. الأسماء قابلة للتكرار. اخترنا جعل `description` نصًا مطلوبًا في هذه المرحلة لأن ملف المتطلبات ترك إلزاميته مفتوحة. الوصف النصي الفارغ مقبول.

للبيانات غير الصالحة يرجع `422` ويحدد `detail` الحقل والسبب. مثال للاسم المكون من فراغات:

```json
{
  "detail": [
    {
      "loc": ["body", "name"],
      "msg": "Name must contain a non-whitespace character.",
      "type": "value_error"
    }
  ]
}
```

عند فشل SQLite أثناء حفظ الطلب يرجع `500` مع الرسالة العامة `Could not save the specialty.` داخل `detail`.

## الاختبار باستخدام Postman

1. شغّل التطبيق واستورد [مجموعة Postman](postman/clinic-management.postman_collection.json) عبر **Import**.
2. اضبط متغير المجموعة `base_url` على `http://127.0.0.1:8000` عند الحاجة، ثم شغّل مجلد **Specialties**.
3. توقع `201` مع معرّف صحيح واسم مقصوص للطلب الأول، و`422` للأسماء المفقودة والفارغة والأنواع غير الصالحة. تظهر نتائج التحقق في **Test Results**.

للتحقق من ثبات البيانات أرسل طلب الإنشاء من Postman وسجّل قيمة `id`. أوقف Uvicorn باستخدام Ctrl+C، ثم شغّله من جديد مع الاحتفاظ بملف القاعدة. افتح طرفية ثانية داخل المشروع واقرأ الجدول مباشرةً:

```powershell
.\.venv\Scripts\python.exe -m sqlite3 data/clinic.sqlite3 "SELECT id, name, description FROM specialties ORDER BY id;"
```

يتطلب أمر الفحص Python 3.12 أو أحدث. تأكد من ظهور المعرّف الذي سجلته مع الاسم والوصف. هذا فحص تخزين مباشر لأن مسارات القراءة مؤجلة. أرسل طلب الإنشاء مرة أخرى في Postman لتلاحظ أن SQLite يولّد معرّفًا جديدًا.
