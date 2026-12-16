# Query Validation بنفس أسلوب مثال الدورة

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

تغييرات التحقق المباشر مطبقة في الفرع sqlalchemy-integration ومشمولة بطلب الدمج رقم 8 للمراجعة.
