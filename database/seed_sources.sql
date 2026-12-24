-- Bibliographic registry only: no root attestations are inserted here.
INSERT OR IGNORE INTO sources (code,title,author,source_type,bibliographic_note) VALUES
('LISAN_AL_ARAB','لسان العرب','ابن منظور','classical_dictionary','مرجع تراثي؛ تستكمل بيانات الطبعة والمواضع عند فهرسة النسخة المعتمدة.'),
('TAJ_AL_ARUS','تاج العروس من جواهر القاموس','مرتضى الزبيدي','classical_dictionary','مرجع تراثي؛ تستكمل بيانات الطبعة والمواضع عند فهرسة النسخة المعتمدة.'),
('AL_QAMUS_AL_MUHIT','القاموس المحيط','الفيروزآبادي','classical_dictionary','مرجع تراثي؛ تستكمل بيانات الطبعة والمواضع عند فهرسة النسخة المعتمدة.'),
('AL_SIHAH','الصحاح: تاج اللغة وصحاح العربية','الجوهري','classical_dictionary','مرجع تراثي؛ تستكمل بيانات الطبعة والمواضع عند فهرسة النسخة المعتمدة.'),
('MAQAYIS_AL_LUGHA','مقاييس اللغة','ابن فارس','classical_dictionary','مرجع تراثي مهم في أصول الدلالات؛ تستكمل بيانات الطبعة والمواضع.'),
('JAMHARAT_AL_LUGHA','جمهرة اللغة','ابن دريد','classical_dictionary','مرجع تراثي؛ تستكمل بيانات الطبعة والمواضع عند فهرسة النسخة المعتمدة.'),
('AL_MUJAM_AL_WASIT','المعجم الوسيط','مجمع اللغة العربية بالقاهرة','modern_dictionary','مرجع حديث؛ تستكمل بيانات الطبعة والمواضع عند فهرسة النسخة المعتمدة.');

-- Verified digital-access metadata; access does not imply unrestricted reuse.
UPDATE sources SET edition='تحقيق عبد السلام محمد هارون', publisher='دار الفكر', publication_year='1399هـ / 1979م', url='https://ketabonline.com/ar/books/2759', license='غير محدد للنسخة الرقمية؛ لا يعاد نشر النص قبل التحقق من شروطه', bibliographic_note='ستة أجزاء؛ ترقيم موافق للمطبوع وفق بطاقة جامع الكتب الإسلامية. نسخة رقمية نصية منسوبة إلى المكتبة الشاملة.' WHERE code='MAQAYIS_AL_LUGHA';
UPDATE sources SET edition='تحقيق رمزي منير بعلبكي، الطبعة الأولى', publisher='دار العلم للملايين', publication_year='1987م', url='https://www.khizanat.com/book/ibn-durayd-jumhurat-al-lugha', license='CC BY-NC-SA 4.0 (النص الرقمي في OpenITI؛ راجع شروط النسبة والمشاركة بالمثل وعدم الاستخدام التجاري)', bibliographic_note='ثلاثة أجزاء؛ النص الرقمي من OpenITI وصفحاته موافقة لترقيم الطبعة. ملف المصدر في مستودع OpenITI: https://raw.githubusercontent.com/OpenITI/0325AH/master/data/0321IbnDuraydAzdi/0321IbnDuraydAzdi.JamharatLugha/0321IbnDuraydAzdi.JamharatLugha.JK007100-ara1' WHERE code='JAMHARAT_AL_LUGHA';

INSERT OR IGNORE INTO sources (code,title,author,edition,publisher,publication_year,source_type,url,license,bibliographic_note) VALUES ('MAQAYIS_DIGITAL_ABLIBRARY','معجم مقاييس اللغة','أحمد بن فارس بن زكريا','تحقيق عبد السلام محمد هارون','مكتبة الإعلام الإسلامي','غير مثبت في بطاقة النسخة','classical_dictionary','https://ablibrary.net/book_content/b/8056/10','غير محدد للنسخة الرقمية؛ يستخدم للإحالة والفحص ولا يعاد نشر النص','نسخة رقمية تعرض الجزء الأول والصفحة المطبوعة 8، وتذكر المحقق عبد السلام محمد هارون و515 صفحة؛ يلزم استكمال بيانات الطبعة من نسخة العنوان.');
