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

## 7. Query validation


قرأنا المثال في الريبو الذي أرسلته:
https://github.com/diaaatya/FastApi-tutorial-complete/blob/main/05%20-%20String%20Validation%20/main.py

المثال يكتب Query مباشرة في باراميترات الدالة. استخدمنا نفس الفكرة
مع القيود الرقمية التي يحتاجها مشروع العيادة، بدون نقل regex أو قيود غير مطلوبة.

## مثال الأطباء

```python
def get_doctors(
    controller: DoctorController = Depends(get_doctor_controller),
    limit: int = Query(10, ge=1, le=100),
    offset: int = Query(0, ge=0),
    is_available: bool | None = Query(None),
) -> list[Doctor]:
    return controller.get_all(limit, offset, is_available)
```

- limit عدد صحيح. قيمته الافتراضية 10، والمسموح من 1 إلى 100.
- offset عدد صحيح يبدأ من صفر، ولا يقبل السالب.
- is_available اختياري: true أو false. إذا لم ترسله تكون القيمة None.
- Depends توفر Controller؛ هذا الباراميتر لا يأتي من المستخدم.

مثال طلب:
`GET /doctors?limit=5&offset=0&is_available=true`

## مثال ID في المسار

```python
def get_doctor(
    doctor_id: int = Path(..., gt=0),
    controller: DoctorController = Depends(get_doctor_controller),
) -> Doctor:
    return controller.get_by_id(doctor_id)
```

Path تعني أن القيمة مأخوذة من المسار مثل /doctors/3.
... تعني أن القيمة مطلوبة. gt=0 تعني أكبر من صفر.

## ماذا حذفنا؟

حذفنا schemas/query.py وكلاسات PaginationQuery وDoctorQuery
وRelatedAppointmentQuery وAppointmentQuery.
لم نعد نحتاج query.limit أو Annotated في الـ routers والـ dependencies.
النوع والافتراضي والشرط صاروا ظاهرين بجانب كل باراميتر.

طبقنا الأسلوب على قوائم التخصصات والأطباء والمرضى والمواعيد،
وعلى قوائم أطباء التخصص ومواعيد الطبيب والمريض.
أسماء الروابط والفلاتر وقيمها الافتراضية وحدودها بقيت كما كانت.

Field في Schemas الخاصة بـ JSON بقي فقط عند الحاجة، مثل ID موجب
وسنوات خبرة غير سالبة. Query تخص الرابط، وField تخص حقول Pydantic.

هذه تغييرات محلية للمراجعة. لم تُرفع على GitHub.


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

## 10. خريطة ملفات النسخة الفعلية

- `app/main.py`: ينشئ تطبيق FastAPI، يربط Routers ومعالجات الأخطاء، ويعرض معلومات الخدمة.
- `app/database.py`: يعرّف `Base` و`engine` و`SessionLocal` و`get_db` وإعداد SQLite.
- `app/dependencies.py`: ينشئ Repository ثم Service ثم Controller، ويمرر Session الطلب بينها.
- `app/models/`: تعريف الجداول والعلاقات باستخدام SQLAlchemy.
- `app/schemas/`: شكل JSON الذي يقبله API أو يعيده، باستخدام Pydantic.
- `app/routers/`: تعريف المسارات وقراءة Query وPath وطلب Controller.
- `app/controllers/`: تمرير طلب Router إلى Service وإرجاع النتيجة.
- `app/services/`: التحقق من قواعد المجال مثل وجود الطبيب ومنع تعارض الموعد.
- `app/repositories/`: أوامر SQLAlchemy للقراءة والإنشاء والتعديل والحذف.
- `app/handlers/` و`app/exceptions.py`: تحويل أخطاء المجال وقاعدة البيانات إلى ردود HTTP مفهومة.
- `app/constants/appointment_status.py`: القيم المسموحة لحالة الموعد.
- `migrations/` و`alembic.ini`: إعداد Alembic وسجل تغييرات بنية الجداول.
- `examples/relationship_demo.py`: مثال تعليمي مستقل للعلاقات، وليس ميزة إضافية مستخدمة بطلب العيادة.
- `tests/`: اختبارات API وقاعدة البيانات والترحيلات.
- `requirements.txt` و`requirements-dev.txt`: المكتبات المطلوبة للتشغيل والتطوير.

## 11. كيف تتصل الطبقات؟

Router تعرف HTTP فقط: المسار، نوع الطلب، التحقق من المدخلات، ورمز الحالة.
Controller تستقبل القيم وتستدعي Service. Service تطبق قاعدة العمل، ثم تطلب من Repository الوصول إلى البيانات. Repository تنفذ `select` أو `add` أو `commit` على Session وتعيد Model أو قائمة Models. Schema تحول النتيجة إلى JSON.

هذا الفصل يسهل قراءة كل مسؤولية وحدها. لا تكتب استعلام قاعدة البيانات داخل Router، ولا تجعل Pydantic Schema بديلاً عن ORM Model.

## 12. Model مقابل Schema مقابل كلاس عادي

- **Model** مثل `Doctor`: كلاس ORM يرث من `Base` ويمثل جدولاً وصفوفاً. `doctor.id` قيمة محفوظة في قاعدة البيانات.
- **Schema** مثل `DoctorCreate` أو `DoctorResponse`: كلاس Pydantic يصف بيانات الطلب أو الرد. لا ينشئ جدولاً.
- **الكلاس العادي** مثل `DoctorService` أو `DoctorController`: يجمع سلوكاً في Python. لا يمثل جدولاً ولا JSON بذاته.

عند `POST /doctors`، يفحص `DoctorCreate` حقول JSON، ثم Service تتحقق من وجود التخصص، ثم Repository تنشئ `Doctor` وتحفظه، وأخيراً FastAPI يخرج الحقول المحددة في `DoctorResponse`.

## 13. مصطلحات SQLAlchemy في هذا المشروع

- `DeclarativeBase`: أساس مشترك يعرفه ORM لكي يجمع تعريفات الجداول. `Base` يرث منه.
- `Mapped[T]`: يعلن أن الخاصية مرتبطة بعمود أو علاقة، ونوعها `T`.
- `mapped_column(...)`: يحدد تفاصيل العمود مثل المفتاح الأساسي أو `ForeignKey` أو كونه فريداً.
- `Base.metadata`: سجل أوصاف الجداول؛ يستخدمه `create_all` والاختبارات وأدوات الترحيل لمقارنة البنية.
- `ForeignKey`: يربط عموداً بمفتاح أساسي في جدول آخر، وتطبّق SQLite الفحص بعد تشغيل `PRAGMA foreign_keys`.
- `relationship` و`back_populates`: يربطان الكائنات في Python في الاتجاهين. مثل `doctor.specialty` و`specialty.doctors`.
- `select(Model)`: يبني عبارة قراءة ORM. `where(...)` يضيف شرطاً. `scalars(...)` يستخرج كل Model من نتائج الاستعلام.
- `Session.add`: يضع الكائن ضمن التغييرات التي ستُرسل إلى قاعدة البيانات.
- `commit`: يثبت المعاملة. `refresh`: يعيد قراءة صف محفوظ، مثل رقم `id` الذي أنشأته قاعدة البيانات.
- `rollback`: يلغي التغييرات غير المثبتة بعد فشل المعاملة.

## 14. أنواع العلاقات

العلاقة الفعلية بين `Specialty` و`Doctor` هي واحد إلى متعدد: التخصص لديه عدة أطباء، وكل طبيب يشير إلى تخصص واحد بمفتاح `specialty_id`. وبين `Doctor` و`Appointment` وبين `Patient` و`Appointment` هي أيضاً واحد إلى متعدد: لكل موعد طبيب ومريض، ويمكن لكل طبيب أو مريض أن يملك مواعيد كثيرة.

واحد إلى واحد يمثّل غالباً بمفتاح أجنبي فريد. متعدد إلى متعدد يحتاج عادة جدول ربط يحمل مفتاحي الطرفين. مثال `relationship_demo.py` يوضح بنية تدريبية منفصلة؛ لا يعني أن العيادة تستخدم كل أنواع العلاقات.

## 15. الطلب مقابل Session

`Depends` تعني أن FastAPI يستدعي دالة dependency ويضع نتيجتها في باراميتر endpoint. `get_db` ينشئ Session واحدة للطلب ويستخدم `yield` لتسليمها إلى الكود. بعد انتهاء الطلب يدخل التنفيذ إلى `finally` فيغلقها. إذا ظهر استثناء، ينفذ `except` الخاص بـ`get_db` عملية `rollback` ثم يعيد رفع الخطأ كي يعالجه handler المناسب. `finally` يعمل سواء نجح الطلب أو فشل.

`SessionLocal` هو `sessionmaker`، أي مصنع Sessions. لا تشارك Session نفسها بين طلبات متزامنة؛ كل طلب يحصل على Session مستقلة.

## 16. Alembic وcreate_all

`Base.metadata.create_all(engine)` ينشئ الجداول الناقصة، وهو مفيد للتجربة أو قاعدة الاختبار، لكنه لا يسجل تاريخ تغيير schema ولا يغير جدولاً موجوداً عند تعديل Model. التطبيق يعتمد migrations.

`migrations/env.py` يربط Alembic بـmetadata والنموذج والإعداد. ملف `0001_clinic.py` يصف إنشاء الجداول وحذفها. `revision --autogenerate` يقترح migration من الفرق بين Models وقاعدة البيانات؛ يجب مراجعة الملف المقترح. `upgrade` يطبق التغيير، و`downgrade` يعكسه. لا تستخدم downgrade على قاعدة بيانات المستخدم للتجربة؛ الاختبارات تنشئ قاعدة مؤقتة.

## 17. تتبع POST /doctors خطوة بخطوة

مثال جسم الطلب:

```json
{"full_name":"Maya Haddad","email":"maya@example.com","phone":"0599000000","specialty_id":1,"years_of_experience":5,"is_available":true}
```

1. يطابق FastAPI الرابط `POST /doctors` في `app/routers/doctors.py`.
2. يحول JSON إلى `DoctorCreate` ويفحص الأنواع والقيود المعرفة في Schema.
3. `Depends(get_doctor_controller)` يستدعي `app/dependencies.py`؛ و`Depends(get_db)` يوفر Session للطلب.
4. Router تنفذ `controller.create(request)` دون استعلام SQL.
5. Controller تستدعي `DoctorService.create`.
6. Service تتحقق من الحقول ومن أن `specialty_id` يشير إلى تخصص موجود.
7. Repository تبني كائن `Doctor`، ثم `db.add` و`commit` و`refresh`، وتعيده.
8. Router تعيده مع status `201 Created`، و`DoctorResponse` تحدد JSON النهائي.
9. بعد اكتمال الطلب، `get_db` تغلق Session.

إذا كان التخصص غير موجود، ترفع Service خطأ `InvalidInputError`، ويحول handler الخطأ إلى رد مناسب بدلاً من حفظ سجل غير صالح.

## 18. تتبع إنشاء موعد

1. يرسل العميل JSON إلى `POST /appointments`؛ `AppointmentCreate` تفحص الحقول والتاريخ والوقت وIDs.
2. `get_appointment_controller` ينشئ Repository الموعد ومستودعي الطبيب والمريض، ويعطيها Session واحدة.
3. Controller تستدعي `AppointmentService.create`.
4. Service تتأكد من وجود الطبيب والمريض، ثم تفحص أن الطبيب متاح وأن الفترة لا تتعارض مع موعد قائم.
5. Repository تنشئ `Appointment` وتثبت الصف. عند خطأ قاعدة البيانات تنفذ rollback وتعيد الخطأ.
6. `AppointmentResponse` يحدد شكل JSON الذي يرجع مع `201 Created`.

الموعد يرتبط بطبيب ومريض عبر Foreign Keys. كشف التعارض قاعدة عمل في Service/Repository، أما فحص المرجع عند الحفظ فتحميه أيضاً قيود قاعدة البيانات.

## 19. تشغيل وفحص مبسط

فعّل `.venv` المختار في VS Code. ثبّت `requirements-dev.txt` مرة واحدة. شغّل التطبيق بواسطة `run-clinic.ps1` أو `python -m uvicorn app.main:app --reload` من جذر المشروع. افتح `/docs` لتجربة API.

قاعدة البيانات الحالية هي `data/clinic-sqlalchemy.sqlite3` ويحددها `app/database.py` مباشرة. شغّل `python -m unittest discover -s tests -v` للاختبارات، و`python -m alembic upgrade head` لإنشاء الجداول. هذه النسخة المبسطة لا تقرأ متغير `DATABASE_URL`. لا تشغّل downgrade على بياناتك الفعلية.

## المصادر وحدود مراجعة الفيديو

- SQLAlchemy ORM Quick Start: https://docs.sqlalchemy.org/en/20/orm/quickstart.html
- SQLAlchemy Declarative Mapping: https://docs.sqlalchemy.org/en/20/orm/declarative_mapping.html
- SQLAlchemy Basic Relationships: https://docs.sqlalchemy.org/en/20/orm/basic_relationships.html
- SQLAlchemy Session Basics: https://docs.sqlalchemy.org/en/20/orm/session_basics.html
- Alembic Tutorial: https://alembic.sqlalchemy.org/en/latest/tutorial.html
- مثال Query المرسل: https://github.com/diaaatya/FastApi-tutorial-complete/blob/main/05%20-%20String%20Validation%20/main.py
- الفيديو المرسل: https://youtu.be/YkXSwofgdcs (تعذرت قراءة صفحة الفيديو أو نصه في بيئة العمل؛ لم أنسب إليه شرحاً محدداً.)
