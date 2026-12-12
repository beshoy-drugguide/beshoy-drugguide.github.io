# السنابشوت الأسبوعي للأسعار والأصناف

## إيه اللي بيعمله
`tools/snapshot.py` بينزّل ملف البيانات من المصدر
(`raw.githubusercontent.com/mahmoudfalous/eg-drugs/main/data/eg_drugs.csv`)،
بيقارنه بآخر سنابشوت محفوظ، ويكتب:

- `changes.json` في جذر الموقع: `{date, new[], up[[id,قديم,جديد]], down[[id,قديم,جديد]]}`
- `snapshot.json`: حالة اليوم (id → price/oldprice/name) عشان المقارنة الجاية.

المصدر **مش** بيتحدث يوميًا؛ آخر تحديث بيانات كان ٣٠ أكتوبر ٢٠٢٦. أغلب التشغيلات هتطلع `new 0 / up 0 / down 0` وده طبيعي مش عطل.

## التشغيل
```bash
python3 /downloads/drugapp/tools/snapshot.py \
  --state /downloads/drugapp/state/snapshot.json \
  --out   /downloads/drugapp/state/changes.json
```
- كود الخروج 0 = نجح. السطر المطبوع بيقول العدد: `2026-12-12: 27617 items | new 0 | up 0 | down 0`.
- كود الخروج 2 + رسالة `upstream returned no rows` = المصدر رجّع فاضي، مفيش حاجة اتكتبت (سليم، بس يبلّغ).
- لو الشبكة وقعت، السكربت بيرمي استثناء ومش بيكتب حاجة — الحالة القديمة بتفضل زي ما هي.

## النشر لما يبقى فيه تغيير
```bash
# 1) انسخ الحالة للموقع قبل البناء
cp /downloads/drugapp/state/snapshot.json /downloads/drugapp/state/changes.json /downloads/site/
# 2) ارفع رقم الكاش في /downloads/drugapp/pwa/sw.js وفي ?v= جوه gen_site.py
python3 /downloads/drugapp/tools/gen_site.py
python3 /downloads/drugapp/tools/jscheck.py     # لازم يطبع js syntax errors: 0
# 3) gen_site بيمسح مجلد الموقع، فرجّع الملفات بعده
cp /downloads/drugapp/state/snapshot.json /downloads/drugapp/state/changes.json /downloads/site/
mkdir -p /downloads/site/tools && cp /downloads/drugapp/tools/snapshot.py /downloads/site/tools/
# 4) push بالتوكن (force) ثم استنى build.json يطابق
```
`gen_site.py` بيقرا `changes.json` لو موجود ويستخدمه للبادجات وصفحة الإشعارات، ومش بيكتبه.

## إيه اللي بيتغير في الموقع
- صفحة الإشعارات (`/notices.html`): «أدوية جديدة (آخر ٧ أيام)» من `new`، و«أسعار زادت/قلت» من `up`/`down` بتاريخ الرصد.
- بادجات على كروت وصفحات الأدوية: «جديد» و«زاد/قل» (بس لو الفرق ≥ ٠.٥ جنيه).
- مفيش أي تغيير في الأسعار المعروضة نفسها — دي بتيجي من `drugs.json` المبني من المصدر عند البناء.

## أعراض عطل حقيقي
- `snapshot.py` بيرجع كود 2 أو بيطبع `upstream returned no rows` أكتر من مرة → المصدر اتغيّر أو الملف اتنقل؛ بلّغ فورًا.
- `changes.json` بيطلع JSON ناقص أو الموقع بيعرض «مفيش تغيّر» مع إن السكربت طبع أرقام → مسار النسخ بعد `gen_site` اتنسي.
- بعد الـpush، `https://beshoy-drugguide.github.io/build.json` مش بيتغير خلال ٣ دقايق → الـpush فشل أو الـtoken خلص.
- `sw.js` لسه على نفس رقم الكاش بعد النشر → المتصفحات هتفضل تشوف النسخة القديمة.
