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

-- OpenITI version of Maqayis: article-heading index only; retain CC BY-NC-SA attribution.
INSERT OR IGNORE INTO sources (code,title,author,edition,publisher,publication_year,source_type,url,license,bibliographic_note)
VALUES ('MAQAYIS_OPENITI','معجم مقاييس اللغة — نص OpenITI','أحمد بن فارس بن زكرياء القزويني الرازي','تحقيق عبد السلام محمد هارون','دار الفكر','1399هـ / 1979م','classical_dictionary','https://github.com/OpenITI/0400AH/tree/master/data/0395IbnFarisQazwini/0395IbnFarisQazwini.MucjamMaqayis','CC BY-NC-SA 4.0','نسخة OpenITI: 0395IbnFarisQazwini.MucjamMaqayis.Shamela0021710-ara1؛ ملف النص يتضمن بيانات الطبعة: دار الفكر، 1399هـ/1979م، ستة أجزاء. تستخدم فهرسة العناوين فقط دون نسخ نصوص المعاني؛ النسبة وعدم الاستخدام التجاري والمشاركة بالمثل.');

-- OpenITI digital version of al-Sihah; heading index only.
INSERT OR IGNORE INTO sources (code,title,author,edition,publisher,publication_year,source_type,url,license,bibliographic_note)
VALUES ('AL_SIHAH_OPENITI','الصحاح تاج اللغة وصحاح العربية — نص OpenITI','إسماعيل بن حماد الجوهري','نسخة Shamela0023235 ضمن OpenITI؛ بيانات الطبعة تحتاج مراجعة النسخة المرجعية','غير مثبت في ملف النسخة','غير مثبت','classical_dictionary','https://github.com/OpenITI/0400AH/tree/master/data/0393IbnHammadJawhari/0393IbnHammadJawhari.SihahTajLugha','CC BY-NC-SA 4.0','نسخة نصية رقمية ضمن مستودع OpenITI 0400AH؛ توجد عدة نسخ رقمية أخرى للكتاب داخل المستودع. تستخرج عناوين المواد الثلاثية فقط؛ لا تعني بيانات النسخة الرقمية ثبوت مطابقة طبعة ورقية بعينها. النسبة وعدم الاستخدام التجاري والمشاركة بالمثل.');

UPDATE sources SET edition='الطبعة الثالثة، 1414هـ / 1994م', publisher='دار صادر، بيروت', publication_year='1414هـ / 1994م', url='https://rosettalibrary.com/works/lisan-al-arab', license='CC BY-NC-SA 4.0 (نص OpenITI؛ مع مراعاة الإسناد وعدم الاستخدام التجاري والمشاركة بالمثل)', bibliographic_note='نسخة OpenITI: 0711IbnManzurIfriqi.LisanCarab.Shamela0001687-ara1؛ يصف الفهرس النص بأنه مرتب على أبواب أواخر الجذور وفصول أوائلها، ومطبوع عن طبعة دار صادر الثالثة. لم يتم تنزيل النص أو فهرسة عناوينه في هذه المرحلة؛ يلزم الوصول إلى الملف المحدد ومقابلة حدوده وصفحاته.' WHERE code='LISAN_AL_ARAB';
