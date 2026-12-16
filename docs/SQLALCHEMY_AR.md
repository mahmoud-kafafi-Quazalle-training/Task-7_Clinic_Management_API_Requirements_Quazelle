# فهم SQLAlchemy من مشروع العيادة

هذا الدليل يربط مواضيع التاسك بالكود الموجود في هذه النسخة. أمثلة الكود توضح التنفيذ، لكن التشغيل الفعلي لم يُتحقق منه بسبب تعذر تنزيل المكتبات عبر الشبكة.

## 1. ما الذي تغير؟

كان المشروع يستخدم sqlite3: تفتح اتصالاً، تكتب INSERT أو SELECT، ثم تحول الصف إلى أوبجكت بنفسك.
أصبح يستخدم SQLAlchemy ORM: تعرف كلاساً مرتبطاً بالجدول، وتطلب من Session حفظ الأوبجكت أو استرجاعه.

SQLite ما زالت قاعدة البيانات الافتراضية. SQLAlchemy مكتبة للتعامل معها، وFastAPI يستقبل طلبات HTTP.
ORM لا يلغي SQL؛ يولد SQL من العمليات التي نكتبها ببايثون.

المصدر: https://docs.sqlalchemy.org/en/20/orm/quickstart.html

## 2. Model مقابل Schema

في app/models/doctor.py، كلاس Doctor يحدد جدول الأطباء وعلاقاته.
في app/schemas/doctor.py، كلاس DoctorCreate يتحقق من JSON القادم، وDoctorResponse يحدد شكل الرد.
Pydantic Schema لا ينشئ جدولاً. SQLAlchemy Model يصف الجدول، وتطبيق migration ينشئه.

## 3. مصطلحات تعريف الموديل

| المصطلح | معناه | أين طبقناه؟ |
|---|---|---|
| DeclarativeBase | أساس ترث منه الموديلات ويجمع تعريفاتها | Base في app/database.py |
| Model | كلاس مربوط بجدول | Doctor وPatient وغيرهما |
| __tablename__ | اسم الجدول الفعلي | doctors |
| Mapped[int] | خاصية مربوطة بقاعدة البيانات ونوعها في بايثون int | Doctor.id |
| mapped_column | تخصيص العمود وقيوده | primary_key وForeignKey |
| Primary Key | يميز كل سجل | id |
| Foreign Key | يربط سجلاً بسجل في جدول آخر | Doctor.specialty_id |
| nullable | السماح بقيمة NULL | Mapped[str] هنا يستنتج عموداً غير قابل لـ NULL |
| metadata | مجموعة تعريفات الجداول التابعة لـ Base | Base.metadata |
| CheckConstraint | شرط تفرضه قاعدة البيانات | سنوات الخبرة لا تقل عن صفر |
| UniqueConstraint | يمنع تكرار مجموعة قيم | الطبيب/التاريخ/الوقت |
| sqlite_autoincrement | يمنع إعادة استخدام IDs السابقة في SQLite | __table_args__ |

اقرأ السطر التالي كجملة:

```python
specialty_id: Mapped[int] = mapped_column(
    ForeignKey("specialties.id", ondelete="RESTRICT")
)
```

لكل طبيب specialty_id رقمي يشير إلى id موجود في specialties. قاعدة البيانات تمنع حذف التخصص طالما يوجد طبيب يشير إليه.

المصدر: https://docs.sqlalchemy.org/en/20/orm/quickstart.html

## 4. Engine وcreate_engine

في app/database.py، build_engine تستدعي create_engine.

Engine يدير الوصول إلى قاعدة البيانات والاتصالات. ليس Session وليس جدولاً.
DATABASE_URL يحدد نوع قاعدة البيانات ومكانها. sqlite:/// يشير إلى ملف SQLite.
إنشاء Engine لا يعني فتح اتصال فوري؛ يبدأ الاتصال عند الحاجة.

check_same_thread=False يسمح باستخدام اتصال SQLite عبر خيوط مختلفة؛ لا يجعل Session آمنة للمشاركة المتزامنة.
event.listens_for يضيف حدثاً ينفذ عند فتح اتصال SQLite لتفعيل foreign_keys عليه.

المصدر: https://docs.sqlalchemy.org/en/20/tutorial/engine.html

## 5. Session وsessionmaker

SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)

sessionmaker مصنع للجلسات؛ SessionLocal اسم اخترناه للمصنع، وليس كلمة محجوزة.
bind يربط المصنع بالـ Engine.
SessionLocal() ينشئ جلسة فعلية.
expire_on_commit=False يبقي قيم الأوبجكت محملة بعد commit؛ ليس بديلاً عن refresh عند الحاجة.

الـ Session تتتبع الأوبجكتات وتنسق عمليات القراءة والكتابة والمعاملات.
نستخدم Session لكل طلب، ولا نخزنها عالمياً أو نشاركها بين الطلبات.

المصدر: https://docs.sqlalchemy.org/en/20/orm/session_basics.html

## 6. عمليات CRUD الفعلية

افتح app/repositories/specialty.py وapp/repositories/base.py:

```python
specialty = Specialty(name=name, description=description)
self.db.add(specialty)
self.db.commit()
self.db.refresh(specialty)
```

| العملية | معناها |
|---|---|
| add | إدخال الأوبجكت في تتبع الجلسة تمهيداً للحفظ |
| commit | يرسل التغييرات المعلقة ويثبت المعاملة |
| refresh | يعيد قراءة قيم الأوبجكت من قاعدة البيانات |
| rollback | يتراجع عن المعاملة غير المثبتة، ويعيد الجلسة لحالة قابلة للاستخدام بعد الفشل |
| close | يحرر موارد الجلسة والاتصال المستخدم |
| get(Model, id) | يجلب أوبجكت بالمفتاح الأساسي، وقد يستفيد من الأوبجكت المحمل في الجلسة |
| select(Model) | يبني استعلام اختيار |
| where | يضيف شرطاً |
| scalars | يعيد القيم الأولى للصفوف؛ عند اختيار Model تكون أوبجكتات |
| scalar | يعيد قيمة واحدة من أول صف، أو None |
| order_by | يحدد ترتيب النتائج |
| limit / offset | يحددان حجم الصفحة ومكان بدايتها |
| delete | يسجل الأوبجكت للحذف عند تنفيذ التغييرات |

مثال في DoctorRepository:

```python
statement = select(Doctor)
if is_available is not None:
    statement = statement.where(Doctor.is_available == is_available)
return self._list(statement, limit, offset)
```

لماذا is not None؟ لأن False فلتر صحيح: نريد الأطباء غير المتاحين. None وحدها تعني عدم طلب فلتر.
_list تضيف الترتيب والتقسيم بعد الفلترة.

_update تجلب الأوبجكت وتغير خصائصه باستخدام setattr، ثم تحفظه.
المعاملات في هذه النسخة تثبت داخل عمليات الكتابة في repositories، وليست معاملة واحدة تلقائية لكل طلب.

المصدر: https://docs.sqlalchemy.org/en/20/orm/session_basics.html

## 7. العلاقات

### One-to-Many في المشروع

Specialty.doctors قائمة أطباء، وDoctor.specialty تخصص واحد.
Doctor.appointments قائمة مواعيد، وAppointment.doctor طبيب واحد.
Patient.appointments قائمة مواعيد، وAppointment.patient مريض واحد.

```python
doctors: Mapped[list["Doctor"]] = relationship(back_populates="specialty")
```

relationship توفر التنقل بالأوبجكتات: doctor.specialty.name.
back_populates يربط الخاصيتين المتقابلتين بأسمائهما.
ForeignKey يحدد الارتباط على مستوى الجدول؛ relationship لا تنشئ ForeignKey وحدها.
passive_deletes="all" على علاقات الأب يترك منع حذف السجل المرتبط لقيود قاعدة البيانات.
في الطلب العادي، service تفحص الارتباط أيضاً لتعطي رسالة 409 واضحة.

### One-to-One وMany-to-Many

افتح examples/relationship_demo.py.
هذا مثال منفصل بقاعدة داخل الذاكرة وDemoBase مستقلة، ولا يضيف جداول غير مطلوبة إلى العيادة.

One-to-One: DemoDoctor.profile أوبجكت واحد، وDoctorProfile.doctor_id يحمل unique=True.
Many-to-Many: الطبيب له عدة عيادات والعيادة عدة أطباء. جدول doctor_clinics يربط الطرفين،
وsecondary يحدد الجدول الوسيط. المفتاح المركب يمنع تكرار الزوج نفسه.

في نطاق العيادة الفعلي، Appointment أيضاً كيان يربط طبيباً بمريض وله بيانات إضافية:
الوقت والسبب والحالة. لذلك أبقيناه ككيان واضح بعلاقتي One-to-Many.

المصدر: https://docs.sqlalchemy.org/en/20/orm/basic_relationships.html

## 8. Depends وDependency Injection

افتح app/database.py ثم app/dependencies.py ثم app/routers/doctors.py.

```python
def get_doctor_controller(
    db: Annotated[Session, Depends(get_db)]
) -> DoctorController:
    return DoctorController(
        DoctorService(DoctorRepository(db), SpecialtyRepository(db))
    )
```

Depends يطلب من FastAPI تجهيز الاعتماد.
Annotated يضيف معلومات الاعتماد إلى نوع الباراميتر.
get_db تنشئ Session، ثم yield تمررها للدوال التي تحتاجها.
with يغلق الجلسة عند الخروج، وفي مسار الخطأ نستخدم rollback ثم نعيد رفع الخطأ.

كل repositories التي تحتاجها سلسلة الطلب تستقبل db نفسها.
الـ Router يعتمد على Controller، والـ Controller على Service، والـ Service على Repositories،
وRepositories على Session. لم نضع SQL داخل الـ Router.

مثال POST /doctors:
1. Pydantic تتحقق من JSON.
2. FastAPI تحل Depends وتجهز Session والطبقات.
3. Controller يمرر الحقول.
4. Service تتحقق من الاسم ووجود التخصص.
5. Repository تنشئ Doctor وتحفظه.
6. Response Schema تعرض البيانات المطلوبة.
7. تُغلق Session عند انتهاء استخدام الاعتماد.

المصدر: https://fastapi.tiangolo.com/tutorial/dependencies/dependencies-with-yield/

## 9. إنشاء الجداول وAlembic

initialize_database في app/database.py مثال تعليمي لـ Base.metadata.create_all.
لا نستدعيه عند تشغيل التطبيق، لأن إنشاء الجداول وتعديلها هنا من مسؤولية Alembic.
create_all ينشئ الجداول المفقودة، ولا يطبق تعديلات الأعمدة على الجداول الموجودة.

alembic.ini يحدد مكان ملفات الترحيل.
migrations/env.py يربط Alembic بالـ Engine وBase.metadata.
target_metadata هو التعريف الذي يقارن به Alembic قاعدة البيانات عند autogenerate.
migrations/versions/0001_clinic.py يحتوي أول إصدار لإنشاء الجداول.

| المصطلح | معناه |
|---|---|
| Migration | ملف يصف تغييراً منظماً على بنية قاعدة البيانات |
| revision | معرف إصدار التغيير |
| down_revision | الإصدار السابق |
| upgrade | تعليمات تطبيق الإصدار |
| downgrade | تعليمات التراجع |
| head | أحدث إصدار في سلسلة الترحيلات |
| autogenerate | يولد مسودة بناءً على الفرق بين الجداول والموديلات |
| alembic_version | جدول يتتبع الإصدار المطبق |

التطبيق الأول: python -m alembic upgrade head.
بعد تغيير Model: تولد revision باستخدام --autogenerate، تراجع الملف، ثم تطبق upgrade.
التوليد التلقائي يحتاج مراجعة بشرية؛ إعادة التسمية مثلاً قد تظهر كحذف وإضافة.

أول migration مخصص لقاعدة فارغة. لا تشغل downgrade الأول على بيانات مهمة لأنه يحذف الجداول.
لا تستخدم stamp لقاعدة قديمة دون مقارنة مخططها وتحديد خطة نقل بيانات.

المصادر:
https://alembic.sqlalchemy.org/en/latest/tutorial.html
https://alembic.sqlalchemy.org/en/latest/autogenerate.html

## 10. الأخطاء والاختبار

حوّلنا التقاط sqlite3.IntegrityError إلى sqlalchemy.exc.IntegrityError.
قاعدة البيانات ترفض تعارض الموعد أو حذف سجل مرتبط؛ service تحول التعارض المعروف إلى ConflictError.
المعالج العام لـ SQLAlchemyError يرجع رسالة 500 عامة ويسجل التفاصيل داخلياً.

tests/test_sqlalchemy.py يختبر السلوك بقاعدة مؤقتة، ويتحقق من العلاقات والفلترة والقيود والاستمرارية
والـ rollback وترحيلات Alembic ومطابقة الجداول للموديلات.
لم تُنفذ اختبارات التشغيل أثناء إعداد النسخة لتعذر تثبيت الاعتمادات؛ راجع README لأوامر تنفيذها.

## أسئلة تتأكد فيها من فهمك

- ليش DoctorCreate مختلف عن Doctor؟
- ليش Engine واحد مناسب بينما Session واحدة عالمية غير مناسبة؟
- شو الفرق بين add وcommit؟
- شو الفرق بين ForeignKey وrelationship؟
- ليش None مختلفة عن False في الفلتر؟
- ليش create_all ما بكفي بعد تعديل عمود؟
- وين بتكون قواعد العمل ووين الاستعلامات؟
- كيف Depends بتوصل Session إلى Repository؟


See REVIEW_NOTES_AR.md for shared Query schemas and explicit endpoint type hints.
