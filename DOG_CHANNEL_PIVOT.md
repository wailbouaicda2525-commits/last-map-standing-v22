# 🐶 تحويل Long-Form إلى قناة كلاب — Facts About Dogs (woof!)

تم بناء هذا التحويل بعد دراسة قناة **[@FactsaboutCatsVideos](https://youtube.com/@factsaboutcatsvideos)** فيديو بفيديو.
الفكرة ببساطة: نفس الصيغ الناجحة حرفياً، لكن للكلاب بدل القطط.

---

## 1) ما الذي وجدته في قناة القطط؟ (الدليل من القناة نفسها)

| فيديو القطط (الأداء) | الصيغة | نسخة الكلاب الجاهزة في الكود |
|---|---|---|
| **Maine Coon Cat 101 - Watch This Before Getting One (Full Guide)** — 9:26 — **4.7M مشاهدة** | `{Breed} 101 - Watch This Before Getting One (Full Guide)` | `Labrador Retriever 101 - Watch This Before Getting One (Full Guide)` |
| **Must Watch BEFORE Getting a BENGAL CAT \| Bengal Cat 101** — 11:48 — 926K | `Must Watch BEFORE Getting a {BREED} \| {Breed} 101` | `Must Watch BEFORE Getting a GERMAN SHEPHERD \| German Shepherd 101` |
| **Ragdoll Cat 101 - Learn EVERYTHING About Them!** — 11:14 — 823K | `{Breed} 101 - Learn EVERYTHING About Them!` | `Golden Retriever 101 - Learn EVERYTHING About Them!` |
| **Siamese Cat 101 - Learn EVERYTHING About Them!** — 11:48 — 713K | نفس الصيغة | `French Bulldog 101 - Learn EVERYTHING About Them!` |
| **Maine Coon Vs Norwegian Forest Cat - How To Identify Them** — 7:11 — 735K | `{A} Vs {B} - How To Identify Them` | `Labrador Vs Golden Retriever - How To Tell Them Apart` |
| **SIBERIAN Cat 101 - EVERYTHING You NEED To Know! \| Cat Breeds 101** — 10:06 — 366K | `{BREED} 101 - EVERYTHING You NEED To Know!` | `BEAGLE 101 - EVERYTHING You NEED To Know! \| Dog Breeds 101` |
| **WATCH THIS If You Want a MAINE COON KITTEN! (Full Guide)** — 10:34 — 226K | `WATCH THIS If You Want a {BREED} KITTEN!` | `WATCH THIS If You Want a ROTTWEILER PUPPY! (Full Guide)` |

**استنتاجات مهمة من القناة:**

1. **المدة الذهبية: 9–12 دقيقة** لكل فيديو 101 (ليست 20–45 دقيقة). محرك الكلاب الآن يولّد 10–12 دقيقة افتراضياً.
2. **هيكل الفيديو:** سؤال افتتاحي → تاريخ/أصل السلالة → الحجم والوزن → الشكل والمعطف → الشخصية → التعايش مع الأطفال والحيوانات → الصحة → العناية → السعر/التكلفة → خلاصة «هل تشتريه؟».
3. **الوصف:** يبدأ بأسئلة (`Are Maine Coon cats expensive? How long do they live?`) ثم روابط «Watch this also» لباقي فيديوهات 101 (حلقة مشاهدة Binge)، ثم اشترك، ثم إخلاء مسؤولية طبي. تم نسخ هذا الهيكل في `build_dog_youtube_metadata`.
4. **التصنيف:** Pets & Animals — لذلك `category_id = 15` في إعدادات الكلاب.
5. **قوائم تشغيل:** قائمة رئيسية `Facts About Cats - Cats 101` + قائمة خاصة بأشهر سلالة (Maine Coon). للكلاب: أنشئ قائمة `Facts About Dogs - Dogs 101` وأضف لها كل فيديو، وقائمة خاصة للابرادور بعد نجاحه.
6. **صيغ ثانوية ظهرت مؤخراً على القناة** (2–7 دقائق، يمكن إضافتها لاحقاً يدوياً أو كدفعة ثانية):
   - `7 Things {Breed} Owners Wish They Knew Before Getting One`
   - `Every {Breed} Color & Pattern (Is Yours on the List?)`
   - `There Are 2 Types of {Breed}s (Most Buyers Pick the Wrong One)`
   - `Dog Breeds Vets Beg You to NOT Get`
   - `You'll Definitely Want a {Breed} After Watching This`

---

## 2) ما تم بناؤه في هذا الريبو

| الملف | الدور |
|---|---|
| `dog_catalog.py` | 30 سلالة كلاب كاملة (حقائق، صحة، تكلفة، درجات 1–5) + 10 مقارنات Versus + اكتشاف لانهائي عبر ويكيبيديا |
| `dog_renderer.py` | رندر 1920×1080: صور حقيقية للسلالة من ويكيبيديا/ويكيميديا + مقاطع فيديو + تعليقات متزامنة + مصغّرة بصيغة `{BREED} 101` |
| `run_daily_v22.py` | وضع `--mode doglongform` و`--mode longform --topic dogs` (الافتراضي الآن كلاب). محرك المدن باقٍ للاسترجاع عبر `--topic cities` |
| `channel_config.json` | كتلة `dog_longform`: اسم Facts about Dogs، هاندل `@FactsAboutDogsVideos`، تصنيف 15، هاشتاغات ووسوم الكلاب |
| `brand/dog/` | هوية بصرية كاملة: أفاتار `woof!` (توأم شعار meow الأحمر)، بانر 2560×1440، واترمارك، ومصغّرتان نموذجيتان |
| `.github/workflows/longform_autopilot.yml` | مدخل `topic` (dogs/cities) — cron-job.org اليومي ينشر الكلاب افتراضياً |
| `tests/test_dog_longform_engine.py` | اختبارات: الصيغ الحقيقية، عدم تكرار السلالات، السكربت، الرندر 1080p |

نظام النشر اليومي نفسه لم يتغير: فيديو واحد يومياً، صفر Shorts، حماية 1/يوم، وقفل SUPERNOVA.

---

## 3) خطة الإطلاق — أول 40 فيديو (بالترتيب التلقائي)

1. Labrador Retriever 101 - Watch This Before Getting One (Full Guide)
2. Must Watch BEFORE Getting a GERMAN SHEPHERD | German Shepherd 101
3. Golden Retriever 101 - Learn EVERYTHING About Them!
4. Labrador Vs Golden Retriever - How To Tell Them Apart
5. French Bulldog 101 - Learn EVERYTHING About Them!
6. Bulldog 101 - Learn EVERYTHING About Them!
7. Must Watch BEFORE Getting a POODLE | Poodle 101
8. German Shepherd Vs Belgian Malinois - Not Even Close?
9. BEAGLE 101 - EVERYTHING You NEED To Know! | Dog Breeds 101
10. WATCH THIS If You Want a ROTTWEILER PUPPY! (Full Guide)
11. Dachshund 101 - Learn EVERYTHING About Them!
12. French Bulldog Vs English Bulldog - Which Is Better?
13. Must Watch BEFORE Getting a SIBERIAN HUSKY | Siberian Husky 101
14. BORDER COLLIE 101 - EVERYTHING You NEED To Know! | Dog Breeds 101
15. WATCH THIS If You Want an AUSTRALIAN SHEPHERD PUPPY! (Full Guide)
16. Siberian Husky Vs Alaskan Malamute - What's The Difference?
17. Cavalier 101 - Learn EVERYTHING About Them!
18. Must Watch BEFORE Getting a SHIH TZU | Shih Tzu 101
19. BOXER 101 - EVERYTHING You NEED To Know! | Dog Breeds 101
20. Border Collie Vs Australian Shepherd - Genius Vs Versatile
21. WATCH THIS If You Want a DOBERMAN PUPPY! (Full Guide)
22. Great Dane 101 - Learn EVERYTHING About Them!
23. Must Watch BEFORE Getting a CANE CORSO | Cane Corso 101
24. Pug Vs French Bulldog - Which Apartment Dog Wins?
25. BERNESE 101 - EVERYTHING You NEED To Know! | Dog Breeds 101
26. WATCH THIS If You Want a COCKER SPANIEL PUPPY! (Full Guide)
27. Chihuahua 101 - Learn EVERYTHING About Them!
28. Great Dane Vs Cane Corso - Gentle Giant Vs Roman Guardian
29. Must Watch BEFORE Getting a PUG | Pug 101
30. POMERANIAN 101 - EVERYTHING You NEED To Know! | Dog Breeds 101
31. WATCH THIS If You Want an ALASKAN MALAMUTE PUPPY! (Full Guide)
32. Rottweiler Vs Doberman - Which Guardian Is Better?
33. Belgian Malinois 101 - Learn EVERYTHING About Them!
34. Must Watch BEFORE Getting a PIT BULL | Pit Bull 101
35. CORGI 101 - EVERYTHING You NEED To Know! | Dog Breeds 101
36. Chihuahua Vs Pomeranian - Tiny Dog, Huge Attitude?
37. WATCH THIS If You Want a SAMOYED PUPPY! (Full Guide)
38. Basset Hound 101 - Learn EVERYTHING About Them!
39. Must Watch BEFORE Getting a JACK RUSSELL | Jack Russell 101
40. Cocker Spaniel Vs Cavalier - Sweetest Small Spaniel?

بعد الـ40: اكتشاف لانهائي تلقائي لسلالات جديدة من ويكيبيديا (Dalmatian, Akita, Shiba Inu, Greyhound, Maltese...) دون تكرار.

---

## 4) قرار مهم: قناة جديدة أم تحويل قناة القطط نفسها؟

صورتك تظهر أن قناة القطط تحقق ~$680/شهر و$136K إجمالياً من إعلانات Watch Page — هذه فيديوهات Evergreen تستمر بالربح لسنوات.

- **الخيار أ (موصى به): قناة كلاب جديدة** `@FactsAboutDogsVideos`
  - قناة القطط تبقى كما هي وتكمل الربح السلبي — لا تقتل «البطة الذهبية».
  - خوارزمية نظيفة من الصفر بمحتوى كلاب فقط.
  - العيب: تبدأ من 0 مشترك؛ تحتاج 1000 مشترك + 4000 ساعة مشاهدة للربح. فيديوهات 101 القوية تصل لذلك عادة خلال أشهر.
  - تقنياً: ولّد `YOUTUBE_REFRESH_TOKEN` جديد لهذه القناة في GitHub Secrets.

- **الخيار ب: تحويل قناة القطط نفسها**
  - غيّر الاسم والأفاتار (`brand/dog/Woof-Avatar-1080x1080.png`) والبانر (`Woof-Banner-2560x1440.png`) في YouTube Studio.
  - **لا تحذف فيديوهات القطط** — اتركها، ستكمل الربح، لكن مشتركي القطط لن ينقروا على الكلاب (CTR ضعيف مؤقتاً).
  - ميزة: تبقى مفعّلة الربح من اليوم الأول بنفس التوكن الحالي.

> الكود جاهز للخيارين: الفرق فقط في أي قناة يشير إليها سرّ `YOUTUBE_REFRESH_TOKEN`.

---

## 5) التشغيل

```bash
# معاينة سريعة (بدون رفع) — سلالة محددة
python3 run_daily_v22.py --mode doglongform --breed-id labrador_retriever --dry-run --demo-fast

# معاينة كاملة المدة
python3 run_daily_v22.py --mode doglongform --breed-id labrador_vs_golden --dry-run

# النشر اليومي التلقائي (GitHub Actions)
# longform_autopilot.yml -> Run workflow -> topic = dogs (افتراضي)

# استرجاع محرك المدن في أي وقت
python3 run_daily_v22.py --mode longform --topic cities
```

متغيرات اختيارية: `DOG_CHANNEL_TARGET_MIN=11` (مدة مستهدفة)، `DOG_MEDIA_OFFLINE=1` (تخطي جلب الصور الحقيقية للاختبارات المحلية).

## 6) قواعد المصغّرة (من نمط القناة)

- وجه كلب كبير يملأ الشاشة + اسم السلالة ضخم (`LABRADOR`) + `101` ملوّن أسفله.
- شارة علوية بالصيغة: `WATCH BEFORE YOU BUY` أو `LEARN EVERYTHING` أو `DOG BREED 101`.
- سطر إحصائي سريع: `10-12 YEARS • 55-80 LB • ENERGY 5/5`.
- مقارنات Versus: صورتان متقابلتان + دائرة `VS` في المنتصف.

في الإنتاج تُجلب صور حقيقية للسلالة من ويكيبيديا تلقائياً (المصغّرتان النموذجيتان في `brand/dog/sample-*.jpg` مولّدتان بدون صور حقيقية للمعاينة فقط).
