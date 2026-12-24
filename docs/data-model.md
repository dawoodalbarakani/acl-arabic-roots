# نموذج البيانات — ACL Arabic Roots

## الكيانات الأساسية
- `roots`: الجذر المعياري، عدد الأصول، الحروف الجذرية، التصنيف والحالة والثقة.
- `root_variants`: صور الرسم والتحليل البديلة.
- `meanings`: المعاني الأساسية والفرعية والمجالات الدلالية.
- `derivatives`: المداخل والمشتقات وربطها بالجذر.
- `patterns`: أوزان الأفعال والأسماء والمصادر والصفات.
- `examples`: الشواهد النصية وسياقها.
- `sources`: بيانات المراجع والمعاجم والمدونات.
- `root_sources` و`derivative_sources`: علاقات التوثيق ومواضع الإحالة.
- `editorial_decisions`: سجل قرارات المحررين والخلافات.
- `ingestion_batches`: تتبع عمليات الاستيراد.

## حالات الجذر
| القيمة | المعنى |
|---|---|
| `attested` | مثبت بإحالة قابلة للتحقق |
| `neglected` | مهمل وفق تعريف تحريري موثق |
| `disputed` | مختلف في أصالته أو تحليله |
| `candidate` | مرشح لم يكتمل توثيقه |
| `rejected` | استبعد مع تسجيل سبب الاستبعاد |

## أنواع الأدلة
`listed`, `defined`, `example`, `analysis`, `disputed`, `absence_checked`.

## قواعد التطبيع
- الاحتفاظ بالرسم المصدرّي دون تعديل في حقل مستقل عند الاستيراد.
- بناء مفتاح مطابقة معياري مع الاحتفاظ بالفروق ذات القيمة الصرفية.
- عدم حذف الهمزة أو التاء المربوطة أو الألف المقصورة قبل تحديد سياسة لكل نوع بيانات.
- تخزين الحركات في الصيغ والشواهد، لا في سلسلة الحروف الجذرية المعيارية.
- عدم اعتبار التضعيف حرفاً جذرياً مستقلاً إلا إذا اقتضى التحليل ذلك.

## علاقات مختصرة
```mermaid
erDiagram
  ROOTS ||--o{ ROOT_VARIANTS : has
  ROOTS ||--o{ MEANINGS : expresses
  ROOTS ||--o{ DERIVATIVES : derives
  PATTERNS ||--o{ DERIVATIVES : classifies
  ROOTS ||--o{ EXAMPLES : attested_by
  DERIVATIVES o|--o{ EXAMPLES : exemplified_by
  ROOTS ||--o{ ROOT_SOURCES : supported_by
  SOURCES ||--o{ ROOT_SOURCES : documents
  DERIVATIVES ||--o{ DERIVATIVE_SOURCES : supported_by
  SOURCES ||--o{ DERIVATIVE_SOURCES : documents
  ROOTS ||--o{ EDITORIAL_DECISIONS : reviewed_by
```

## شرط قبول السجل
لا يقبل سجل باعتباره مثبتاً دون مصدر وموضع محدد، وتقييم لنوع الدليل، ومراجعة تمنع الخلط بين الرسم والتحليل الصرفي.
