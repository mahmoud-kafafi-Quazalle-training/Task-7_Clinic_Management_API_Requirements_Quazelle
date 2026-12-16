# شرح نسخة الكود المبسطة

ابدأ من مثال الطبيب. اقرأ كل ملف لوحده، ثم تتبع طلب إضافة طبيب.
التعليقات داخل Python مكتوبة بإنجليزي بسيط فوق كل دالة.

## 1. database.py — كيف نجهز القاعدة؟

Base أساس كلاسات الجداول. engine يجهز الوصول إلى القاعدة.
SessionLocal مصنع جلسات؛ SessionLocal() تنشئ جلسة فعلية.
get_db تفتح جلسة للطلب، وترجع عن المعاملة عند الخطأ، وتغلق الجلسة في finally.

الجزء الخاص بـ enable_foreign_keys يفعل التحقق من العلاقات في SQLite.
اعتبره إعداداً للقاعدة الآن؛ ابدأ بفهم Base وengine وSessionLocal وget_db.

## 2. models/doctor.py — ما شكل جدول الطبيب؟

Doctor يرث من Base. __tablename__ اسم الجدول.
Mapped[str] تعني خاصية نصية مرتبطة بعمود.
mapped_column تحدد إعدادات العمود، مثل primary_key للمفتاح الأساسي.
specialty_id مفتاح أجنبي يشير إلى التخصص.
relationship تسمح بكتابة doctor.specialty للوصول إلى أوبجكت التخصص.

DoctorCreate في schemas شيء آخر: يفحص البيانات القادمة من المستخدم.

## 3. repositories/doctor.py — كيف نحفظ الطبيب؟

كل Repository أصبحت كلاساً مباشراً. أزلنا الكلاس العام Generic وTypeVar
والتغيير الديناميكي للخصائص. صار اسم الطبيب والحقول مكتوباً بشكل واضح.

```python
doctor = Doctor(
    full_name=full_name,
    email=email,
    phone=phone,
    specialty_id=specialty_id,
    years_of_experience=years_of_experience,
    is_available=is_available,
)

self.db.add(doctor)
self._commit()
self.db.refresh(doctor)
return doctor
```

اقرأها بالترتيب:
1. أنشئ أوبجكت Doctor باستخدام البيانات.
2. add تسجل الأوبجكت في Session.
3. _commit تستدعي commit لتثبيت الحفظ. إذا فشلت، تعمل rollback وتعيد رفع الخطأ.
4. refresh تعيد قراءة القيم من القاعدة، مثل id.
5. return تعيد الطبيب إلى الطبقة التي طلبته.

## 4. كيف نعدل الطبيب؟

```python
doctor = self.get_by_id(doctor_id)

if doctor is None:
    return None

doctor.full_name = full_name
doctor.email = email
```

نجلب الطبيب. إذا غير موجود نتوقف. إذا موجود، نغير كل خاصية باسمها
ثم نثبت التغيير باستخدام _commit. لم نعد نستخدم setattr أو قاموساً ديناميكياً.

## 5. كيف نقرأ قائمة الأطباء؟

```python
statement = select(Doctor)

if is_available is not None:
    statement = statement.where(Doctor.is_available == is_available)

statement = statement.order_by(Doctor.id)
statement = statement.limit(limit)
statement = statement.offset(offset)

results = self.db.scalars(statement)
return list(results)
```

كل سطر يعمل خطوة واحدة: اختيار، فلترة، ترتيب، حجم الصفحة، بداية الصفحة،
تنفيذ الاستعلام، ثم تحويل النتائج لقائمة. False فلتر صحيح؛ None تعني عدم وجود فلتر.

## 6. dependencies.py — من ينشئ الطبقات؟

```python
repository = DoctorRepository(db)
specialty_repository = SpecialtyRepository(db)
service = DoctorService(repository, specialty_repository)
controller = DoctorController(service)
return controller
```

كل متغير واضح: مستودع للأطباء، مستودع للتخصصات، خدمة تستخدمهما،
وController تستخدم الخدمة. الكل يستخدم Session الطلب نفسها.
Depends تطلب من FastAPI تجهيز هذه الأشياء قبل تنفيذ endpoint.

## 7. Routers وQuery Schemas

Router تحدد الرابط وطريقة الطلب، ثم تستدعي Controller.
query.py تجمع قيود limit وoffset والفلاتر بدلاً من تكرارها.
Annotated تحمل النوع ومصدر البيانات؛ Query تعني من الرابط، وPath من المسار،
وDepends تعني أن FastAPI تجهز القيمة من دالة أخرى.
أبقينا هذه الأجزاء لأنها جزء من ربط FastAPI والتحقق من البيانات.

## 8. Services

الـ Service تتحقق من قواعد العمل: هل التخصص موجود؟ هل الاسم فارغ؟
هل الموعد متعارض؟ ثم تطلب من Repository القراءة أو الحفظ.
لم ننقل قواعد العمل إلى Router أو نحذفها لتقصير الكود.

## 9. Alembic

upgrade تنشئ الجداول، وdowngrade تتراجع عن الإصدار.
التراجع عن أول migration يحذف الجداول؛ اختباراتنا تستخدم بيانات مؤقتة.
لا تغير migrations القديمة عند تعديل Model؛ أضف إصداراً جديداً بعد مراجعة الفرق.

## مسار طلب إضافة طبيب

1. DoctorCreate تفحص JSON.
2. Depends تجهز Session والطبقات.
3. Router تستدعي Controller.
4. Controller تمرر الحقول إلى Service.
5. Service تتحقق من قواعد العمل.
6. Repository تنشئ Doctor وتحفظه.
7. DoctorResponse تحدد شكل الرد.
8. get_db تغلق Session.

التبسيط زاد بعض الأسطر وكرر خطوات صغيرة بين المستودعات عمداً، حتى ترى
العمليات مباشرة بدلاً من الانتقال بين طبقات عامة واستخدام أسماء ديناميكية.
