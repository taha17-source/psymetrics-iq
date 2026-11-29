"""
PsyMetrics — Psikometrik Test Bataryaları (v2)
1. fsiq-4  : Genel Zeka Testi — CCI-4 (4 Alanlı · Tahmini IQ · SD=15)
2. ai-gf24 : Venox Gf-24 (Akıcı Zeka & Problem Çözme · 24 Soru)
3. icar-16 : ICAR-16 (Genel Bilişsel Yetenek · 16 Soru)
4. mars-ib : MaRs-IB (Görsel Soyut Mantık · 10 Soru)

Desteklenen görsel motor tipleri (static/app.js):
- matrix3x3       : 3x3 görsel matris (8 hücre + '?')
- analogy         : Görsel benzetme (A → B ise C → ?)
- sequence_visual : 4 adımlı görsel dizi (1, 2, 3, 4 → ?)
- odd_one_out     : Kuralı bozan şekli bulma (seçenekler doğrudan görsel)
- numgrid         : 3x3 sayı tablosu (8 sayı + '?')
- cube3d          : 3 boyutlu küp döndürme
- none            : Metin / sayı / mantık sorusu
"""

TESTS = {
    "fsiq-4": {
        "id": "fsiq-4",
        "is_full_iq": True,
        "badge": "ANA TEST · TAHMİNİ IQ (SD=15)",
        "title": "Genel Zeka Testi — CCI-4 (4 Alanlı)",
        "institution": "4 Alanlı Bilişsel Ölçüm Mimarisi (Görsel Mantık · Sözel Muhakeme · Hafıza · İşlem Hızı)",
        "metric_name": "Tahmini IQ (SD=15)",
        "what_it_measures": (
            "Zekânın 4 temel boyutunu birlikte ölçerek yaş grubunuza göre <strong>Tahmini IQ (SD=15)</strong> ve güven aralığı hesaplar:<br/>"
            "• <strong>Görsel ve Uzamsal Mantık (PRI %32):</strong> Şekil kuralları, görsel ilişkiler ve 3 boyutlu düşünme (8 soru).<br/>"
            "• <strong>Sözel ve Mantıksal Muhakeme (VCI %28):</strong> Kavram ilişkileri, çıkarım ve problem çözme (8 soru).<br/>"
            "• <strong>Çalışma Belleği (WMI %22):</strong> Ekranda geçen sayıları akılda tutup düzden ve tersten yazma.<br/>"
            "• <strong>İşlem Hızı (PSI %18):</strong> 60 saniyede hızlı ve hatasız sembol eşleştirme.<br/>"
            "<em>Not: Klinik/hastane tanısı yerine geçmez; istatistiksel güven aralığıyla birlikte bilimsel tahmin sunar.</em>"
        ),
        "short_desc": "En kapsamlı ölçüm: 8 görsel-uzamsal soru, 8 sözel mantık sorusu, hafıza testi ve 60 sn hız testi.",
        "duration_minutes": 25,
        "ceiling_iq": 145,
        "floor_iq": 60,
        "sd": 15,
        "rules": [
            "Toplam 18 bölümden oluşur (16 çoktan seçmeli soru + 1 hafıza testi + 1 hız testi) ve süresi 25 dakikadır.",
            "Boş bırakmak yerine en mantıklı gelen seçeneği işaretlemeniz önerilir; yanlış cevap ekstra puan silmez (hız testi hariç).",
            "Hafıza bölümünde kâğıt-kalem kullanmadan sayıları aklınızda tutmaya çalışın.",
            "Test bitiminde tüm soruların doğru cevaplarını, açıklamalarını görebilir ve sonuç belgenizi indirebilirsiniz."
        ],
        "questions": [
            # ==================== PRI (8 Çeşitli Görsel/Uzamsal Soru) ====================
            {
                "id": "fsiq_pri1", "index_code": "PRI", "type": "mcq",
                "domain": "Görsel Mantık (PRI)", "difficulty_label": "Kolay",
                "irt_a": 1.25, "irt_b": -1.2, "weight": 1.0,
                "prompt": "Her satır ve sütunda 3 farklı şekil ile 3 farklı renk birer kez yer alıyor. Soru işareti (?) yerine hangisi gelmelidir?",
                "visual": {
                    "type": "matrix3x3",
                    "cells": [
                        {"shape": "circle",   "fill": "solid", "color": "#38bdf8"},
                        {"shape": "square",   "fill": "solid", "color": "#10b981"},
                        {"shape": "triangle", "fill": "solid", "color": "#f59e0b"},
                        {"shape": "triangle", "fill": "solid", "color": "#10b981"},
                        {"shape": "circle",   "fill": "solid", "color": "#f59e0b"},
                        {"shape": "square",   "fill": "solid", "color": "#38bdf8"},
                        {"shape": "square",   "fill": "solid", "color": "#f59e0b"},
                        {"shape": "triangle", "fill": "solid", "color": "#38bdf8"},
                        None
                    ]
                },
                "options": [
                    {"key": "A", "cell": {"shape": "circle", "fill": "solid", "color": "#38bdf8"}},
                    {"key": "B", "cell": {"shape": "circle", "fill": "solid", "color": "#10b981"}},
                    {"key": "C", "cell": {"shape": "circle", "fill": "solid", "color": "#f59e0b"}},
                    {"key": "D", "cell": {"shape": "square", "fill": "solid", "color": "#10b981"}},
                ],
                "answer": "B",
                "explanation": "Son satırda kare ve üçgen var, eksik şekil daire. Renk olarak sarı ve mavi var, eksik renk yeşil. Bu yüzden yeşil daire gelmelidir."
            },
            {
                "id": "fsiq_pri2", "index_code": "PRI", "type": "mcq",
                "domain": "Görsel Mantık (PRI)", "difficulty_label": "Kolay-Orta",
                "irt_a": 1.3, "irt_b": -0.7, "weight": 1.2,
                "prompt": "Üstteki ilk şekil belirli bir kuralla ikinci şekle dönüşmüştür. Aynı kural alttaki şekle uygulanırsa (?) yerine hangisi gelir?",
                "visual": {
                    "type": "analogy",
                    "a": {"shape": "square", "fill": "solid", "color": "#38bdf8", "count": 1},
                    "b": {"shape": "square", "fill": "outline", "color": "#38bdf8", "count": 2},
                    "c": {"shape": "triangle", "fill": "solid", "color": "#f59e0b", "count": 1}
                },
                "options": [
                    {"key": "A", "cell": {"shape": "triangle", "fill": "solid", "color": "#f59e0b", "count": 2}},
                    {"key": "B", "cell": {"shape": "triangle", "fill": "outline", "color": "#38bdf8", "count": 2}},
                    {"key": "C", "cell": {"shape": "triangle", "fill": "outline", "color": "#f59e0b", "count": 2}},
                    {"key": "D", "cell": {"shape": "triangle", "fill": "striped", "color": "#f59e0b", "count": 3}},
                ],
                "answer": "C",
                "explanation": "Kural: Şeklin rengi ve türü korunuyor, içi dolu halden boş (çerçeve) hale geçiyor ve adedi 1'den 2'ye çıkıyor. Dolayısıyla 2 adet içi boş sarı üçgen olur."
            },
            {
                "id": "fsiq_pri3", "index_code": "PRI", "type": "mcq",
                "domain": "Görsel Mantık (PRI)", "difficulty_label": "Orta",
                "irt_a": 1.35, "irt_b": -0.2, "weight": 1.4,
                "prompt": "Soldan sağa doğru ok belirli bir düzende dönüyor ve alttaki noktalar artıyor. Sıradaki (?) şekil hangisidir?",
                "visual": {
                    "type": "sequence_visual",
                    "items": [
                        {"shape": "arrow", "rot": 0,   "color": "#38bdf8", "dots": 1},
                        {"shape": "arrow", "rot": 90,  "color": "#38bdf8", "dots": 2},
                        {"shape": "arrow", "rot": 180, "color": "#38bdf8", "dots": 3},
                        {"shape": "arrow", "rot": 270, "color": "#38bdf8", "dots": 4}
                    ]
                },
                "options": [
                    {"key": "A", "cell": {"shape": "arrow", "rot": 90,  "color": "#38bdf8", "dots": 5}},
                    {"key": "B", "cell": {"shape": "arrow", "rot": 0,   "color": "#38bdf8", "dots": 4}},
                    {"key": "C", "cell": {"shape": "arrow", "rot": 180, "color": "#38bdf8", "dots": 5}},
                    {"key": "D", "cell": {"shape": "arrow", "rot": 0,   "color": "#38bdf8", "dots": 5}},
                ],
                "answer": "D",
                "explanation": "Ok her adımda saat yönünde 90° dönüyor (yukarı → sağ → aşağı → sol → tekrar yukarı) ve nokta sayısı 1 artıyor (4'ten 5'e çıkar)."
            },
            {
                "id": "fsiq_pri4", "index_code": "PRI", "type": "mcq",
                "domain": "3D Uzamsal (PRI)", "difficulty_label": "Orta",
                "irt_a": 1.35, "irt_b": 0.25, "weight": 1.6,
                "prompt": "Üstteki küpün 6 yüzünde de farklı semboller var. Bu küp çevrildiğinde aşağıdakilerden hangisi AYNI küp olabilir?",
                "visual": {"type": "cube3d", "ref": {"top": "star", "left": "diamond", "right": "cross"}},
                "options": [
                    {"key": "A", "cube": {"top": "cross", "left": "star", "right": "diamond"}},
                    {"key": "B", "cube": {"top": "cross", "left": "diamond", "right": "star"}},
                    {"key": "C", "cube": {"top": "diamond", "left": "star", "right": "cross"}},
                    {"key": "D", "cube": {"top": "star", "left": "cross", "right": "diamond"}},
                ],
                "answer": "A",
                "explanation": "Küpün ön köşesine bakıldığında saat yönünde (üst → sağ → sol) sıralama 'Yıldız → Artı → Baklava' şeklindedir. Bu sırayı bozmadan çevrilen tek seçenek 'Üst: Artı, Sağ: Baklava, Sol: Yıldız' olanıdır."
            },
            {
                "id": "fsiq_pri5", "index_code": "PRI", "type": "mcq",
                "domain": "Görsel Mantık (PRI)", "difficulty_label": "Orta-Zor",
                "irt_a": 1.4, "irt_b": 0.65, "weight": 1.8,
                "prompt": "Aşağıdaki 4 şekilden üçü aynı kurala uyuyor, biri kuralı bozuyor. Farklı olan şekil hangisidir?",
                "visual": {"type": "odd_one_out"},
                "options": [
                    {"key": "A", "cell": {"grid3": [1,0,1, 0,1,0, 1,0,1], "color": "#10b981"}},
                    {"key": "B", "cell": {"grid3": [0,1,0, 1,1,1, 0,1,0], "color": "#10b981"}},
                    {"key": "C", "cell": {"grid3": [1,1,0, 0,1,0, 0,1,1], "color": "#10b981"}},
                    {"key": "D", "cell": {"grid3": [1,1,1, 0,1,0, 0,0,1], "color": "#10b981"}},
                ],
                "answer": "D",
                "explanation": "Üç şekil 180° döndürüldüğünde kendisiyle tamamen aynı (merkeze göre simetrik) kalır. Doğru seçenek olan tek şekil ise merkeze göre simetrik değildir."
            },
            {
                "id": "fsiq_pri6", "index_code": "PRI", "type": "mcq",
                "domain": "Görsel Mantık (PRI)", "difficulty_label": "Zor",
                "irt_a": 1.45, "irt_b": 1.05, "weight": 2.0,
                "prompt": "Her satırda ilk iki kutunun ikisinde birden bulunan ORTAK çizgiler 3. kutuya yazılıyor. (?) yerine hangisi gelmelidir?",
                "visual": {
                    "type": "matrix3x3",
                    "cells": [
                        {"segments": ["top", "bottom", "left", "diag1"], "color": "#10b981"},
                        {"segments": ["top", "right", "diag1", "crossH"], "color": "#10b981"},
                        {"segments": ["top", "diag1"], "color": "#10b981"},
                        {"segments": ["left", "right", "crossH", "crossV"], "color": "#10b981"},
                        {"segments": ["bottom", "right", "crossV", "diag2"], "color": "#10b981"},
                        {"segments": ["right", "crossV"], "color": "#10b981"},
                        {"segments": ["top", "left", "bottom", "diag2", "crossH"], "color": "#10b981"},
                        {"segments": ["left", "right", "bottom", "diag1", "crossH"], "color": "#10b981"},
                        None
                    ]
                },
                "options": [
                    {"key": "A", "cell": {"segments": ["left", "bottom", "diag2"], "color": "#10b981"}},
                    {"key": "B", "cell": {"segments": ["top", "left", "crossH"], "color": "#10b981"}},
                    {"key": "C", "cell": {"segments": ["left", "bottom", "crossH"], "color": "#10b981"}},
                    {"key": "D", "cell": {"segments": ["left", "right", "crossH"], "color": "#10b981"}},
                ],
                "answer": "C",
                "explanation": "Son satırdaki 1. kutu ile 2. kutuda ortak olan çizgiler: sol kenar, alt kenar ve ortadaki yatay çizgidir."
            },
            {
                "id": "fsiq_pri7", "index_code": "PRI", "type": "mcq",
                "domain": "Görsel Mantık (PRI)", "difficulty_label": "Zor",
                "irt_a": 1.5, "irt_b": 1.45, "weight": 2.3,
                "prompt": "Her satırda ilk iki kutudaki çizgiler üst üste konuyor; ikisinde de ortak olanlar siliniyor, yalnız tek kutuda olanlar kalıyor. (?) hangisidir?",
                "visual": {
                    "type": "matrix3x3",
                    "cells": [
                        {"segments": ["top", "left", "diag1"], "color": "#38bdf8"},
                        {"segments": ["left", "bottom", "diag1"], "color": "#38bdf8"},
                        {"segments": ["top", "bottom"], "color": "#38bdf8"},
                        {"segments": ["right", "top", "crossH"], "color": "#38bdf8"},
                        {"segments": ["right", "bottom", "crossV"], "color": "#38bdf8"},
                        {"segments": ["top", "bottom", "crossH", "crossV"], "color": "#38bdf8"},
                        {"segments": ["left", "right", "diag1", "diag2"], "color": "#38bdf8"},
                        {"segments": ["top", "left", "diag2"], "color": "#38bdf8"},
                        None
                    ]
                },
                "options": [
                    {"key": "A", "cell": {"segments": ["top", "left", "diag1"], "color": "#38bdf8"}},
                    {"key": "B", "cell": {"segments": ["top", "right", "diag1"], "color": "#38bdf8"}},
                    {"key": "C", "cell": {"segments": ["right", "diag1", "diag2"], "color": "#38bdf8"}},
                    {"key": "D", "cell": {"segments": ["bottom", "right", "diag1"], "color": "#38bdf8"}},
                ],
                "answer": "B",
                "explanation": "Son satırda sol kenar ve sağdan sola köşegen iki kutuda da ortak olduğu için silinir. Geriye yalnız tek kutuda bulunan üst kenar, sağ kenar ve soldan sağa köşegen kalır."
            },
            {
                "id": "fsiq_pri8", "index_code": "PRI", "type": "mcq",
                "domain": "Görsel Mantık (PRI)", "difficulty_label": "Çok Zor",
                "irt_a": 1.55, "irt_b": 1.85, "weight": 2.6,
                "prompt": "Her satırda 3×3 kare deseni bir kutudan diğerine geçerken saat yönünde 90° dönüyor. Son kutu (?) hangisi olmalıdır?",
                "visual": {
                    "type": "matrix3x3",
                    "cells": [
                        {"grid3": [1,0,0, 1,1,0, 0,0,1], "color": "#a855f7"},
                        {"grid3": [0,1,1, 0,1,0, 1,0,0], "color": "#a855f7"},
                        {"grid3": [1,0,0, 0,1,1, 0,0,1], "color": "#a855f7"},
                        {"grid3": [0,1,1, 0,0,0, 1,0,0], "color": "#a855f7"},
                        {"grid3": [1,0,0, 0,0,1, 0,0,1], "color": "#a855f7"},
                        {"grid3": [0,0,1, 0,0,0, 1,1,0], "color": "#a855f7"},
                        {"grid3": [1,0,0, 1,0,0, 0,1,1], "color": "#a855f7"},
                        {"grid3": [0,1,1, 1,0,0, 1,0,0], "color": "#a855f7"},
                        None
                    ]
                },
                "options": [
                    {"key": "A", "cell": {"grid3": [0,0,1, 0,0,1, 1,1,0], "color": "#a855f7"}},
                    {"key": "B", "cell": {"grid3": [1,1,0, 0,0,1, 0,0,1], "color": "#a855f7"}},
                    {"key": "C", "cell": {"grid3": [1,0,0, 1,0,0, 0,1,1], "color": "#a855f7"}},
                    {"key": "D", "cell": {"grid3": [1,1,0, 1,0,0, 0,0,1], "color": "#a855f7"}},
                ],
                "answer": "B",
                "explanation": "Son satırın 2. kutusunu saat yönünde 90° çevirdiğimizde sol sütundaki kareler (alttan üste) üst satıra (soldan sağa), üst satırdaki kareler ise sağ sütuna geçer. Sonuç: üstte 2 kare solda, sağ sütunda altta 2 kare."
            },

            # ==================== VCI (8 Sade Türkçe Sözel & Mantıksal Soru) ====================
            {
                "id": "fsiq_vci1", "index_code": "VCI", "type": "mcq",
                "domain": "Sözel Mantık (VCI)", "difficulty_label": "Kolay",
                "irt_a": 1.25, "irt_b": -1.1, "weight": 1.0,
                "prompt": "\"TERMOMETRE\" ile \"SICAKLIK\" arasındaki ilişki, aşağıdakilerden hangisinde aynı şekilde vardır?",
                "visual": {"type": "none"},
                "options": [
                    {"key": "A", "text": "Saat — Pil"},
                    {"key": "B", "text": "Cetvel — Tahta"},
                    {"key": "C", "text": "Pusula — Yön"},
                    {"key": "D", "text": "Terazi — Kilogram"},
                ],
                "answer": "C",
                "explanation": "Termometre sıcaklığı gösteren/ölçen araçtır. Aynı şekilde pusula da yönü gösteren araçtır. (Kilogram bir ölçü birimidir, ölçülen kavram kütle/ağırlıktır.)"
            },
            {
                "id": "fsiq_vci2", "index_code": "VCI", "type": "mcq",
                "domain": "Sözel Mantık (VCI)", "difficulty_label": "Kolay-Orta",
                "irt_a": 1.3, "irt_b": -0.6, "weight": 1.2,
                "prompt": "Aşağıdaki kelime çiftlerinden hangisi diğer üçünden FARKLI bir ilişki taşır?",
                "visual": {"type": "none"},
                "options": [
                    {"key": "A", "text": "Sayfa — Kitap"},
                    {"key": "B", "text": "Fırça — Boya"},
                    {"key": "C", "text": "Yaprak — Ağaç"},
                    {"key": "D", "text": "Tuş — Klavye"},
                ],
                "answer": "B",
                "explanation": "Sayfa kitabın, yaprak ağacın, tuş klavyenin bir parçasıdır (parça-bütün ilişkisi). Fırça ise boyanın parçası değil, boyayı sürmeye yarayan ayrı bir araçtır."
            },
            {
                "id": "fsiq_vci3", "index_code": "VCI", "type": "mcq",
                "domain": "Sözel Mantık (VCI)", "difficulty_label": "Orta",
                "irt_a": 1.3, "irt_b": -0.15, "weight": 1.4,
                "prompt": "Bütün çınarlar ağaçtır. Hiçbir ağaç taş değildir.\nBu iki cümleden KESİN olarak hangisi çıkar?",
                "visual": {"type": "none"},
                "options": [
                    {"key": "A", "text": "Bütün ağaçlar çınardır."},
                    {"key": "B", "text": "Bazı çınarlar taştır."},
                    {"key": "C", "text": "Bazı taşlar ağaçtır."},
                    {"key": "D", "text": "Hiçbir çınar taş değildir."},
                ],
                "answer": "D",
                "explanation": "Çınarlar ağaç grubunun içindedir. Ağaçların hiçbiri taş olamadığına göre, çınarların da hiçbiri taş olamaz."
            },
            {
                "id": "fsiq_vci4", "index_code": "VCI", "type": "mcq",
                "domain": "Sözel Mantık (VCI)", "difficulty_label": "Orta",
                "irt_a": 1.35, "irt_b": 0.25, "weight": 1.6,
                "prompt": "Alttan üste 1'den 4'e kadar dört kitap rafı var:\n• Tarih kitapları, Fizik rafının hemen üstündedir.\n• Edebiyat en alt rafta değildir.\n• Matematik en üstteki 4. raftadır.\nBuna göre en alttaki 1. rafta hangi kitaplar vardır?",
                "visual": {"type": "none"},
                "options": [
                    {"key": "A", "text": "Fizik"},
                    {"key": "B", "text": "Tarih"},
                    {"key": "C", "text": "Edebiyat"},
                    {"key": "D", "text": "Matematik"},
                ],
                "answer": "A",
                "explanation": "Matematik 4. rafta. Tarih, Fiziğin üstünde olduğu için 1. rafta olamaz; Edebiyat da 1. rafta değil. Dolayısıyla 1. rafta kesinlikle Fizik vardır (Sıra alttan üste: Fizik, Tarih, Edebiyat, Matematik)."
            },
            {
                "id": "fsiq_vci5", "index_code": "VCI", "type": "mcq",
                "domain": "Sözel Mantık (VCI)", "difficulty_label": "Orta-Zor",
                "irt_a": 1.4, "irt_b": 0.65, "weight": 1.8,
                "prompt": "14 kişilik bir sınıfta herkesin en az bir kalemi var (mavi veya siyah; bazılarında ikisi de var). 9 kişide mavi, 8 kişide siyah kalem varsa, SADECE mavi kalemi olan kaç kişi vardır?",
                "visual": {"type": "none"},
                "options": [
                    {"key": "A", "text": "3"},
                    {"key": "B", "text": "5"},
                    {"key": "C", "text": "6"},
                    {"key": "D", "text": "8"},
                ],
                "answer": "C",
                "explanation": "9 + 8 = 17 yapar; sınıf 14 kişi olduğuna göre 17 - 14 = 3 kişide hem mavi hem siyah kalem vardır. Mavi kalemi olan 9 kişiden bu 3 kişiyi çıkarırsak 6 kişide sadece mavi kalem vardır."
            },
            {
                "id": "fsiq_vci6", "index_code": "VCI", "type": "mcq",
                "domain": "Sözel Mantık (VCI)", "difficulty_label": "Zor",
                "irt_a": 1.45, "irt_b": 1.05, "weight": 2.0,
                "prompt": "\"Motor aşırı ısınırsa uyarı ışığı yanar.\" bilgisi kesin olarak doğrudur.\nBuna göre aşağıdakilerden hangisi kesinlikle doğrudur?",
                "visual": {"type": "none"},
                "options": [
                    {"key": "A", "text": "Uyarı ışığı yandıysa motor kesin aşırı ısınmıştır."},
                    {"key": "B", "text": "Uyarı ışığı yanmadıysa motor aşırı ısınmamıştır."},
                    {"key": "C", "text": "Motor aşırı ısınmazsa uyarı ışığı hiç yanmaz."},
                    {"key": "D", "text": "Uyarı ışığı yanmıyorken motor aşırı ısınmış olabilir."},
                ],
                "answer": "B",
                "explanation": "Motor aşırı ısınsaydı ışık mutlaka yanacaktı. Işık yanmadığına göre motor kesinlikle aşırı ısınmamıştır. (Işık başka bir arızadan da yanabileceği için diğer ifadeler kesin değildir.)"
            },
            {
                "id": "fsiq_vci7", "index_code": "VCI", "type": "mcq",
                "domain": "Sözel Mantık (VCI)", "difficulty_label": "Zor",
                "irt_a": 1.5, "irt_b": 1.45, "weight": 2.3,
                "prompt": "Bir arkadaşın \"Bu takımdaki herkes her gün koşuyor.\" dedi ve bu sözün YANLIŞ olduğu ortaya çıktı.\nBuna göre aşağıdakilerden hangisi KESİN olarak doğrudur?",
                "visual": {"type": "none"},
                "options": [
                    {"key": "A", "text": "Takımda kimse koşmamaktadır."},
                    {"key": "B", "text": "Takımın yarısından fazlası koşmamaktadır."},
                    {"key": "C", "text": "Takımda her gün koşmayan en az bir kişi vardır."},
                    {"key": "D", "text": "Takımda sadece bir kişi koşmamaktadır."},
                ],
                "answer": "C",
                "explanation": "'Herkes yapıyor' cümlesinin yanlış olması için tek bir kişinin bile yapmaması yeterlidir. Yani kesin olarak bildiğimiz tek şey, her gün koşmayan en az bir kişi olduğudur."
            },
            {
                "id": "fsiq_vci8", "index_code": "VCI", "type": "mcq",
                "domain": "Sözel Mantık (VCI)", "difficulty_label": "Çok Zor",
                "irt_a": 1.55, "irt_b": 1.85, "weight": 2.6,
                "prompt": "İki kişi var: Mert ve Kerem. Biri hep doğru, diğeri hep yalan söylüyor olabilir (ya da ikisi de aynı türde olabilir).\nMert şöyle diyor: \"İkimizden en az biri hep yalan söyleyen biridir.\"\nBuna göre Mert ve Kerem kimdir?",
                "visual": {"type": "none"},
                "options": [
                    {"key": "A", "text": "İkisi de doğrucu"},
                    {"key": "B", "text": "Mert yalancı, Kerem doğrucu"},
                    {"key": "C", "text": "İkisi de yalancı"},
                    {"key": "D", "text": "Mert doğrucu, Kerem yalancı"},
                ],
                "answer": "D",
                "explanation": "Mert yalancı olsaydı, 'ikimizden en az biri yalancı' sözü DOĞRU çıkardı — ama yalancı doğru söyleyemez, çelişki! Demek ki Mert kesin doğrucu. Sözü doğru olduğuna göre diğer kişi yani Kerem yalancıdır."
            },

            # ==================== WMI (Çalışma Belleği - 8 Aşama) ====================
            {
                "id": "fsiq_wmi", "index_code": "WMI", "type": "digit_span",
                "domain": "Çalışma Belleği (WMI)", "difficulty_label": "İnteraktif (8 Tur)",
                "weight": 4.0,
                "prompt": "Ekranda 1'er saniye arayla çıkacak rakamları aklınızda tutun. İlk 4 turda gördüğünüz sırayla (DÜZDEN), son 4 turda sondan başa (TERSTEN) yazın.",
                "visual": {"type": "digit_span"},
                "trials": [
                    {"mode": "forward",  "digits": "4829",     "label": "Tur 1/8 — DÜZDEN yazın (4 rakam)"},
                    {"mode": "forward",  "digits": "71946",    "label": "Tur 2/8 — DÜZDEN yazın (5 rakam)"},
                    {"mode": "forward",  "digits": "395182",   "label": "Tur 3/8 — DÜZDEN yazın (6 rakam)"},
                    {"mode": "forward",  "digits": "8294715",  "label": "Tur 4/8 — DÜZDEN yazın (7 rakam)"},
                    {"mode": "backward", "digits": "592",      "label": "Tur 5/8 — TERSTEN yazın (3 rakam)"},
                    {"mode": "backward", "digits": "6294",     "label": "Tur 6/8 — TERSTEN yazın (4 rakam)"},
                    {"mode": "backward", "digits": "83715",    "label": "Tur 7/8 — TERSTEN yazın (5 rakam)"},
                    {"mode": "backward", "digits": "519462",   "label": "Tur 8/8 — TERSTEN yazın (6 rakam)"},
                ],
                "options": []
            },

            # ==================== PSI (İşlem Hızı - 60 sn) ====================
            {
                "id": "fsiq_psi", "index_code": "PSI", "type": "symbol_coding",
                "domain": "İşlem Hızı (PSI)", "difficulty_label": "60 Saniye Süreli",
                "weight": 4.0,
                "prompt": "60 saniye boyunca ekranda çıkan sembolün üstteki tabloda karşılık geldiği rakama (1–6) hızla dokunun veya klavyeden basın.",
                "visual": {"type": "symbol_coding"},
                "duration_sec": 60,
                "key_map": [
                    {"digit": "1", "symbol": "▲"},
                    {"digit": "2", "symbol": "●"},
                    {"digit": "3", "symbol": "■"},
                    {"digit": "4", "symbol": "◆"},
                    {"digit": "5", "symbol": "★"},
                    {"digit": "6", "symbol": "✚"},
                ],
                "options": []
            },
        ]
    },

    "ai-gf24": {
        "id": "ai-gf24",
        "is_full_iq": False,
        "badge": "AKIŞKAN ZEKA · 24 SORU",
        "title": "Venox Gf-24 — Akıcı Zeka Testi",
        "institution": "Özel Problem Çözme Bataryası (Matris · Sayı Tablosu · 3D · Mantık)",
        "metric_name": "Akıcı Zeka (Gf) Skoru (0–100)",
        "what_it_measures": (
            "Okul ezberine değil, tamamen ilk kez gördüğünüz problemlerin kuralını çözme gücünüze (<strong>Akıcı Zekâ</strong>) odaklanır. "
            "Doğrudan klinik IQ değil, 0–100 arası standart puan ve yüzdelik dilim verir."
        ),
        "short_desc": "24 soruluk kapsamlı problem çözme testi: görsel matrisler, sayı tabloları, 3D küpler ve mantık soruları.",
        "duration_minutes": 25,
        "ceiling_iq": 145,
        "floor_iq": 65,
        "sd": 15,
        "rules": [
            "Bu test doğrudan IQ değil, Akıcı Zeka (Gf) düzeyinizi 0–100 puan üzerinden ölçer.",
            "Toplam 24 soru ve 25 dakika süre vardır. Zorluk kolaydan zora doğru kademeli artar.",
            "Test bitiminde tüm soruların çözümlerini inceleyebilir ve sonuç belgenizi indirebilirsiniz."
        ],
        "questions": [
            # --- GÖRSEL MATRİS & ÖRÜNTÜ (6 Soru) ---
            {
                "id": "ai_m1", "domain": "Görsel Matris", "difficulty_label": "Kolay",
                "irt_a": 1.2, "irt_b": -1.3, "weight": 1.0,
                "prompt": "Her satırda şekil adedi soldan sağa artıyor. Soru işareti (?) yerine hangisi gelmelidir?",
                "visual": {
                    "type": "matrix3x3",
                    "cells": [
                        {"shape": "circle", "fill": "solid", "color": "#38bdf8", "count": 1},
                        {"shape": "circle", "fill": "solid", "color": "#38bdf8", "count": 2},
                        {"shape": "circle", "fill": "solid", "color": "#38bdf8", "count": 3},
                        {"shape": "square", "fill": "solid", "color": "#10b981", "count": 1},
                        {"shape": "square", "fill": "solid", "color": "#10b981", "count": 2},
                        {"shape": "square", "fill": "solid", "color": "#10b981", "count": 3},
                        {"shape": "triangle", "fill": "solid", "color": "#f59e0b", "count": 1},
                        {"shape": "triangle", "fill": "solid", "color": "#f59e0b", "count": 2},
                        None
                    ]
                },
                "options": [
                    {"key": "A", "cell": {"shape": "triangle", "fill": "outline", "color": "#f59e0b", "count": 3}},
                    {"key": "B", "cell": {"shape": "triangle", "fill": "solid", "color": "#f59e0b", "count": 3}},
                    {"key": "C", "cell": {"shape": "triangle", "fill": "solid", "color": "#38bdf8", "count": 3}},
                    {"key": "D", "cell": {"shape": "square", "fill": "solid", "color": "#f59e0b", "count": 3}},
                ],
                "answer": "B",
                "explanation": "Son satır sarı dolu üçgenlerden oluşuyor ve sayı 1, 2, 3 şeklinde artıyor. Bu yüzden 3 adet sarı dolu üçgen gelmelidir."
            },
            {
                "id": "ai_m2", "domain": "Görsel Matris", "difficulty_label": "Kolay-Orta",
                "irt_a": 1.3, "irt_b": -0.6, "weight": 1.2,
                "prompt": "Her satır ve sütunda 3 farklı şekil ve 3 farklı dolgu (dolu, boş, çizgili) birer kez bulunuyor. (?) hangisidir?",
                "visual": {
                    "type": "matrix3x3",
                    "cells": [
                        {"shape": "circle", "fill": "solid", "color": "#38bdf8"},
                        {"shape": "square", "fill": "outline", "color": "#38bdf8"},
                        {"shape": "triangle", "fill": "striped", "color": "#38bdf8"},
                        {"shape": "square", "fill": "striped", "color": "#38bdf8"},
                        {"shape": "triangle", "fill": "solid", "color": "#38bdf8"},
                        {"shape": "circle", "fill": "outline", "color": "#38bdf8"},
                        {"shape": "triangle", "fill": "outline", "color": "#38bdf8"},
                        {"shape": "circle", "fill": "striped", "color": "#38bdf8"},
                        None
                    ]
                },
                "options": [
                    {"key": "A", "cell": {"shape": "square", "fill": "outline", "color": "#38bdf8"}},
                    {"key": "B", "cell": {"shape": "square", "fill": "striped", "color": "#38bdf8"}},
                    {"key": "C", "cell": {"shape": "square", "fill": "solid", "color": "#38bdf8"}},
                    {"key": "D", "cell": {"shape": "circle", "fill": "solid", "color": "#38bdf8"}},
                ],
                "answer": "C",
                "explanation": "Son satırda eksik şekil kare, eksik dolgu türü ise içi dolu olandır. Sonuç içi dolu mavi kare olur."
            },
            {
                "id": "ai_m3", "domain": "Görsel Matris", "difficulty_label": "Orta",
                "irt_a": 1.35, "irt_b": 0.1, "weight": 1.5,
                "prompt": "Okun yönü ve altındaki nokta sayısı hem sağa hem aşağı düzenli değişiyor. (?) yerine hangisi gelir?",
                "visual": {
                    "type": "matrix3x3",
                    "cells": [
                        {"shape": "arrow", "rot": 0,   "color": "#38bdf8", "dots": 1},
                        {"shape": "arrow", "rot": 90,  "color": "#38bdf8", "dots": 2},
                        {"shape": "arrow", "rot": 180, "color": "#38bdf8", "dots": 3},
                        {"shape": "arrow", "rot": 90,  "color": "#10b981", "dots": 2},
                        {"shape": "arrow", "rot": 180, "color": "#10b981", "dots": 3},
                        {"shape": "arrow", "rot": 270, "color": "#10b981", "dots": 4},
                        {"shape": "arrow", "rot": 180, "color": "#a855f7", "dots": 3},
                        {"shape": "arrow", "rot": 270, "color": "#a855f7", "dots": 4},
                        None
                    ]
                },
                "options": [
                    {"key": "A", "cell": {"shape": "arrow", "rot": 90,  "color": "#a855f7", "dots": 5}},
                    {"key": "B", "cell": {"shape": "arrow", "rot": 0,   "color": "#a855f7", "dots": 4}},
                    {"key": "C", "cell": {"shape": "arrow", "rot": 270, "color": "#a855f7", "dots": 5}},
                    {"key": "D", "cell": {"shape": "arrow", "rot": 0,   "color": "#a855f7", "dots": 5}},
                ],
                "answer": "D",
                "explanation": "Son satır mor renkli; ok sola bakarken 90° saat yönünde dönünce yukarı bakar (0°) ve nokta sayısı 4'ten 5'e çıkar."
            },
            {
                "id": "ai_m4", "domain": "Görsel Matris", "difficulty_label": "Zor",
                "irt_a": 1.45, "irt_b": 0.9, "weight": 1.9,
                "prompt": "Her satırda ilk iki kutunun çizgileri birleşiyor; ikisinde birden olan ortak çizgiler siliniyor. (?) hangisidir?",
                "visual": {
                    "type": "matrix3x3",
                    "cells": [
                        {"segments": ["top", "right", "diag2"], "color": "#10b981"},
                        {"segments": ["right", "bottom", "diag2"], "color": "#10b981"},
                        {"segments": ["top", "bottom"], "color": "#10b981"},
                        {"segments": ["left", "bottom", "crossV"], "color": "#10b981"},
                        {"segments": ["left", "top", "crossH"], "color": "#10b981"},
                        {"segments": ["top", "bottom", "crossH", "crossV"], "color": "#10b981"},
                        {"segments": ["top", "bottom", "diag1", "crossH"], "color": "#10b981"},
                        {"segments": ["bottom", "right", "diag1"], "color": "#10b981"},
                        None
                    ]
                },
                "options": [
                    {"key": "A", "cell": {"segments": ["top", "right", "crossH"], "color": "#10b981"}},
                    {"key": "B", "cell": {"segments": ["top", "left", "crossH"], "color": "#10b981"}},
                    {"key": "C", "cell": {"segments": ["right", "diag1", "crossH"], "color": "#10b981"}},
                    {"key": "D", "cell": {"segments": ["top", "right", "diag1"], "color": "#10b981"}},
                ],
                "answer": "A",
                "explanation": "Son satırda alt kenar ve köşegen her iki kutuda da olduğu için birbirini götürür. Geriye üst kenar, sağ kenar ve orta yatay çizgi kalır."
            },
            {
                "id": "ai_m5", "domain": "Görsel Matris", "difficulty_label": "Zor",
                "irt_a": 1.5, "irt_b": 1.4, "weight": 2.3,
                "prompt": "Her satırda içteki şekil bir sonraki kutunun dış şekli oluyor. Aynı kural renkler için de geçerli. (?) hangisidir?",
                "visual": {
                    "type": "matrix3x3",
                    "cells": [
                        {"shape": "square",   "fill": "outline", "color": "#38bdf8", "inner": "circle",   "innerColor": "#f59e0b"},
                        {"shape": "circle",   "fill": "outline", "color": "#f59e0b", "inner": "triangle", "innerColor": "#10b981"},
                        {"shape": "triangle", "fill": "outline", "color": "#10b981", "inner": "square",   "innerColor": "#38bdf8"},
                        {"shape": "circle",   "fill": "outline", "color": "#10b981", "inner": "square",   "innerColor": "#a855f7"},
                        {"shape": "square",   "fill": "outline", "color": "#a855f7", "inner": "triangle", "innerColor": "#38bdf8"},
                        {"shape": "triangle", "fill": "outline", "color": "#38bdf8", "inner": "circle",   "innerColor": "#10b981"},
                        {"shape": "triangle", "fill": "outline", "color": "#f59e0b", "inner": "circle",   "innerColor": "#38bdf8"},
                        {"shape": "circle",   "fill": "outline", "color": "#38bdf8", "inner": "square",   "innerColor": "#a855f7"},
                        None
                    ]
                },
                "options": [
                    {"key": "A", "cell": {"shape": "square",   "fill": "outline", "color": "#a855f7", "inner": "triangle", "innerColor": "#38bdf8"}},
                    {"key": "B", "cell": {"shape": "square",   "fill": "outline", "color": "#f59e0b", "inner": "triangle", "innerColor": "#a855f7"}},
                    {"key": "C", "cell": {"shape": "square",   "fill": "outline", "color": "#a855f7", "inner": "triangle", "innerColor": "#f59e0b"}},
                    {"key": "D", "cell": {"shape": "triangle", "fill": "outline", "color": "#a855f7", "inner": "square",   "innerColor": "#f59e0b"}},
                ],
                "answer": "C",
                "explanation": "Son satırın 2. kutusunda içeride mor kare var, o halde 3. kutunun dışı mor kare olur. İlk kutunun dışındaki sarı üçgen de 3. kutunun içine geçer."
            },
            {
                "id": "ai_m6", "domain": "Görsel Matris", "difficulty_label": "Çok Zor",
                "irt_a": 1.6, "irt_b": 1.9, "weight": 2.8,
                "prompt": "3×3 ızgaradaki mavi kareler sağa geçerken her satırda 1 adım sağa kayıyor (en sağdaki en sola dönüyor). (?) hangisidir?",
                "visual": {
                    "type": "matrix3x3",
                    "cells": [
                        {"grid3": [1,0,0, 0,1,0, 0,0,1], "color": "#38bdf8"},
                        {"grid3": [0,1,0, 0,0,1, 1,0,0], "color": "#38bdf8"},
                        {"grid3": [0,0,1, 1,0,0, 0,1,0], "color": "#38bdf8"},
                        {"grid3": [1,1,0, 0,0,0, 0,0,1], "color": "#38bdf8"},
                        {"grid3": [0,1,1, 0,0,0, 1,0,0], "color": "#38bdf8"},
                        {"grid3": [1,0,1, 0,0,0, 0,1,0], "color": "#38bdf8"},
                        {"grid3": [1,0,0, 1,0,0, 0,1,0], "color": "#38bdf8"},
                        {"grid3": [0,1,0, 0,1,0, 0,0,1], "color": "#38bdf8"},
                        None
                    ]
                },
                "options": [
                    {"key": "A", "cell": {"grid3": [0,0,1, 1,0,0, 1,0,0], "color": "#38bdf8"}},
                    {"key": "B", "cell": {"grid3": [1,0,0, 0,0,1, 0,0,1], "color": "#38bdf8"}},
                    {"key": "C", "cell": {"grid3": [0,0,1, 0,1,0, 1,0,0], "color": "#38bdf8"}},
                    {"key": "D", "cell": {"grid3": [0,0,1, 0,0,1, 1,0,0], "color": "#38bdf8"}},
                ],
                "answer": "D",
                "explanation": "Son satırın 2. kutusunda üst iki sıradaki ortadaki kareler 1 adım sağa kayarak sağ sütuna geçer; alttaki sağ köşedeki kare ise başa dönerek sol alt köşeye gelir."
            },

            # --- SAYISAL ÖRÜNTÜ & SAYI TABLOSU (6 Soru) ---
            {
                "id": "ai_n1", "domain": "Sayısal Örüntüler", "difficulty_label": "Kolay",
                "irt_a": 1.2, "irt_b": -1.2, "weight": 1.0,
                "prompt": "Aşağıdaki sayı dizisinde soru işareti (?) yerine hangi sayı gelmelidir?\n\n3,  7,  13,  21,  31,  ?",
                "visual": {"type": "none"},
                "options": [
                    {"key": "A", "text": "41"},
                    {"key": "B", "text": "43"},
                    {"key": "C", "text": "45"},
                    {"key": "D", "text": "39"},
                ],
                "answer": "B",
                "explanation": "Sayılar arasındaki artış sırayla +4, +6, +8, +10 şeklinde ikişer artıyor. Sıradaki artış +12 olacağından 31 + 12 = 43 olur."
            },
            {
                "id": "ai_n2", "domain": "Sayısal Örüntüler", "difficulty_label": "Kolay-Orta",
                "irt_a": 1.25, "irt_b": -0.5, "weight": 1.2,
                "prompt": "Bu dizide iki ayrı kural bir atlayarak ilerliyor. (?) yerine hangi sayı gelmelidir?\n\n2,  5,  4,  10,  8,  15,  16,  ?",
                "visual": {"type": "none"},
                "options": [
                    {"key": "A", "text": "20"},
                    {"key": "B", "text": "18"},
                    {"key": "C", "text": "24"},
                    {"key": "D", "text": "32"},
                ],
                "answer": "A",
                "explanation": "1., 3., 5., 7. sayılar 2 katına çıkıyor (2, 4, 8, 16). 2., 4., 6., 8. sayılar ise 5'er artıyor (5, 10, 15, 20)."
            },
            {
                "id": "ai_n3", "domain": "Sayısal Örüntüler", "difficulty_label": "Orta",
                "irt_a": 1.35, "irt_b": 0.15, "weight": 1.5,
                "prompt": "Tablodaki her satırda sayılar aynı kuralla hesaplanmıştır. Soru işareti (?) yerine hangi sayı gelmelidir?",
                "visual": {
                    "type": "numgrid",
                    "cells": ["4", "3", "14", "6", "5", "22", "7", "4", "?"]
                },
                "options": [
                    {"key": "A", "text": "20"},
                    {"key": "B", "text": "24"},
                    {"key": "C", "text": "22"},
                    {"key": "D", "text": "26"},
                ],
                "answer": "C",
                "explanation": "Her satırda ilk iki sayının toplamı 2 ile çarpılıyor: (4+3)×2 = 14, (6+5)×2 = 22. Son satırda (7+4)×2 = 22 olur."
            },
            {
                "id": "ai_n4", "domain": "Sayısal Örüntüler", "difficulty_label": "Zor",
                "irt_a": 1.4, "irt_b": 0.85, "weight": 1.9,
                "prompt": "Sayı dizisindeki kuralı bulun. (?) yerine hangi sayı gelmelidir?\n\n2,  6,  14,  30,  62,  ?",
                "visual": {"type": "none"},
                "options": [
                    {"key": "A", "text": "124"},
                    {"key": "B", "text": "128"},
                    {"key": "C", "text": "122"},
                    {"key": "D", "text": "126"},
                ],
                "answer": "D",
                "explanation": "Her sayı 2 ile çarpılıp 2 ekleniyor (veya artışlar +4, +8, +16, +32, +64). 62 × 2 + 2 = 126."
            },
            {
                "id": "ai_n5", "domain": "Sayısal Örüntüler", "difficulty_label": "Zor",
                "irt_a": 1.5, "irt_b": 1.4, "weight": 2.3,
                "prompt": "Sayı dizisinde soru işareti (?) yerine hangi sayı gelmelidir?\n\n1,  2,  6,  15,  31,  56,  ?",
                "visual": {"type": "none"},
                "options": [
                    {"key": "A", "text": "81"},
                    {"key": "B", "text": "90"},
                    {"key": "C", "text": "92"},
                    {"key": "D", "text": "96"},
                ],
                "answer": "C",
                "explanation": "Sayılar arasındaki farklar tam kare sayılardır: +1 (1²), +4 (2²), +9 (3²), +16 (4²), +25 (5²). Sıradaki fark +36 (6²) olduğu için 56 + 36 = 92 olur."
            },
            {
                "id": "ai_n6", "domain": "Sayısal Örüntüler", "difficulty_label": "Çok Zor",
                "irt_a": 1.6, "irt_b": 1.9, "weight": 2.8,
                "prompt": "Sayı dizisinde soru işareti (?) yerine hangi sayı gelmelidir?\n\n0,  6,  24,  60,  120,  ?",
                "visual": {"type": "none"},
                "options": [
                    {"key": "A", "text": "210"},
                    {"key": "B", "text": "180"},
                    {"key": "C", "text": "216"},
                    {"key": "D", "text": "240"},
                ],
                "answer": "A",
                "explanation": "Her terim n³ − n kuralıyla üretiliyor: 1³−1=0, 2³−2=6, 3³−3=24, 4³−4=60, 5³−5=120. Sıradaki 6³ − 6 = 216 − 6 = 210 olur."
            },

            # --- 3D UZAMSAL DÖNDÜRME (6 Soru) ---
            {
                "id": "ai_s1", "domain": "3D Uzamsal", "difficulty_label": "Kolay",
                "irt_a": 1.2, "irt_b": -1.0, "weight": 1.0,
                "prompt": "Üstteki küpün 6 yüzünde farklı semboller var. Bu küp çevrildiğinde hangisi AYNI küp olabilir?",
                "visual": {"type": "cube3d", "ref": {"top": "circle", "left": "square", "right": "triangle"}},
                "options": [
                    {"key": "A", "cube": {"top": "circle", "left": "triangle", "right": "square"}},
                    {"key": "B", "cube": {"top": "square", "left": "triangle", "right": "circle"}},
                    {"key": "C", "cube": {"top": "triangle", "left": "square", "right": "circle"}},
                    {"key": "D", "cube": {"top": "square", "left": "circle", "right": "triangle"}},
                ],
                "answer": "B",
                "explanation": "Üst → sağ → sol sırası saat yönünde 'Daire → Üçgen → Kare' şeklindedir. Aynı döngüyü bozmadan koruyan tek küp 'Üst: Kare, Sağ: Daire, Sol: Üçgen' olandır."
            },
            {
                "id": "ai_s2", "domain": "3D Uzamsal", "difficulty_label": "Kolay-Orta",
                "irt_a": 1.3, "irt_b": -0.3, "weight": 1.3,
                "prompt": "Aşağıdakilerden hangisi üstteki küpün döndürülmüş halidir?",
                "visual": {"type": "cube3d", "ref": {"top": "ring", "left": "triangle", "right": "hex"}},
                "options": [
                    {"key": "A", "cube": {"top": "hex", "left": "triangle", "right": "ring"}},
                    {"key": "B", "cube": {"top": "triangle", "left": "ring", "right": "hex"}},
                    {"key": "C", "cube": {"top": "hex", "left": "ring", "right": "triangle"}},
                    {"key": "D", "cube": {"top": "ring", "left": "hex", "right": "triangle"}},
                ],
                "answer": "C",
                "explanation": "Saat yönünde (üst → sağ → sol) sıralama 'Halka → Altıgen → Üçgen'dir. Doğru küpte 'Üst: Altıgen, Sağ: Üçgen, Sol: Halka' aynı sırayı korur."
            },
            {
                "id": "ai_s3", "domain": "3D Uzamsal", "difficulty_label": "Orta",
                "irt_a": 1.35, "irt_b": 0.3, "weight": 1.6,
                "prompt": "Tüm yüzleri farklı olan üstteki küp döndürüldüğünde hangisi kesinlikle AYNI küptür?",
                "visual": {"type": "cube3d", "ref": {"top": "hex", "left": "dot3", "right": "ring"}},
                "options": [
                    {"key": "A", "cube": {"top": "ring", "left": "dot3", "right": "hex"}},
                    {"key": "B", "cube": {"top": "hex", "left": "ring", "right": "dot3"}},
                    {"key": "C", "cube": {"top": "dot3", "left": "hex", "right": "ring"}},
                    {"key": "D", "cube": {"top": "dot3", "left": "ring", "right": "hex"}},
                ],
                "answer": "D",
                "explanation": "Saat yönü döngüsü 'Altıgen → Halka → 3 Nokta'dır. Doğru küp 'Üst: 3 Nokta, Sağ: Altıgen, Sol: Halka' ile aynı köşe düzenini verir."
            },
            {
                "id": "ai_s4", "domain": "3D Uzamsal", "difficulty_label": "Zor",
                "irt_a": 1.45, "irt_b": 1.0, "weight": 2.0,
                "prompt": "Bir zarın karşılıklı yüzleri (1–6), (2–5) ve (3–4)'tür. Üstte 1, solda 2, sağda 3 görünüyorsa bu zar çevrildiğinde hangisi ASLA görünemez?",
                "visual": {"type": "none"},
                "options": [
                    {"key": "A", "text": "Üstte 4, solda 2, sağda 6"},
                    {"key": "B", "text": "Üstte 6, solda 3, sağda 2"},
                    {"key": "C", "text": "Üstte 2, solda 3, sağda 1"},
                    {"key": "D", "text": "Üstte 3, solda 1, sağda 2"},
                ],
                "answer": "A",
                "explanation": "1-2-3 köşesi (üst=1, sol=2, sağ=3) sabit bir yönelime sahiptir. Zar çevrilerek 4 üste ve 2 sola getirildiğinde sağ yüz 1 olmalıdır, 6 olamaz; bu yüzden 'Üstte 4, solda 2, sağda 6' asla görünemez."
            },
            {
                "id": "ai_s5", "domain": "3D Uzamsal", "difficulty_label": "Zor",
                "irt_a": 1.5, "irt_b": 1.45, "weight": 2.3,
                "prompt": "3×3×3 boyutunda (27 küçük küplük) bir küpün tüm dış yüzeyi maviye boyanıp küçük küplere ayrılıyor. Tam olarak 2 yüzü mavi olan kaç küçük küp vardır?",
                "visual": {"type": "none"},
                "options": [
                    {"key": "A", "text": "6"},
                    {"key": "B", "text": "8"},
                    {"key": "C", "text": "12"},
                    {"key": "D", "text": "16"},
                ],
                "answer": "C",
                "explanation": "Köşelerdeki 8 küpün 3 yüzü boyalıdır. Yalnızca 2 yüzü boyalı olanlar 12 kenarın ortasındaki küplerdir; her kenarda 1 tane olduğundan toplam 12 tanedir."
            },
            {
                "id": "ai_s6", "domain": "3D Uzamsal", "difficulty_label": "Çok Zor",
                "irt_a": 1.6, "irt_b": 1.9, "weight": 2.8,
                "prompt": "4×4×4 boyutunda (64 küçük küplük) bir küpün sadece 4 yan yüzeyi boyanıyor (alt ve üst yüzler BOYANMIYOR). Parçalandığında HİÇ boyanmamış kaç küçük küp çıkar?",
                "visual": {"type": "none"},
                "options": [
                    {"key": "A", "text": "8"},
                    {"key": "B", "text": "16"},
                    {"key": "C", "text": "12"},
                    {"key": "D", "text": "24"},
                ],
                "answer": "B",
                "explanation": "Her katmanda dış çerçeve boyanır, ortadaki 2×2 = 4 küp boyasız kalır. Alt ve üst yüzler boyanmadığı için 4 katmanın tamamında bu 4'er küp boyasızdır: 4 × 4 = 16."
            },

            # --- SÖZEL & GÜNLÜK MANTIK (6 Soru - CCI-4 ile çakışmasız!) ---
            {
                "id": "ai_v1", "domain": "Mantıksal Çıkarım", "difficulty_label": "Kolay",
                "irt_a": 1.2, "irt_b": -1.1, "weight": 1.0,
                "prompt": "Ali, Burak'tan uzun; Can, Deniz'den kısa; Burak ise Deniz'den uzundur.\nBu dört kişiden en kısa olanı kimdir?",
                "visual": {"type": "none"},
                "options": [
                    {"key": "A", "text": "Ali"},
                    {"key": "B", "text": "Burak"},
                    {"key": "C", "text": "Deniz"},
                    {"key": "D", "text": "Can"},
                ],
                "answer": "D",
                "explanation": "Uzundan kısaya sıralama: Ali > Burak > Deniz > Can. En kısa olan Can'dır."
            },
            {
                "id": "ai_v2", "domain": "Mantıksal Çıkarım", "difficulty_label": "Kolay-Orta",
                "irt_a": 1.3, "irt_b": -0.4, "weight": 1.2,
                "prompt": "Bir çantanın fiyatı bir cüzdanın fiyatının 3 katıdır. İkisi birlikte 480 TL tutuyorsa cüzdan kaç TL'dir?",
                "visual": {"type": "none"},
                "options": [
                    {"key": "A", "text": "120 TL"},
                    {"key": "B", "text": "160 TL"},
                    {"key": "C", "text": "90 TL"},
                    {"key": "D", "text": "140 TL"},
                ],
                "answer": "A",
                "explanation": "Cüzdana 1 kat dersek çanta 3 kat olur; toplam 4 kat = 480 TL. 480 ÷ 4 = 120 TL."
            },
            {
                "id": "ai_v3", "domain": "Mantıksal Çıkarım", "difficulty_label": "Orta",
                "irt_a": 1.35, "irt_b": 0.2, "weight": 1.5,
                "prompt": "\"Yağmur yağarsa sokaklar ıslanır.\" cümlesi kesin doğruysa aşağıdakilerden hangisi kesin doğrudur?",
                "visual": {"type": "none"},
                "options": [
                    {"key": "A", "text": "Sokaklar ıslaksa kesin yağmur yağmıştır."},
                    {"key": "B", "text": "Yağmur yağmazsa sokaklar hiç ıslanmaz."},
                    {"key": "C", "text": "Sokaklar kuruysa yağmur yağmamıştır."},
                    {"key": "D", "text": "Sokaklar kuruysa yağmur yağıyor olabilir."},
                ],
                "answer": "C",
                "explanation": "Yağmur yağsaydı sokaklar mutlaka ıslanacaktı. Sokaklar kuru olduğuna göre yağmur yağmamıştır."
            },
            {
                "id": "ai_v4", "domain": "Mantıksal Çıkarım", "difficulty_label": "Zor",
                "irt_a": 1.45, "irt_b": 0.9, "weight": 1.9,
                "prompt": "Üç kutudan (Altın, Gümüş, Bronz) sadece BİRİNDE ödül var. Kutulardaki şu 3 nottan YALNIZCA BİRİ doğru:\n• Altın: \"Ödül bende.\"\n• Gümüş: \"Ödül bende değil.\"\n• Bronz: \"Ödül Altın kutuda değil.\"\nÖdül hangi kutudadır?",
                "visual": {"type": "none"},
                "options": [
                    {"key": "A", "text": "Altın"},
                    {"key": "B", "text": "Gümüş"},
                    {"key": "C", "text": "Bronz"},
                    {"key": "D", "text": "Belirlenemez"},
                ],
                "answer": "B",
                "explanation": "Ödül Gümüş kutudaysa: Altın yanlış, Gümüş yanlış, sadece Bronz ('Altında değil') doğru olur. Tam 1 doğru şartını sağlayan tek durum budur."
            },
            {
                "id": "ai_v5", "domain": "Mantıksal Çıkarım", "difficulty_label": "Zor",
                "irt_a": 1.5, "irt_b": 1.4, "weight": 2.3,
                "prompt": "Beş koşucu (A, B, C, D, E) yarışı farklı sıralarda bitiriyor:\n• A, hem B'den hem E'den önce bitirdi.\n• D, E'nin hemen arkasında bitirdi.\n• C, B'den sonra bitirdi.\nYarışı 1. (birinci) bitiren kimdir?",
                "visual": {"type": "none"},
                "options": [
                    {"key": "A", "text": "B"},
                    {"key": "B", "text": "C"},
                    {"key": "C", "text": "A"},
                    {"key": "D", "text": "E"},
                ],
                "answer": "C",
                "explanation": "B ve E, A'dan sonra; D, E'den sonra; C, B'den sonra bitirmiştir. Yani B, C, D ve E'nin tamamı A'dan sonra geldiğine göre 1. kesinlikle A'dır."
            },
            {
                "id": "ai_v6", "domain": "Mantıksal Çıkarım", "difficulty_label": "Çok Zor",
                "irt_a": 1.6, "irt_b": 1.9, "weight": 2.8,
                "prompt": "Bir satranç turnuvasında 6 kişi var ve herkes diğer herkesle tam 1 kez maç yapıyor. Turnuvada toplam kaç maç oynanır?",
                "visual": {"type": "none"},
                "options": [
                    {"key": "A", "text": "12"},
                    {"key": "B", "text": "18"},
                    {"key": "C", "text": "30"},
                    {"key": "D", "text": "15"},
                ],
                "answer": "D",
                "explanation": "Her kişi diğer 5 kişiyle oynar (6 × 5 = 30), ancak her maç 2 kişi arasında olduğundan aynı maçı iki kez saymamak için 2'ye böleriz: 30 ÷ 2 = 15 maç."
            },
        ]
    },

    "icar-16": {
        "id": "icar-16",
        "is_full_iq": False,
        "badge": "AKADEMİK · 16 SORU",
        "title": "ICAR-16 — Genel Bilişsel Yetenek",
        "institution": "Northwestern Üniversitesi / SAPA Açık Kaynak Mimarisi",
        "metric_name": "Genel Yetenek (g) Skoru (0–100)",
        "what_it_measures": (
            "Matris, sayı-harf dizisi, günlük mantık ve 3D döndürme alanlarından 4'er soru sorarak genel problem çözme gücünüzü (<strong>g-Faktörü</strong>) 0–100 ölçeğinde ölçer."
        ),
        "short_desc": "4 farklı alandan 4'er soru (toplam 16 soru). Dengeli ve hızlı genel bilişsel yetenek taraması.",
        "duration_minutes": 20,
        "ceiling_iq": 138,
        "floor_iq": 68,
        "sd": 15,
        "rules": [
            "4 eşit bölümden toplam 16 soru içerir ve süresi 20 dakikadır.",
            "Doğrudan klinik IQ değil, 0–100 standart genel bilişsel yetenek puanı verir.",
            "Test bitiminde tüm cevaplarınızı ve çözüm açıklamalarını görebilirsiniz."
        ],
        "questions": [
            # 4 Matrix
            {
                "id": "icar_m1", "domain": "Görsel Matris", "difficulty_label": "Kolay",
                "irt_a": 1.2, "irt_b": -1.2, "weight": 1.0,
                "prompt": "Her satırda şekil sayısı 1 artıyor, renk ve dolgu sabit kalıyor. (?) yerine hangisi gelir?",
                "visual": {
                    "type": "matrix3x3",
                    "cells": [
                        {"shape": "diamond", "fill": "solid", "color": "#38bdf8", "count": 1},
                        {"shape": "diamond", "fill": "solid", "color": "#38bdf8", "count": 2},
                        {"shape": "diamond", "fill": "solid", "color": "#38bdf8", "count": 3},
                        {"shape": "circle",  "fill": "outline", "color": "#a855f7", "count": 1},
                        {"shape": "circle",  "fill": "outline", "color": "#a855f7", "count": 2},
                        {"shape": "circle",  "fill": "outline", "color": "#a855f7", "count": 3},
                        {"shape": "square",  "fill": "striped", "color": "#10b981", "count": 1},
                        {"shape": "square",  "fill": "striped", "color": "#10b981", "count": 2},
                        None
                    ]
                },
                "options": [
                    {"key": "A", "cell": {"shape": "square", "fill": "solid",   "color": "#10b981", "count": 3}},
                    {"key": "B", "cell": {"shape": "square", "fill": "striped", "color": "#10b981", "count": 3}},
                    {"key": "C", "cell": {"shape": "square", "fill": "outline", "color": "#10b981", "count": 3}},
                    {"key": "D", "cell": {"shape": "square", "fill": "striped", "color": "#38bdf8", "count": 3}},
                ],
                "answer": "B",
                "explanation": "Son satır yeşil çizgili karelerden oluşuyor ve sayı 1, 2, 3 diye artıyor. Sonuç 3 adet yeşil çizgili karedir."
            },
            {
                "id": "icar_m2", "domain": "Görsel Matris", "difficulty_label": "Orta",
                "irt_a": 1.3, "irt_b": -0.2, "weight": 1.3,
                "prompt": "Her satırda ok sağa doğru giderken saat yönünde 90° dönüyor. (?) yerine hangisi gelmelidir?",
                "visual": {
                    "type": "matrix3x3",
                    "cells": [
                        {"shape": "arrow", "rot": 0,   "color": "#f59e0b", "dots": 1},
                        {"shape": "arrow", "rot": 90,  "color": "#f59e0b", "dots": 1},
                        {"shape": "arrow", "rot": 180, "color": "#f59e0b", "dots": 1},
                        {"shape": "arrow", "rot": 180, "color": "#38bdf8", "dots": 2},
                        {"shape": "arrow", "rot": 270, "color": "#38bdf8", "dots": 2},
                        {"shape": "arrow", "rot": 0,   "color": "#38bdf8", "dots": 2},
                        {"shape": "arrow", "rot": 90,  "color": "#10b981", "dots": 3},
                        {"shape": "arrow", "rot": 180, "color": "#10b981", "dots": 3},
                        None
                    ]
                },
                "options": [
                    {"key": "A", "cell": {"shape": "arrow", "rot": 0,   "color": "#10b981", "dots": 3}},
                    {"key": "B", "cell": {"shape": "arrow", "rot": 270, "color": "#10b981", "dots": 2}},
                    {"key": "C", "cell": {"shape": "arrow", "rot": 270, "color": "#10b981", "dots": 3}},
                    {"key": "D", "cell": {"shape": "arrow", "rot": 90,  "color": "#10b981", "dots": 3}},
                ],
                "answer": "C",
                "explanation": "Son satır yeşil ve 3 noktalı. Ok sağa (90°) → aşağı (180°) döndüğüne göre sıradaki adım sola (270°) bakmalıdır."
            },
            {
                "id": "icar_m3", "domain": "Görsel Matris", "difficulty_label": "Zor",
                "irt_a": 1.4, "irt_b": 0.7, "weight": 1.8,
                "prompt": "Her satırda ilk iki kutunun çizgileri birleştiriliyor; ikisinde de ortak olan çizgiler siliniyor. (?) hangisidir?",
                "visual": {
                    "type": "matrix3x3",
                    "cells": [
                        {"segments": ["top", "right"], "color": "#10b981"},
                        {"segments": ["right", "bottom"], "color": "#10b981"},
                        {"segments": ["top", "bottom"], "color": "#10b981"},
                        {"segments": ["left", "diag1", "crossH"], "color": "#10b981"},
                        {"segments": ["left", "crossH", "crossV"], "color": "#10b981"},
                        {"segments": ["diag1", "crossV"], "color": "#10b981"},
                        {"segments": ["top", "left", "bottom", "diag2"], "color": "#10b981"},
                        {"segments": ["top", "bottom", "right"], "color": "#10b981"},
                        None
                    ]
                },
                "options": [
                    {"key": "A", "cell": {"segments": ["left", "right", "diag1"], "color": "#10b981"}},
                    {"key": "B", "cell": {"segments": ["top", "left", "right"], "color": "#10b981"}},
                    {"key": "C", "cell": {"segments": ["left", "bottom", "diag2"], "color": "#10b981"}},
                    {"key": "D", "cell": {"segments": ["left", "right", "diag2"], "color": "#10b981"}},
                ],
                "answer": "D",
                "explanation": "Son satırda üst ve alt kenarlar iki kutuda da ortak olduğu için silinir. Geriye sol kenar, sağ kenar ve çapraz çizgi kalır."
            },
            {
                "id": "icar_m4", "domain": "Görsel Matris", "difficulty_label": "Çok Zor",
                "irt_a": 1.5, "irt_b": 1.5, "weight": 2.4,
                "prompt": "3×3 ızgaradaki mor kareler sağa geçerken 1 adım sağa, aşağı geçerken 1 adım aşağı kayıyor (sona gelince başa dönüyor). (?) hangisidir?",
                "visual": {
                    "type": "matrix3x3",
                    "cells": [
                        {"grid3": [1,0,0, 0,0,0, 0,0,1], "color": "#a855f7"},
                        {"grid3": [0,1,0, 0,0,0, 1,0,0], "color": "#a855f7"},
                        {"grid3": [0,0,1, 0,0,0, 0,1,0], "color": "#a855f7"},
                        {"grid3": [0,0,1, 1,0,0, 0,0,0], "color": "#a855f7"},
                        {"grid3": [1,0,0, 0,1,0, 0,0,0], "color": "#a855f7"},
                        {"grid3": [0,1,0, 0,0,1, 0,0,0], "color": "#a855f7"},
                        {"grid3": [0,0,0, 0,0,1, 1,0,0], "color": "#a855f7"},
                        {"grid3": [0,0,0, 1,0,0, 0,1,0], "color": "#a855f7"},
                        None
                    ]
                },
                "options": [
                    {"key": "A", "cell": {"grid3": [0,0,0, 0,1,0, 0,0,1], "color": "#a855f7"}},
                    {"key": "B", "cell": {"grid3": [0,0,1, 0,1,0, 0,0,0], "color": "#a855f7"}},
                    {"key": "C", "cell": {"grid3": [0,0,0, 0,0,1, 0,1,0], "color": "#a855f7"}},
                    {"key": "D", "cell": {"grid3": [0,1,0, 0,0,0, 0,0,1], "color": "#a855f7"}},
                ],
                "answer": "A",
                "explanation": "Son satırın 2. kutusundaki iki kareyi 1'er adım sağa kaydırırsak ortadaki kare tam merkeze, alttaki orta kare ise sağ alt köşeye geçer."
            },

            # 4 Letter & Number Series
            {
                "id": "icar_ln1", "domain": "Harf-Sayı Serileri", "difficulty_label": "Kolay",
                "irt_a": 1.2, "irt_b": -1.1, "weight": 1.0,
                "prompt": "Sıradaki sayı hangisidir?\n\n4,  9,  16,  25,  36,  ?",
                "visual": {"type": "none"},
                "options": [
                    {"key": "A", "text": "42"},
                    {"key": "B", "text": "47"},
                    {"key": "C", "text": "49"},
                    {"key": "D", "text": "64"},
                ],
                "answer": "C",
                "explanation": "Sayılar sırayla 2², 3², 4², 5², 6²'dir. Sıradaki 7² = 49 olur."
            },
            {
                "id": "icar_ln2", "domain": "Harf-Sayı Serileri", "difficulty_label": "Orta",
                "irt_a": 1.3, "irt_b": -0.1, "weight": 1.3,
                "prompt": "İngiliz alfabesine göre (A, B, C, ... Z) sıradaki harf hangisidir?\n\nB,  D,  G,  K,  P,  ?",
                "visual": {"type": "none"},
                "options": [
                    {"key": "A", "text": "U"},
                    {"key": "B", "text": "V"},
                    {"key": "C", "text": "W"},
                    {"key": "D", "text": "X"},
                ],
                "answer": "B",
                "explanation": "Harfler arası mesafe 1 artarak ilerliyor: B(+2)→D(+3)→G(+4)→K(+5)→P(+6)→V."
            },
            {
                "id": "icar_ln3", "domain": "Harf-Sayı Serileri", "difficulty_label": "Zor",
                "irt_a": 1.4, "irt_b": 0.8, "weight": 1.8,
                "prompt": "Sıradaki sayı hangisidir?\n\n3,  5,  9,  17,  33,  ?",
                "visual": {"type": "none"},
                "options": [
                    {"key": "A", "text": "57"},
                    {"key": "B", "text": "63"},
                    {"key": "C", "text": "67"},
                    {"key": "D", "text": "65"},
                ],
                "answer": "D",
                "explanation": "Artış miktarı her adımda ikiye katlanıyor: +2, +4, +8, +16, +32. 33 + 32 = 65."
            },
            {
                "id": "icar_ln4", "domain": "Harf-Sayı Serileri", "difficulty_label": "Çok Zor",
                "irt_a": 1.5, "irt_b": 1.5, "weight": 2.4,
                "prompt": "Sıradaki sayı hangisidir?\n\n1,  4,  10,  22,  46,  ?",
                "visual": {"type": "none"},
                "options": [
                    {"key": "A", "text": "94"},
                    {"key": "B", "text": "92"},
                    {"key": "C", "text": "90"},
                    {"key": "D", "text": "96"},
                ],
                "answer": "A",
                "explanation": "Her sayı 2 ile çarpılıp 2 ekleniyor: 46 × 2 + 2 = 94."
            },

            # 4 Verbal / Everyday Reasoning
            {
                "id": "icar_vr1", "domain": "Günlük Mantık", "difficulty_label": "Kolay",
                "irt_a": 1.2, "irt_b": -1.1, "weight": 1.0,
                "prompt": "24 saatlik dijital saat şu an 03:00'ı gösteriyor. Tam 38 saat geçerse saat kaçı gösterir?",
                "visual": {"type": "none"},
                "options": [
                    {"key": "A", "text": "15:00"},
                    {"key": "B", "text": "17:00"},
                    {"key": "C", "text": "19:00"},
                    {"key": "D", "text": "13:00"},
                ],
                "answer": "B",
                "explanation": "24 saat geçince tekrar 03:00 olur. Kalan 14 saati eklersek 03:00 + 14 saat = 17:00."
            },
            {
                "id": "icar_vr2", "domain": "Günlük Mantık", "difficulty_label": "Orta",
                "irt_a": 1.3, "irt_b": 0.0, "weight": 1.3,
                "prompt": "Bir duvar saatinde saat tam 15:00 olduğunda akrep ile yelkovan arasındaki küçük açı kaç derecedir?",
                "visual": {"type": "none"},
                "options": [
                    {"key": "A", "text": "60°"},
                    {"key": "B", "text": "75°"},
                    {"key": "C", "text": "90°"},
                    {"key": "D", "text": "120°"},
                ],
                "answer": "C",
                "explanation": "Saat 12'den 3'e kadar dairenin tam çeyreği (360° ÷ 4 = 90°) bulunur."
            },
            {
                "id": "icar_vr3", "domain": "Günlük Mantık", "difficulty_label": "Zor",
                "irt_a": 1.4, "irt_b": 0.9, "weight": 1.8,
                "prompt": "Bir göldeki nilüfer her gün kapladığı alanı 2 katına çıkarıyor. Gölün tamamını 48 günde kaplıyorsa, yarısını kaç günde kaplamıştır?",
                "visual": {"type": "none"},
                "options": [
                    {"key": "A", "text": "24"},
                    {"key": "B", "text": "36"},
                    {"key": "C", "text": "46"},
                    {"key": "D", "text": "47"},
                ],
                "answer": "D",
                "explanation": "Her gün 2 katına çıktığı için 48. günde tamamı doluyorsa, bundan bir gün önce yani 47. günde tam yarısı dolu demektir."
            },
            {
                "id": "icar_vr4", "domain": "Günlük Mantık", "difficulty_label": "Çok Zor",
                "irt_a": 1.5, "irt_b": 1.5, "weight": 2.4,
                "prompt": "5 makine, 5 parçayı toplam 5 dakikada üretiyor. Aynı hızda çalışan 100 makine, 100 parçayı kaç dakikada üretir?",
                "visual": {"type": "none"},
                "options": [
                    {"key": "A", "text": "5"},
                    {"key": "B", "text": "1"},
                    {"key": "C", "text": "20"},
                    {"key": "D", "text": "100"},
                ],
                "answer": "A",
                "explanation": "5 makine aynı anda çalışıp 5 dakikada 5 parça üretiyorsa, 1 makine 1 parçayı 5 dakikada üretir. Dolayısıyla 100 makine aynı anda 100 parçayı yine 5 dakikada üretir."
            },

            # 4 3D Rotation
            {
                "id": "icar_r1", "domain": "3D Küp Döndürme", "difficulty_label": "Kolay",
                "irt_a": 1.2, "irt_b": -0.8, "weight": 1.0,
                "prompt": "Aşağıdakilerden hangisi üstteki küpün döndürülmüş hali olabilir?",
                "visual": {"type": "cube3d", "ref": {"top": "triangle", "left": "circle", "right": "square"}},
                "options": [
                    {"key": "A", "cube": {"top": "square", "left": "circle", "right": "triangle"}},
                    {"key": "B", "cube": {"top": "square", "left": "triangle", "right": "circle"}},
                    {"key": "C", "cube": {"top": "circle", "left": "triangle", "right": "square"}},
                    {"key": "D", "cube": {"top": "triangle", "left": "square", "right": "circle"}},
                ],
                "answer": "B",
                "explanation": "Saat yönünde (üst → sağ → sol) sıralama 'Üçgen → Kare → Daire'dir. Doğru küpteki 'Üst: Kare, Sağ: Daire, Sol: Üçgen' aynı sıralamayı korur."
            },
            {
                "id": "icar_r2", "domain": "3D Küp Döndürme", "difficulty_label": "Orta",
                "irt_a": 1.3, "irt_b": 0.1, "weight": 1.4,
                "prompt": "Tüm yüzleri farklı olan üstteki küpün döndürülmüş hali hangisidir?",
                "visual": {"type": "cube3d", "ref": {"top": "cross", "left": "hex", "right": "star"}},
                "options": [
                    {"key": "A", "cube": {"top": "hex", "left": "cross", "right": "star"}},
                    {"key": "B", "cube": {"top": "star", "left": "hex", "right": "cross"}},
                    {"key": "C", "cube": {"top": "hex", "left": "star", "right": "cross"}},
                    {"key": "D", "cube": {"top": "cross", "left": "star", "right": "hex"}},
                ],
                "answer": "C",
                "explanation": "Saat yönü sıralaması 'Artı → Yıldız → Altıgen'dir. Doğru küp 'Üst: Altıgen, Sağ: Artı, Sol: Yıldız' ile aynı yönelimi verir."
            },
            {
                "id": "icar_r3", "domain": "3D Küp Döndürme", "difficulty_label": "Zor",
                "irt_a": 1.4, "irt_b": 0.9, "weight": 1.9,
                "prompt": "Üstteki küp çevrildiğinde hangisi aynı küp olabilir?",
                "visual": {"type": "cube3d", "ref": {"top": "ring", "left": "diamond", "right": "dot3"}},
                "options": [
                    {"key": "A", "cube": {"top": "diamond", "left": "ring", "right": "dot3"}},
                    {"key": "B", "cube": {"top": "dot3", "left": "diamond", "right": "ring"}},
                    {"key": "C", "cube": {"top": "ring", "left": "dot3", "right": "diamond"}},
                    {"key": "D", "cube": {"top": "dot3", "left": "ring", "right": "diamond"}},
                ],
                "answer": "D",
                "explanation": "Saat yönü sıralaması 'Halka → 3 Nokta → Baklava'dır. Doğru küp 'Üst: 3 Nokta, Sağ: Baklava, Sol: Halka' ile aynı köşe yönelimine sahiptir."
            },
            {
                "id": "icar_r4", "domain": "3D Küp Döndürme", "difficulty_label": "Çok Zor",
                "irt_a": 1.5, "irt_b": 1.6, "weight": 2.4,
                "prompt": "6 yüzü de farklı olan üstteki küpün döndürülmüş hali hangisidir?",
                "visual": {"type": "cube3d", "ref": {"top": "square", "left": "star", "right": "hex"}},
                "options": [
                    {"key": "A", "cube": {"top": "star", "left": "hex", "right": "square"}},
                    {"key": "B", "cube": {"top": "hex", "left": "star", "right": "square"}},
                    {"key": "C", "cube": {"top": "star", "left": "square", "right": "hex"}},
                    {"key": "D", "cube": {"top": "square", "left": "hex", "right": "star"}},
                ],
                "answer": "A",
                "explanation": "Saat yönü sıralaması 'Kare → Altıgen → Yıldız'dır. Doğru küpte 'Üst: Yıldız, Sağ: Kare, Sol: Altıgen' aynı sırayı korur."
            },
        ]
    },

    "mars-ib": {
        "id": "mars-ib",
        "is_full_iq": False,
        "badge": "SOYUT GÖRSEL · 10 SORU",
        "title": "MaRs-IB — Görsel Matris Testi",
        "institution": "University College London (UCL) Açık Erişim Matris İlkeleri",
        "metric_name": "Soyut Görsel Mantık (0–100)",
        "what_it_measures": (
            "Dil, matematik ezberi veya genel kültür gerektirmeden yalnızca görsel kuralları fark etme gücünüzü ölçer."
        ),
        "short_desc": "Tamamen görsel 10 adet 3×3 matris sorusu. Sözel bilgi gerektirmez, 18 dakika sürer.",
        "duration_minutes": 18,
        "ceiling_iq": 140,
        "floor_iq": 68,
        "sd": 15,
        "rules": [
            "Tamamen görsel 10 sorudan oluşur; zorluk tek kuraldan çoklu kurallara doğru artar.",
            "Doğrudan klinik IQ değil, 0–100 soyut görsel mantık skoru verir.",
            "Test bitiminde her matrisin kuralını ve çözümünü görebilirsiniz."
        ],
        "questions": [
            {
                "id": "mars_1", "domain": "Soyut Matris (Kolay)", "difficulty_label": "Kolay",
                "irt_a": 1.2, "irt_b": -1.3, "weight": 1.0,
                "prompt": "Her satırda şekil aynı, her sütunda renk aynı kalıyor. (?) yerine hangisi gelmelidir?",
                "visual": {
                    "type": "matrix3x3",
                    "cells": [
                        {"shape": "circle",   "fill": "solid", "color": "#38bdf8"},
                        {"shape": "circle",   "fill": "solid", "color": "#10b981"},
                        {"shape": "circle",   "fill": "solid", "color": "#f59e0b"},
                        {"shape": "square",   "fill": "solid", "color": "#38bdf8"},
                        {"shape": "square",   "fill": "solid", "color": "#10b981"},
                        {"shape": "square",   "fill": "solid", "color": "#f59e0b"},
                        {"shape": "diamond",  "fill": "solid", "color": "#38bdf8"},
                        {"shape": "diamond",  "fill": "solid", "color": "#10b981"},
                        None
                    ]
                },
                "options": [
                    {"key": "A", "cell": {"shape": "diamond", "fill": "outline", "color": "#f59e0b"}},
                    {"key": "B", "cell": {"shape": "diamond", "fill": "solid",   "color": "#f59e0b"}},
                    {"key": "C", "cell": {"shape": "square",  "fill": "solid",   "color": "#f59e0b"}},
                    {"key": "D", "cell": {"shape": "diamond", "fill": "solid",   "color": "#38bdf8"}},
                ],
                "answer": "B",
                "explanation": "Son satır baklava şeklinden, son sütun ise sarı renkten oluşuyor. Sonuç içi dolu sarı baklavadır."
            },
            {
                "id": "mars_2", "domain": "Soyut Matris (Kolay)", "difficulty_label": "Kolay",
                "irt_a": 1.25, "irt_b": -0.9, "weight": 1.1,
                "prompt": "Soldan sağa şekil adedi 1'den 3'e çıkarken dolgu türü boş → çizgili → dolu oluyor. (?) hangisidir?",
                "visual": {
                    "type": "matrix3x3",
                    "cells": [
                        {"shape": "triangle", "fill": "outline", "color": "#38bdf8", "count": 1},
                        {"shape": "triangle", "fill": "striped", "color": "#38bdf8", "count": 2},
                        {"shape": "triangle", "fill": "solid",   "color": "#38bdf8", "count": 3},
                        {"shape": "circle",   "fill": "outline", "color": "#10b981", "count": 1},
                        {"shape": "circle",   "fill": "striped", "color": "#10b981", "count": 2},
                        {"shape": "circle",   "fill": "solid",   "color": "#10b981", "count": 3},
                        {"shape": "square",   "fill": "outline", "color": "#a855f7", "count": 1},
                        {"shape": "square",   "fill": "striped", "color": "#a855f7", "count": 2},
                        None
                    ]
                },
                "options": [
                    {"key": "A", "cell": {"shape": "square", "fill": "outline", "color": "#a855f7", "count": 3}},
                    {"key": "B", "cell": {"shape": "square", "fill": "striped", "color": "#a855f7", "count": 3}},
                    {"key": "C", "cell": {"shape": "square", "fill": "solid",   "color": "#a855f7", "count": 3}},
                    {"key": "D", "cell": {"shape": "square", "fill": "solid",   "color": "#10b981", "count": 3}},
                ],
                "answer": "C",
                "explanation": "Son satır mor karelerden oluşur; 3. sütunda 3 adet ve içi dolu olmalıdır."
            },
            {
                "id": "mars_3", "domain": "Soyut Matris (Orta)", "difficulty_label": "Kolay-Orta",
                "irt_a": 1.3, "irt_b": -0.5, "weight": 1.3,
                "prompt": "Her satır ve sütunda 3 şekil (kare, üçgen, baklava) ve 3 dolgu türü birer kez bulunuyor. (?) hangisidir?",
                "visual": {
                    "type": "matrix3x3",
                    "cells": [
                        {"shape": "square",   "fill": "solid",   "color": "#a855f7"},
                        {"shape": "triangle", "fill": "outline", "color": "#a855f7"},
                        {"shape": "diamond",  "fill": "striped", "color": "#a855f7"},
                        {"shape": "diamond",  "fill": "outline", "color": "#a855f7"},
                        {"shape": "square",   "fill": "striped", "color": "#a855f7"},
                        {"shape": "triangle", "fill": "solid",   "color": "#a855f7"},
                        {"shape": "triangle", "fill": "striped", "color": "#a855f7"},
                        {"shape": "diamond",  "fill": "solid",   "color": "#a855f7"},
                        None
                    ]
                },
                "options": [
                    {"key": "A", "cell": {"shape": "square", "fill": "solid",   "color": "#a855f7"}},
                    {"key": "B", "cell": {"shape": "square", "fill": "striped", "color": "#a855f7"}},
                    {"key": "C", "cell": {"shape": "diamond","fill": "outline", "color": "#a855f7"}},
                    {"key": "D", "cell": {"shape": "square", "fill": "outline", "color": "#a855f7"}},
                ],
                "answer": "D",
                "explanation": "Son satırda eksik şekil kare, eksik dolgu türü içi boş (çerçeve) olandır."
            },
            {
                "id": "mars_4", "domain": "Soyut Matris (Orta)", "difficulty_label": "Orta",
                "irt_a": 1.35, "irt_b": -0.1, "weight": 1.4,
                "prompt": "Okun yönü, rengi ve altındaki nokta sayısı düzenli değişiyor. (?) yerine hangisi gelir?",
                "visual": {
                    "type": "matrix3x3",
                    "cells": [
                        {"shape": "arrow", "rot": 0,   "color": "#38bdf8", "dots": 1},
                        {"shape": "arrow", "rot": 90,  "color": "#10b981", "dots": 2},
                        {"shape": "arrow", "rot": 180, "color": "#f59e0b", "dots": 3},
                        {"shape": "arrow", "rot": 270, "color": "#10b981", "dots": 2},
                        {"shape": "arrow", "rot": 0,   "color": "#f59e0b", "dots": 3},
                        {"shape": "arrow", "rot": 90,  "color": "#38bdf8", "dots": 4},
                        {"shape": "arrow", "rot": 180, "color": "#f59e0b", "dots": 3},
                        {"shape": "arrow", "rot": 270, "color": "#38bdf8", "dots": 4},
                        None
                    ]
                },
                "options": [
                    {"key": "A", "cell": {"shape": "arrow", "rot": 0,   "color": "#10b981", "dots": 5}},
                    {"key": "B", "cell": {"shape": "arrow", "rot": 90,  "color": "#10b981", "dots": 5}},
                    {"key": "C", "cell": {"shape": "arrow", "rot": 0,   "color": "#f59e0b", "dots": 5}},
                    {"key": "D", "cell": {"shape": "arrow", "rot": 0,   "color": "#10b981", "dots": 4}},
                ],
                "answer": "A",
                "explanation": "Son satırda ok sola (270°) bakarken 90° dönünce yukarı (0°) bakar, nokta 5 olur ve satırdaki eksik renk yeşil gelir."
            },
            {
                "id": "mars_5", "domain": "Soyut Matris (Orta)", "difficulty_label": "Orta",
                "irt_a": 1.35, "irt_b": 0.3, "weight": 1.6,
                "prompt": "Her satırda ilk iki kutudaki tüm çizgiler birleşerek 3. kutuyu oluşturuyor. (?) hangisidir?",
                "visual": {
                    "type": "matrix3x3",
                    "cells": [
                        {"segments": ["top", "left"], "color": "#f59e0b"},
                        {"segments": ["bottom"], "color": "#f59e0b"},
                        {"segments": ["top", "left", "bottom"], "color": "#f59e0b"},
                        {"segments": ["right", "diag1"], "color": "#f59e0b"},
                        {"segments": ["crossH"], "color": "#f59e0b"},
                        {"segments": ["right", "diag1", "crossH"], "color": "#f59e0b"},
                        {"segments": ["top", "diag2"], "color": "#f59e0b"},
                        {"segments": ["left", "crossV"], "color": "#f59e0b"},
                        None
                    ]
                },
                "options": [
                    {"key": "A", "cell": {"segments": ["top", "right", "diag2", "crossV"], "color": "#f59e0b"}},
                    {"key": "B", "cell": {"segments": ["top", "left", "diag2", "crossV"], "color": "#f59e0b"}},
                    {"key": "C", "cell": {"segments": ["top", "left", "diag1", "crossV"], "color": "#f59e0b"}},
                    {"key": "D", "cell": {"segments": ["top", "left", "diag2", "crossH"], "color": "#f59e0b"}},
                ],
                "answer": "B",
                "explanation": "Son satırdaki 1. kutu (üst + çapraz) ile 2. kutu (sol + dikey orta) birleşince 4 çizginin tamamı görünür."
            },
            {
                "id": "mars_6", "domain": "Soyut Matris (Zor)", "difficulty_label": "Orta-Zor",
                "irt_a": 1.4, "irt_b": 0.65, "weight": 1.8,
                "prompt": "Her satırda ilk iki kutunun YALNIZCA ortak çizgileri 3. kutuda kalıyor. (?) hangisidir?",
                "visual": {
                    "type": "matrix3x3",
                    "cells": [
                        {"segments": ["top", "left", "bottom", "diag1"], "color": "#38bdf8"},
                        {"segments": ["left", "right", "diag1"], "color": "#38bdf8"},
                        {"segments": ["left", "diag1"], "color": "#38bdf8"},
                        {"segments": ["top", "right", "crossH", "crossV"], "color": "#38bdf8"},
                        {"segments": ["bottom", "right", "crossH"], "color": "#38bdf8"},
                        {"segments": ["right", "crossH"], "color": "#38bdf8"},
                        {"segments": ["top", "left", "right", "diag2", "crossV"], "color": "#38bdf8"},
                        {"segments": ["top", "bottom", "diag2", "crossH"], "color": "#38bdf8"},
                        None
                    ]
                },
                "options": [
                    {"key": "A", "cell": {"segments": ["top", "diag1"], "color": "#38bdf8"}},
                    {"key": "B", "cell": {"segments": ["top", "diag2", "crossV"], "color": "#38bdf8"}},
                    {"key": "C", "cell": {"segments": ["top", "diag2"], "color": "#38bdf8"}},
                    {"key": "D", "cell": {"segments": ["left", "diag2"], "color": "#38bdf8"}},
                ],
                "answer": "C",
                "explanation": "Son satırdaki ilk iki kutuda ortak bulunan tek çizgiler üst kenar ile sağ-üstten sol-alta inen köşegendir."
            },
            {
                "id": "mars_7", "domain": "Soyut Matris (Zor)", "difficulty_label": "Zor",
                "irt_a": 1.45, "irt_b": 1.0, "weight": 2.0,
                "prompt": "Her satırda içerideki küçük şekil bir sonraki kutunun dış şekline dönüşüyor. (?) hangisidir?",
                "visual": {
                    "type": "matrix3x3",
                    "cells": [
                        {"shape": "circle",   "fill": "outline", "color": "#38bdf8", "inner": "square",   "innerColor": "#10b981"},
                        {"shape": "square",   "fill": "outline", "color": "#10b981", "inner": "diamond",  "innerColor": "#f59e0b"},
                        {"shape": "diamond",  "fill": "outline", "color": "#f59e0b", "inner": "circle",   "innerColor": "#38bdf8"},
                        {"shape": "square",   "fill": "outline", "color": "#a855f7", "inner": "circle",   "innerColor": "#38bdf8"},
                        {"shape": "circle",   "fill": "outline", "color": "#38bdf8", "inner": "diamond",  "innerColor": "#a855f7"},
                        {"shape": "diamond",  "fill": "outline", "color": "#a855f7", "inner": "square",   "innerColor": "#38bdf8"},
                        {"shape": "diamond",  "fill": "outline", "color": "#10b981", "inner": "triangle", "innerColor": "#f59e0b"},
                        {"shape": "triangle", "fill": "outline", "color": "#f59e0b", "inner": "circle",   "innerColor": "#38bdf8"},
                        None
                    ]
                },
                "options": [
                    {"key": "A", "cell": {"shape": "circle", "fill": "outline", "color": "#10b981", "inner": "diamond", "innerColor": "#38bdf8"}},
                    {"key": "B", "cell": {"shape": "circle", "fill": "outline", "color": "#38bdf8", "inner": "diamond", "innerColor": "#f59e0b"}},
                    {"key": "C", "cell": {"shape": "square", "fill": "outline", "color": "#38bdf8", "inner": "diamond", "innerColor": "#10b981"}},
                    {"key": "D", "cell": {"shape": "circle", "fill": "outline", "color": "#38bdf8", "inner": "diamond", "innerColor": "#10b981"}},
                ],
                "answer": "D",
                "explanation": "2. kutunun içindeki mavi daire 3. kutunun dışına çıkar; 1. kutunun dışındaki yeşil baklava ise 3. kutunun içine geçer."
            },
            {
                "id": "mars_8", "domain": "Soyut Matris (Zor)", "difficulty_label": "Zor",
                "irt_a": 1.5, "irt_b": 1.35, "weight": 2.3,
                "prompt": "Her satırda ilk iki ızgara üst üste konuyor; ikisinde birden dolu olan kareler siliniyor, yalnız birinde dolu olanlar kalıyor. (?) hangisidir?",
                "visual": {
                    "type": "matrix3x3",
                    "cells": [
                        {"grid3": [1,1,0, 0,1,0, 0,0,0], "color": "#10b981"},
                        {"grid3": [0,1,1, 0,1,0, 0,0,1], "color": "#10b981"},
                        {"grid3": [1,0,1, 0,0,0, 0,0,1], "color": "#10b981"},
                        {"grid3": [1,0,0, 1,1,0, 0,0,1], "color": "#10b981"},
                        {"grid3": [1,0,1, 0,1,0, 0,1,1], "color": "#10b981"},
                        {"grid3": [0,0,1, 1,0,0, 0,1,0], "color": "#10b981"},
                        {"grid3": [0,1,1, 1,0,0, 1,0,1], "color": "#10b981"},
                        {"grid3": [1,1,0, 1,0,1, 0,0,1], "color": "#10b981"},
                        None
                    ]
                },
                "options": [
                    {"key": "A", "cell": {"grid3": [1,0,1, 0,0,1, 1,0,0], "color": "#10b981"}},
                    {"key": "B", "cell": {"grid3": [1,0,1, 1,0,1, 1,0,0], "color": "#10b981"}},
                    {"key": "C", "cell": {"grid3": [1,0,1, 0,0,1, 1,0,1], "color": "#10b981"}},
                    {"key": "D", "cell": {"grid3": [0,0,1, 0,0,1, 1,0,0], "color": "#10b981"}},
                ],
                "answer": "A",
                "explanation": "Son satırda üst-orta, orta-sol ve sağ-alt kareler iki kutuda da ortak olduğundan silinir. Yalnız tek kutuda bulunan 4 kare (üst-sol, üst-sağ, orta-sağ, alt-sol) kalır."
            },
            {
                "id": "mars_9", "domain": "Soyut Matris (Çok Zor)", "difficulty_label": "Çok Zor",
                "irt_a": 1.55, "irt_b": 1.7, "weight": 2.6,
                "prompt": "Her satırda 3×3 kare deseni bir sonraki kutuda saat yönünde 90° dönüyor. (?) yerine hangisi gelir?",
                "visual": {
                    "type": "matrix3x3",
                    "cells": [
                        {"grid3": [1,1,0, 0,0,0, 0,0,1], "color": "#a855f7"},
                        {"grid3": [0,0,1, 0,0,1, 1,0,0], "color": "#a855f7"},
                        {"grid3": [1,0,0, 0,0,0, 0,1,1], "color": "#a855f7"},
                        {"grid3": [0,1,0, 1,1,0, 0,0,0], "color": "#a855f7"},
                        {"grid3": [0,1,0, 0,1,1, 0,0,0], "color": "#a855f7"},
                        {"grid3": [0,0,0, 0,1,1, 0,1,0], "color": "#a855f7"},
                        {"grid3": [1,0,0, 1,0,0, 0,1,0], "color": "#a855f7"},
                        {"grid3": [0,1,1, 1,0,0, 0,0,0], "color": "#a855f7"},
                        None
                    ]
                },
                "options": [
                    {"key": "A", "cell": {"grid3": [0,0,1, 0,0,1, 0,1,0], "color": "#a855f7"}},
                    {"key": "B", "cell": {"grid3": [0,1,0, 0,0,1, 0,0,1], "color": "#a855f7"}},
                    {"key": "C", "cell": {"grid3": [0,1,0, 1,0,0, 1,0,0], "color": "#a855f7"}},
                    {"key": "D", "cell": {"grid3": [1,0,0, 0,0,1, 0,1,1], "color": "#a855f7"}},
                ],
                "answer": "B",
                "explanation": "Son satırın 2. kutusunu saat yönünde 90° çevirdiğimizde orta-sol kare üst-ortaya, üstteki iki kare ise sağ sütunun orta ve alt konumlarına geçer."
            },
            {
                "id": "mars_10", "domain": "Soyut Matris (Çok Zor)", "difficulty_label": "Çok Zor",
                "irt_a": 1.6, "irt_b": 2.0, "weight": 3.0,
                "prompt": "Hem renkler her satırda birer kez yer alıyor hem de ilk iki kutuda ortak olan çizgiler silinip yalnız tek kutuda olanlar 3. kutuda kalıyor. (?) hangisidir?",
                "visual": {
                    "type": "matrix3x3",
                    "cells": [
                        {"segments": ["top", "left", "diag1"], "color": "#38bdf8"},
                        {"segments": ["top", "right", "diag2"], "color": "#10b981"},
                        {"segments": ["left", "right", "diag1", "diag2"], "color": "#f59e0b"},
                        {"segments": ["left", "bottom", "crossH"], "color": "#10b981"},
                        {"segments": ["bottom", "right", "crossV"], "color": "#f59e0b"},
                        {"segments": ["left", "right", "crossH", "crossV"], "color": "#38bdf8"},
                        {"segments": ["top", "bottom", "diag1", "crossH"], "color": "#f59e0b"},
                        {"segments": ["top", "bottom", "diag2", "crossV"], "color": "#38bdf8"},
                        None
                    ]
                },
                "options": [
                    {"key": "A", "cell": {"segments": ["top", "bottom", "diag1", "diag2"], "color": "#10b981"}},
                    {"key": "B", "cell": {"segments": ["diag1", "diag2", "crossH", "crossV"], "color": "#38bdf8"}},
                    {"key": "C", "cell": {"segments": ["diag1", "diag2", "crossH", "crossV"], "color": "#10b981"}},
                    {"key": "D", "cell": {"segments": ["left", "right", "diag1", "diag2"], "color": "#10b981"}},
                ],
                "answer": "C",
                "explanation": "Son satırda üst ve alt kenarlar iki kutuda da ortak olduğu için silinir; geriye iki köşegen ile artı işareti kalır. Satırdaki eksik renk de yeşil olduğundan yeşil iki köşegen + artı şekli doğrudur."
            },
        ]
    }
}


def get_public_test_list():
    """Return metadata for test selection screen (without answer keys)."""
    result = []
    for tid, t in TESTS.items():
        domains = list(dict.fromkeys(q["domain"] for q in t["questions"]))
        result.append({
            "id": t["id"],
            "is_full_iq": bool(t.get("is_full_iq", False)),
            "badge": t["badge"],
            "title": t["title"],
            "institution": t["institution"],
            "metric_name": t.get("metric_name", "Bilişsel Skor"),
            "what_it_measures": t.get("what_it_measures", ""),
            "short_desc": t["short_desc"],
            "duration_minutes": t["duration_minutes"],
            "question_count": len(t["questions"]),
            "ceiling_iq": t["ceiling_iq"],
            "floor_iq": t["floor_iq"],
            "sd": t["sd"],
            "domains": domains,
            "rules": t["rules"],
        })
    return result


def get_public_test_questions(test_id: str):
    """Return questions without answers or explanations for client rendering."""
    t = TESTS.get(test_id)
    if not t:
        return None
    sanitized_q = []
    for idx, q in enumerate(t["questions"], start=1):
        item = {
            "index": idx,
            "id": q["id"],
            "type": q.get("type", "mcq"),
            "domain": q["domain"],
            "difficulty_label": q["difficulty_label"],
            "prompt": q["prompt"],
            "visual": q["visual"],
            "options": q.get("options", []),
        }
        if "trials" in q:
            item["trials"] = q["trials"]
        if "duration_sec" in q:
            item["duration_sec"] = q["duration_sec"]
        if "key_map" in q:
            item["key_map"] = q["key_map"]
        sanitized_q.append(item)
    return {
        "id": t["id"],
        "is_full_iq": bool(t.get("is_full_iq", False)),
        "badge": t["badge"],
        "title": t["title"],
        "institution": t["institution"],
        "metric_name": t.get("metric_name", ""),
        "what_it_measures": t.get("what_it_measures", ""),
        "duration_minutes": t["duration_minutes"],
        "question_count": len(sanitized_q),
        "questions": sanitized_q,
    }
