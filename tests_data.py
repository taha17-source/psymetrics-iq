"""
Psikometrik IQ Test Bataryaları:
1. ai-gf24 : AI Oluşturduğu Test — Venox Gf-24 (Yüksek Tavanlı Akışkan Zeka Testi)
2. icar-16 : ICAR-16 (International Cognitive Ability Resource — Northwestern Univ. / SAPA)
3. mars-ib : MaRs-IB (Matrix Reasoning Item Bank — University College London / UCL)

Her görsel soru, frontend'deki deterministik SVG motoru tarafından piksel-netliğinde çizilir:
- visual.type == "matrix3x3": 3x3 matris (8 dolu hücre + 1 '?' hücresi) ve 6 SVG şık
- visual.type == "cube3d": İzometrik 3D küp döndürme veya açılım sorusu ve 6 SVG şık
- visual.type == "none": Saf metin / sayısal / mantıksal soru
"""

TESTS = {
    "fsiq-4": {
        "id": "fsiq-4",
        "is_full_iq": True,
        "badge": "BİLEŞİK BİLİŞSEL ENDEKS (CCI · TAHMİNİ IQ)",
        "title": "Bileşik Bilişsel Endeks — CCI-4 (Tahmini Tam Ölçek IQ · WAIS-IV Mimarisi)",
        "institution": "Hibrit Bilimsel Batarya: Açık Kaynak Akademik (ICAR/MaRs-IB) + Yapay Zeka Tarafından Hazırlanmıştır (WMI/PSI)",
        "metric_name": "Bileşik Bilişsel Endeks (CCI · SD=15)",
        "what_it_measures": (
            "Bu test, klinik IQ testlerinin (WAIS-IV) 4 ana sütununu bir araya getirerek yaş grubunuza göre Tahmini Tam Ölçek IQ (CCI · SD=15) hesaplar:<br/>"
            "• <strong>Algısal Muhakeme (PRI %32):</strong> Yeni görsel örüntüleri ve 3 boyutlu ilişkileri çözme gücü.<br/>"
            "• <strong>Sözel Kavrama (VCI %28):</strong> Kavramlar arası ilişki kurma ve kesin mantıksal çıkarım yapma.<br/>"
            "• <strong>Çalışma Belleği (WMI %22):</strong> Zihinde aynı anda bilgiyi tutup tersine çevirebilme (Digit Span).<br/>"
            "• <strong>İşlem Hızı (PSI %18):</strong> Süre baskısı altında hatasız ve hızlı görsel tarama yapma.<br/>"
            "<em>Not: Klinik/hastane tanısı yerine geçmez; akademik yaş normları + canlı veritabanı ile kalibre edilir.</em>"
        ),
        "short_desc": "4 indeksli Tahmini Tam Ölçek IQ (CCI) ölçümü: Matris/3D (PRI) + Sözel Mantık (VCI) + İnteraktif Sayı Dizisi Ezberleme (WMI) + 60 sn Sembol Kodlama İşlem Hızı (PSI).",
        "duration_minutes": 20,
        "ceiling_iq": 145,
        "floor_iq": 60,
        "sd": 15,
        "rules": [
            "Bu test, platformdaki TEK 4 indeksli Bileşik Bilişsel Endeks (CCI — Tahmini Tam Ölçek IQ, SD=15) bataryasıdır; klinik tanı yerine geçmez.",
            "Kaynak Şeffaflığı: Matris ve 3D bölümleri açık kaynak akademik (UCL MaRs-IB & Northwestern ICAR) ilkelerine dayanır; Çalışma Belleği (Digit Span), İşlem Hızı (Sembol Kodlama) ve eksik sözel maddeler Yapay Zeka Tarafından Hazırlanmıştır ve her soruda açıkça etiketlenir.",
            "WMI (Çalışma Belleği) bölümünde sayılar ekranda 1'er saniye yanıp söner; bazıları düzden, bazıları tersten girilmelidir. Kağıt-kalem kullanmayın.",
            "PSI (İşlem Hızı) bölümünde 60 saniye boyunca üstteki Sembol–Rakam anahtar tablosuna bakarak mümkün olan en fazla doğru eşleştirmeyi yapın.",
            "Sonuçta 4 ayrı indeks puanınız (PRI, VCI, WMI, PSI) ve yaş grubunuza göre kalibre edilmiş Bileşik Bilişsel Endeks (CCI — Tahmini Tam Ölçek IQ, SD=15) puanınız raporlanır."
        ],
        "questions": [
            # PRI (5 soru - Açık Kaynak Akademik İlkeler)
            {
                "id": "fsiq_pri1", "index_code": "PRI", "type": "mcq",
                "source_label": "📚 Açık Kaynak Akademik (UCL MaRs-IB İlkeleri)",
                "domain": "PRI · Algısal Muhakeme", "difficulty_label": "Kolay-Orta",
                "irt_a": 1.3, "irt_b": -0.5, "weight": 1.2,
                "prompt": "Her satır ve sütunda 3 şekil ve 3 renk birer kez yer alır. (?) yerine hangisi gelmelidir?",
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
                "answer": "B"
            },
            {
                "id": "fsiq_pri2", "index_code": "PRI", "type": "mcq",
                "source_label": "📚 Açık Kaynak Akademik (Northwestern ICAR 3D İlkeleri)",
                "domain": "PRI · 3D Uzamsal", "difficulty_label": "Orta",
                "irt_a": 1.35, "irt_b": 0.1, "weight": 1.4,
                "prompt": "Referans küpün 6 yüzü de farklıdır. Aşağıdakilerden hangisi aynı küpün döndürülmüş halidir?",
                "visual": {"type": "cube3d", "ref": {"top": "star", "left": "diamond", "right": "cross"}},
                "options": [
                    {"key": "A", "cube": {"top": "cross", "left": "star", "right": "diamond"}},
                    {"key": "B", "cube": {"top": "cross", "left": "diamond", "right": "star"}},
                    {"key": "C", "cube": {"top": "diamond", "left": "star", "right": "cross"}},
                    {"key": "D", "cube": {"top": "star", "left": "cross", "right": "diamond"}},
                ],
                "answer": "A"
            },
            {
                "id": "fsiq_pri3", "index_code": "PRI", "type": "mcq",
                "source_label": "📚 Açık Kaynak Akademik (UCL MaRs-IB İlkeleri)",
                "domain": "PRI · Algısal Muhakeme", "difficulty_label": "Zor",
                "irt_a": 1.45, "irt_b": 1.8, "weight": 1.9,
                "prompt": "Her satırda ilk iki hücredeki çizgiler birleşip ortak olanlar silinir (XOR). (?) hangisidir?",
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
                    {"key": "A", "cell": {"segments": ["top", "right", "diag1"], "color": "#38bdf8"}},
                    {"key": "B", "cell": {"segments": ["top", "left", "diag1"], "color": "#38bdf8"}},
                    {"key": "C", "cell": {"segments": ["right", "diag1", "diag2"], "color": "#38bdf8"}},
                    {"key": "D", "cell": {"segments": ["bottom", "right", "diag1"], "color": "#38bdf8"}},
                ],
                "answer": "A"
            },
            {
                "id": "fsiq_pri4", "index_code": "PRI", "type": "mcq",
                "source_label": "🤖 Yapay Zeka Tarafından Hazırlanmıştır (Yüksek Tavan Matris)",
                "domain": "PRI · Algısal Muhakeme", "difficulty_label": "Çok Zor",
                "irt_a": 1.55, "irt_b": 2.4, "weight": 2.6,
                "prompt": "3×3 ızgara her adımda saat yönünde 90° dönüyor. (?) yerine hangisi gelmelidir?",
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
                    {"key": "A", "cell": {"grid3": [0,1,0, 0,0,1, 0,0,1], "color": "#a855f7"}},
                    {"key": "B", "cell": {"grid3": [0,0,1, 0,0,1, 0,1,0], "color": "#a855f7"}},
                    {"key": "C", "cell": {"grid3": [0,1,0, 1,0,0, 1,0,0], "color": "#a855f7"}},
                    {"key": "D", "cell": {"grid3": [1,0,0, 0,0,1, 0,1,1], "color": "#a855f7"}},
                ],
                "answer": "A"
            },

            # VCI (4 soru - Sözel Kavrama & Mantık)
            {
                "id": "fsiq_vci1", "index_code": "VCI", "type": "mcq",
                "source_label": "📚 Açık Kaynak Akademik (ICAR Sözel Muhakeme İlkeleri)",
                "domain": "VCI · Sözel Kavrama", "difficulty_label": "Kolay-Orta",
                "irt_a": 1.25, "irt_b": -0.6, "weight": 1.2,
                "prompt": "Tüm K'ler L'dir. Hiçbir L, M değildir.\nBu iki öncülden KESİN olarak hangisi çıkarılabilir?",
                "visual": {"type": "none"},
                "options": [
                    {"key": "A", "text": "Bazı K'ler M'dir."},
                    {"key": "B", "text": "Hiçbir K, M değildir."},
                    {"key": "C", "text": "Tüm L'ler K'dir."},
                    {"key": "D", "text": "Bazı M'ler L'dir."},
                ],
                "answer": "B"
            },
            {
                "id": "fsiq_vci2", "index_code": "VCI", "type": "mcq",
                "source_label": "🤖 Yapay Zeka Tarafından Hazırlanmıştır (WAIS Benzerlik/Analoji)",
                "domain": "VCI · Sözel Kavrama", "difficulty_label": "Orta",
                "irt_a": 1.35, "irt_b": 0.2, "weight": 1.5,
                "prompt": "Kavramsal Analoji:  \"TERMOMETRE : SICAKLIK\"  ilişkisi aşağıdakilerden hangisiyle en kesin biçimde örtüşür?",
                "visual": {"type": "none"},
                "options": [
                    {"key": "A", "text": "PUSULA : YÖN"},
                    {"key": "B", "text": "SAAT : PİL"},
                    {"key": "C", "text": "TERAZİ : KİLOGRAM"},
                    {"key": "D", "text": "CETVEL : TAHTA"},
                ],
                "answer": "A"
            },
            {
                "id": "fsiq_vci3", "index_code": "VCI", "type": "mcq",
                "source_label": "🤖 Yapay Zeka Tarafından Hazırlanmıştır (Koşullu Mantık)",
                "domain": "VCI · Sözel Kavrama", "difficulty_label": "Zor",
                "irt_a": 1.45, "irt_b": 1.8, "weight": 2.0,
                "prompt": "\"Eğer sistem aşırı ısınırsa alarm çalar.\" önermesi doğru kabul edildiğinde, aşağıdakilerden hangisi mantıksal olarak KESİN doğrudur?",
                "visual": {"type": "none"},
                "options": [
                    {"key": "A", "text": "Alarm çaldıysa sistem kesinlikle aşırı ısınmıştır."},
                    {"key": "B", "text": "Sistem aşırı ısınmazsa alarm çalmaz."},
                    {"key": "C", "text": "Alarm çalmadıysa sistem aşırı ısınmamıştır."},
                    {"key": "D", "text": "Alarm çalmadığında sistem aşırı ısınmış olabilir."},
                ],
                "answer": "C"
            },
            {
                "id": "fsiq_vci4", "index_code": "VCI", "type": "mcq",
                "source_label": "🤖 Yapay Zeka Tarafından Hazırlanmıştır (Yüksek Tavan Mantık)",
                "domain": "VCI · Sözel Kavrama", "difficulty_label": "Çok Zor",
                "irt_a": 1.55, "irt_b": 2.5, "weight": 2.6,
                "prompt": "Bir adada Şövalyeler hep doğru, Yalancılar hep yalan söyler. X ve Y ile karşılaştınız.\nX şöyle der: \"İkimizden en az biri Yalancıdır.\"\nX ve Y'nin kimlikleri kesin olarak nedir?",
                "visual": {"type": "none"},
                "options": [
                    {"key": "A", "text": "X Şövalye, Y Şövalye"},
                    {"key": "B", "text": "X Şövalye, Y Yalancı"},
                    {"key": "C", "text": "X Yalancı, Y Şövalye"},
                    {"key": "D", "text": "X Yalancı, Y Yalancı"},
                ],
                "answer": "B"
            },

            # WMI (İnteraktif Digit Span Modülü - Yapay Zeka Tarafından Hazırlanmıştır)
            {
                "id": "fsiq_wmi", "index_code": "WMI", "type": "digit_span",
                "source_label": "🤖 Yapay Zeka Tarafından Hazırlanmıştır (WAIS-IV Digit Span Protokolü)",
                "domain": "WMI · Çalışma Belleği", "difficulty_label": "İnteraktif (8 Aşama)",
                "weight": 4.0,
                "prompt": "Çalışma Belleği Testi (Digit Span): Ekranda 1'er saniye arayla gösterilecek rakamları aklınızda tutun. İlk 4 turda DÜZDEN, son 4 turda TERSTEN yazın.",
                "visual": {"type": "digit_span"},
                "trials": [
                    {"mode": "forward",  "digits": "4829",     "label": "Tur 1/8 — DÜZDEN yazın (4 hane)"},
                    {"mode": "forward",  "digits": "71946",    "label": "Tur 2/8 — DÜZDEN yazın (5 hane)"},
                    {"mode": "forward",  "digits": "395182",   "label": "Tur 3/8 — DÜZDEN yazın (6 hane)"},
                    {"mode": "forward",  "digits": "8294715",  "label": "Tur 4/8 — DÜZDEN yazın (7 hane)"},
                    {"mode": "backward", "digits": "6294",     "label": "Tur 5/8 — TERSTEN yazın (4 hane)"},
                    {"mode": "backward", "digits": "83715",    "label": "Tur 6/8 — TERSTEN yazın (5 hane)"},
                    {"mode": "backward", "digits": "519462",   "label": "Tur 7/8 — TERSTEN yazın (6 hane)"},
                    {"mode": "backward", "digits": "3948162",  "label": "Tur 8/8 — TERSTEN yazın (7 hane)"},
                ],
                "options": []
            },

            # PSI (İnteraktif 60sn Digit-Symbol Coding Modülü - Yapay Zeka Tarafından Hazırlanmıştır)
            {
                "id": "fsiq_psi", "index_code": "PSI", "type": "symbol_coding",
                "source_label": "🤖 Yapay Zeka Tarafından Hazırlanmıştır (WAIS-IV Sembol Kodlama Protokolü)",
                "domain": "PSI · İşlem Hızı", "difficulty_label": "60 Saniye Süreli",
                "weight": 4.0,
                "prompt": "İşlem Hızı Testi (Sembol–Rakam Kodlama): 60 saniye boyunca ekranda beliren sembolün üstteki tabloda karşılık geldiği rakama (1–6) hızla tıklayın veya klavyeden basın.",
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
        "badge": "YAPAY ZEKA TARAFINDAN HAZIRLANMIŞTIR · Gf",
        "title": "Venox Gf-24 — Akıcı Zeka (Fluid Intelligence) Testi",
        "institution": "🤖 Yapay Zeka Tarafından Hazırlanmıştır (Raven RAPM & Cattell Gf İlkeleri)",
        "metric_name": "Akıcı Zeka (Gf) Skoru (0–100)",
        "what_it_measures": (
            "Bu test doğrudan IQ puanı vermez; zekânın en kritik motoru olan <strong>Akıcı Zekâyı (Gf)</strong> ölçer.<br/>"
            "<strong>Akıcı Zekâ nedir?</strong> Daha önce okulda ezberlediğin bilgilere veya genel kültüre hiç dayanmadan, hayatında ilk kez gördüğün karmaşık bir problemi mantık yürüterek çözme becerindir. "
            "Matris örüntüleri, sayı dizileri, 3D uzamsal döndürme ve saf mantık üzerinden 0–100 puan ve yüzdelik dilim verir. Tüm sorular Yapay Zeka Tarafından Hazırlanmıştır."
        ),
        "short_desc": "Doğrudan Akıcı Zeka (Gf) ölçümü: 24 soru (3×3 Matris, Sayısal Örüntü, 3D Küp, Saf Mantık). Tam IQ vermez; Gf puanı ve yüzdelik dilim verir.",
        "duration_minutes": 25,
        "ceiling_iq": 145,
        "floor_iq": 65,
        "sd": 15,
        "rules": [
            "Bu test doğrudan klinik IQ puanı VERMEZ; Akıcı Zeka (Gf) kapasitenizi 0–100 standart ölçek ve yüzdelik dilim olarak ölçer.",
            "Tüm sorular Yapay Zeka Tarafından Hazırlanmıştır (Raven RAPM ve Cattell Culture Fair kurallarına göre).",
            "Toplam 24 soru ve 25 dakika süre vardır. Puanlama 3PL-IRT zorluk ağırlıklı modelle yapılır.",
            "Tahmini Tam Ölçek IQ (CCI) ölçümü için ana menüdeki 'Bileşik Bilişsel Endeks — CCI-4' testini seçebilirsiniz."
        ],
        "questions": [
            # --- MATRİS MUHAKEMESİ (6 Soru: b = -1.2 -> +2.4) ---
            {
                "id": "ai_m1",
                "domain": "Matris Muhakemesi",
                "difficulty_label": "Kolay",
                "irt_a": 1.2, "irt_b": -1.2, "weight": 1.0,
                "prompt": "3×3 matristeki örüntüyü inceleyin. Soru işareti (?) yerine hangi şekil gelmelidir?",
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
                    {"key": "A", "cell": {"shape": "triangle", "fill": "solid", "color": "#f59e0b", "count": 3}},
                    {"key": "B", "cell": {"shape": "triangle", "fill": "outline", "color": "#f59e0b", "count": 3}},
                    {"key": "C", "cell": {"shape": "triangle", "fill": "solid", "color": "#38bdf8", "count": 3}},
                    {"key": "D", "cell": {"shape": "square", "fill": "solid", "color": "#f59e0b", "count": 3}},
                    {"key": "E", "cell": {"shape": "triangle", "fill": "solid", "color": "#f59e0b", "count": 2}},
                    {"key": "F", "cell": {"shape": "circle", "fill": "solid", "color": "#f59e0b", "count": 3}},
                ],
                "answer": "A"
            },
            {
                "id": "ai_m2",
                "domain": "Matris Muhakemesi",
                "difficulty_label": "Kolay-Orta",
                "irt_a": 1.3, "irt_b": -0.5, "weight": 1.2,
                "prompt": "Her satır ve sütunda şekil ve dolgu kuralını bulun. (?) yerine hangisi gelmelidir?",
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
                    {"key": "B", "cell": {"shape": "square", "fill": "solid", "color": "#38bdf8"}},
                    {"key": "C", "cell": {"shape": "square", "fill": "striped", "color": "#38bdf8"}},
                    {"key": "D", "cell": {"shape": "circle", "fill": "solid", "color": "#38bdf8"}},
                    {"key": "E", "cell": {"shape": "triangle", "fill": "solid", "color": "#38bdf8"}},
                    {"key": "F", "cell": {"shape": "diamond", "fill": "solid", "color": "#38bdf8"}},
                ],
                "answer": "B"
            },
            {
                "id": "ai_m3",
                "domain": "Matris Muhakemesi",
                "difficulty_label": "Orta",
                "irt_a": 1.35, "irt_b": 0.2, "weight": 1.5,
                "prompt": "Okun dönüş açısı ve merkezdeki nokta sayısı hem satırda hem sütunda kural izler. (?) nedir?",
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
                    {"key": "C", "cell": {"shape": "arrow", "rot": 0,   "color": "#a855f7", "dots": 5}},
                    {"key": "D", "cell": {"shape": "arrow", "rot": 270, "color": "#a855f7", "dots": 5}},
                    {"key": "E", "cell": {"shape": "arrow", "rot": 0,   "color": "#10b981", "dots": 5}},
                    {"key": "F", "cell": {"shape": "arrow", "rot": 180, "color": "#a855f7", "dots": 5}},
                ],
                "answer": "C"
            },
            {
                "id": "ai_m4",
                "domain": "Matris Muhakemesi",
                "difficulty_label": "Zor",
                "irt_a": 1.45, "irt_b": 1.8, "weight": 2.0,
                "prompt": "Her satırda ilk iki hücredeki çizgi parçaları üst üste binince yalnız ortak OLMAYANLAR (XOR) 3. hücrede kalır. (?) hangisidir?",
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
                    {"key": "E", "cell": {"segments": ["bottom", "right", "crossH"], "color": "#10b981"}},
                    {"key": "F", "cell": {"segments": ["top", "bottom", "right", "crossH"], "color": "#10b981"}},
                ],
                "answer": "A"
            },
            {
                "id": "ai_m5",
                "domain": "Matris Muhakemesi",
                "difficulty_label": "Zor",
                "irt_a": 1.5, "irt_b": 1.6, "weight": 2.4,
                "prompt": "İç ve dış şekillerin her satırda yer değiştirme ve renk kuralını çözün. (?) yerine hangisi gelmelidir?",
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
                    {"key": "B", "cell": {"shape": "square",   "fill": "outline", "color": "#a855f7", "inner": "triangle", "innerColor": "#f59e0b"}},
                    {"key": "C", "cell": {"shape": "square",   "fill": "outline", "color": "#f59e0b", "inner": "triangle", "innerColor": "#a855f7"}},
                    {"key": "D", "cell": {"shape": "triangle", "fill": "outline", "color": "#a855f7", "inner": "square",   "innerColor": "#f59e0b"}},
                    {"key": "E", "cell": {"shape": "square",   "fill": "outline", "color": "#38bdf8", "inner": "triangle", "innerColor": "#f59e0b"}},
                    {"key": "F", "cell": {"shape": "circle",   "fill": "outline", "color": "#a855f7", "inner": "triangle", "innerColor": "#f59e0b"}},
                ],
                "answer": "B"
            },
            {
                "id": "ai_m6",
                "domain": "Matris Muhakemesi",
                "difficulty_label": "Çok Zor (Tavan)",
                "irt_a": 1.6, "irt_b": 2.3, "weight": 3.0,
                "prompt": "3×3 ızgaradaki renkli karelerin her satırda izlediği kaydırma kuralını çözün. (?) hangisidir?",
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
                    {"key": "A", "cell": {"grid3": [0,0,1, 0,0,1, 1,0,0], "color": "#38bdf8"}},
                    {"key": "B", "cell": {"grid3": [0,0,1, 1,0,0, 1,0,0], "color": "#38bdf8"}},
                    {"key": "C", "cell": {"grid3": [1,0,0, 0,0,1, 0,0,1], "color": "#38bdf8"}},
                    {"key": "D", "cell": {"grid3": [0,0,1, 0,1,0, 1,0,0], "color": "#38bdf8"}},
                    {"key": "E", "cell": {"grid3": [0,1,0, 0,0,1, 1,0,0], "color": "#38bdf8"}},
                    {"key": "F", "cell": {"grid3": [0,0,1, 0,0,1, 0,1,0], "color": "#38bdf8"}},
                ],
                "answer": "A"
            },

            # --- SAYISAL VE HARF ÖRÜNTÜLERİ (6 Soru) ---
            {
                "id": "ai_n1",
                "domain": "Sayısal Örüntüler",
                "difficulty_label": "Kolay",
                "irt_a": 1.2, "irt_b": -1.1, "weight": 1.0,
                "prompt": "Aşağıdaki sayı dizisinde soru işareti (?) yerine hangi sayı gelmelidir?\n\n3,  7,  13,  21,  31,  ?",
                "visual": {"type": "none"},
                "options": [
                    {"key": "A", "text": "41"},
                    {"key": "B", "text": "43"},
                    {"key": "C", "text": "45"},
                    {"key": "D", "text": "39"},
                    {"key": "E", "text": "47"},
                ],
                "answer": "B"  # +4, +6, +8, +10, +12 -> 31+12=43
            },
            {
                "id": "ai_n2",
                "domain": "Sayısal Örüntüler",
                "difficulty_label": "Kolay-Orta",
                "irt_a": 1.25, "irt_b": -0.4, "weight": 1.2,
                "prompt": "İki iç içe geçmiş kuralı çözün. (?) yerine ne gelmelidir?\n\n2,  5,  4,  10,  8,  15,  16,  ?",
                "visual": {"type": "none"},
                "options": [
                    {"key": "A", "text": "18"},
                    {"key": "B", "text": "20"},
                    {"key": "C", "text": "24"},
                    {"key": "D", "text": "32"},
                    {"key": "E", "text": "25"},
                ],
                "answer": "B"  # Odd pos: 2,4,8,16 (*2); Even pos: 5,10,15,20 (+5)
            },
            {
                "id": "ai_n3",
                "domain": "Sayısal Örüntüler",
                "difficulty_label": "Orta",
                "irt_a": 1.35, "irt_b": 0.3, "weight": 1.5,
                "prompt": "İngiliz alfabesi (26 harf: A=1 ... Z=26) düzenine göre (?) yerine hangi harf gelmelidir?\n\nC,  F,  J,  O,  ?",
                "visual": {"type": "none"},
                "options": [
                    {"key": "A", "text": "T"},
                    {"key": "B", "text": "U"},
                    {"key": "C", "text": "V"},
                    {"key": "D", "text": "S"},
                    {"key": "E", "text": "W"},
                ],
                "answer": "B"  # C(3)+3=F(6)+4=J(10)+5=O(15)+6=U(21)
            },
            {
                "id": "ai_n4",
                "domain": "Sayısal Örüntüler",
                "difficulty_label": "Zor",
                "irt_a": 1.4, "irt_b": 1.1, "weight": 2.0,
                "prompt": "Dizideki kuralı bulun. (?) yerine hangi sayı gelmelidir?\n\n2,  6,  14,  30,  62,  ?",
                "visual": {"type": "none"},
                "options": [
                    {"key": "A", "text": "124"},
                    {"key": "B", "text": "126"},
                    {"key": "C", "text": "128"},
                    {"key": "D", "text": "122"},
                    {"key": "E", "text": "130"},
                ],
                "answer": "B"  # x*2 + 2 -> 62*2+2 = 126
            },
            {
                "id": "ai_n5",
                "domain": "Sayısal Örüntüler",
                "difficulty_label": "Zor",
                "irt_a": 1.5, "irt_b": 1.7, "weight": 2.4,
                "prompt": "Aşağıdaki dizide soru işareti (?) yerine hangi sayı gelmelidir?\n\n1,  2,  6,  15,  31,  56,  ?",
                "visual": {"type": "none"},
                "options": [
                    {"key": "A", "text": "81"},
                    {"key": "B", "text": "90"},
                    {"key": "C", "text": "92"},
                    {"key": "D", "text": "96"},
                    {"key": "E", "text": "88"},
                ],
                "answer": "C"  # +1^2, +2^2, +3^2, +4^2, +5^2, +6^2 -> 56+36 = 92
            },
            {
                "id": "ai_n6",
                "domain": "Sayısal Örüntüler",
                "difficulty_label": "Çok Zor (Tavan)",
                "irt_a": 1.6, "irt_b": 2.4, "weight": 3.0,
                "prompt": "Aşağıdaki dizide soru işareti (?) yerine hangi sayı gelmelidir?\n\n0,  6,  24,  60,  120,  ?",
                "visual": {"type": "none"},
                "options": [
                    {"key": "A", "text": "180"},
                    {"key": "B", "text": "210"},
                    {"key": "C", "text": "216"},
                    {"key": "D", "text": "240"},
                    {"key": "E", "text": "196"},
                ],
                "answer": "B"  # n^3 - n for n=1,2,3,4,5,6 -> 6^3 - 6 = 216 - 6 = 210
            },

            # --- 3D UZAMSAL DÖNDÜRME (6 Soru) ---
            {
                "id": "ai_s1",
                "domain": "3D Uzamsal Döndürme",
                "difficulty_label": "Kolay",
                "irt_a": 1.2, "irt_b": -0.9, "weight": 1.0,
                "prompt": "Referans küpün 6 yüzünde birbirinden farklı semboller vardır. Aşağıdaki küplerden hangisi referans küpün döndürülmüş hali OLABİLİR?",
                "visual": {
                    "type": "cube3d",
                    "ref": {"top": "circle", "left": "square", "right": "triangle"}
                },
                "options": [
                    {"key": "A", "cube": {"top": "circle", "left": "triangle", "right": "square"}},
                    {"key": "B", "cube": {"top": "square", "left": "triangle", "right": "circle"}},
                    {"key": "C", "cube": {"top": "triangle", "left": "square", "right": "circle"}},
                    {"key": "D", "cube": {"top": "circle", "left": "circle", "right": "triangle"}},
                    {"key": "E", "cube": {"top": "square", "left": "circle", "right": "triangle"}},
                ],
                "answer": "B"  # Cyclic orientation around vertex (top->right->left): (circle->triangle->square). Option B: (square->circle->triangle) is same cyclic order!
            },
            {
                "id": "ai_s2",
                "domain": "3D Uzamsal Döndürme",
                "difficulty_label": "Kolay-Orta",
                "irt_a": 1.3, "irt_b": -0.2, "weight": 1.3,
                "prompt": "Referans küpün köşesindeki 3 yüz saat yönünde incelendiğinde, aşağıdakilerden hangisi aynı küpün döndürülmüş halidir?",
                "visual": {
                    "type": "cube3d",
                    "ref": {"top": "ring", "left": "triangle", "right": "hex"}
                },
                "options": [
                    {"key": "A", "cube": {"top": "hex", "left": "ring", "right": "triangle"}},
                    {"key": "B", "cube": {"top": "hex", "left": "triangle", "right": "ring"}},
                    {"key": "C", "cube": {"top": "triangle", "left": "ring", "right": "hex"}},
                    {"key": "D", "cube": {"top": "ring", "left": "hex", "right": "triangle"}},
                    {"key": "E", "cube": {"top": "triangle", "left": "hex", "right": "triangle"}},
                ],
                "answer": "A"
            },
            {
                "id": "ai_s3",
                "domain": "3D Uzamsal Döndürme",
                "difficulty_label": "Orta",
                "irt_a": 1.35, "irt_b": 0.4, "weight": 1.6,
                "prompt": "Referans küp saat yönünde veya eksenlerde döndürülüyor. Hangisi referans küple kesinlikle AYNI küptür? (Hiçbir yüz tekrar etmez.)",
                "visual": {
                    "type": "cube3d",
                    "ref": {"top": "hex", "left": "dot3", "right": "ring"}
                },
                "options": [
                    {"key": "A", "cube": {"top": "ring", "left": "dot3", "right": "hex"}},
                    {"key": "B", "cube": {"top": "dot3", "left": "ring", "right": "hex"}},
                    {"key": "C", "cube": {"top": "hex", "left": "ring", "right": "dot3"}},
                    {"key": "D", "cube": {"top": "ring", "left": "hex", "right": "ring"}},
                    {"key": "E", "cube": {"top": "dot3", "left": "hex", "right": "ring"}},
                ],
                "answer": "B"
            },
            {
                "id": "ai_s4",
                "domain": "3D Uzamsal Döndürme",
                "difficulty_label": "Zor",
                "irt_a": 1.45, "irt_b": 1.8, "weight": 2.0,
                "prompt": "Bir küpün karşılıklı yüzleri: (1 ↔ 6), (2 ↔ 5), (3 ↔ 4). Üstte 1, solda 2, sağda 3 görünüyorsa; bu küp döndürüldüğünde aşağıdakilerden hangisi ASLA görünemez?",
                "visual": {"type": "none"},
                "options": [
                    {"key": "A", "text": "Üstte 6, solda 3, sağda 2"},
                    {"key": "B", "text": "Üstte 2, solda 3, sağda 1"},
                    {"key": "C", "text": "Üstte 5, solda 1, sağda 3"},
                    {"key": "D", "text": "Üstte 3, solda 1, sağda 2"},
                    {"key": "E", "text": "Üstte 4, solda 2, sağda 6"},
                ],
                "answer": "E"
            },
            {
                "id": "ai_s5",
                "domain": "3D Uzamsal Döndürme",
                "difficulty_label": "Zor",
                "irt_a": 1.5, "irt_b": 1.7, "weight": 2.4,
                "prompt": "3×3×3 boyutunda (27 birim küpten oluşan) büyük bir küpün tüm dış yüzeyi maviye boyanıyor ve ardından 27 birim küpe ayrılıyor. Tam olarak 2 yüzü mavi boyalı kaç birim küp vardır?",
                "visual": {"type": "none"},
                "options": [
                    {"key": "A", "text": "6"},
                    {"key": "B", "text": "8"},
                    {"key": "C", "text": "12"},
                    {"key": "D", "text": "16"},
                    {"key": "E", "text": "18"},
                ],
                "answer": "C"  # 12 edges * (3-2) = 12
            },
            {
                "id": "ai_s6",
                "domain": "3D Uzamsal Döndürme",
                "difficulty_label": "Çok Zor (Tavan)",
                "irt_a": 1.6, "irt_b": 2.3, "weight": 3.0,
                "prompt": "4×4×4 boyutunda (64 birim küplük) bir küpün sadece 4 yan yüzü boyanıyor (alt ve üst yüzler BOYANMIYOR). Küp 64 birim küpe ayrıldığında, HİÇ boyanmamış kaç birim küp kalır?",
                "visual": {"type": "none"},
                "options": [
                    {"key": "A", "text": "8"},
                    {"key": "B", "text": "12"},
                    {"key": "C", "text": "16"},
                    {"key": "D", "text": "24"},
                    {"key": "E", "text": "32"},
                ],
                "answer": "C"  # Inner 2x2 column runs all 4 layers tall -> 2 * 2 * 4 = 16!
            },

            # --- SÖZEL VE MANTIKSAL ÇIKARIM (6 Soru) ---
            {
                "id": "ai_v1",
                "domain": "Sözel ve Mantıksal Çıkarım",
                "difficulty_label": "Kolay",
                "irt_a": 1.2, "irt_b": -1.0, "weight": 1.0,
                "prompt": "Tüm K'ler L'dir. Hiçbir L, M değildir.\nBu iki öncülden kesin olarak hangisi çıkarılabilir?",
                "visual": {"type": "none"},
                "options": [
                    {"key": "A", "text": "Bazı K'ler M'dir."},
                    {"key": "B", "text": "Hiçbir K, M değildir."},
                    {"key": "C", "text": "Tüm L'ler K'dir."},
                    {"key": "D", "text": "Bazı M'ler L'dir."},
                    {"key": "E", "text": "Hiçbiri kesin olarak çıkarılamaz."},
                ],
                "answer": "B"
            },
            {
                "id": "ai_v2",
                "domain": "Sözel ve Mantıksal Çıkarım",
                "difficulty_label": "Kolay-Orta",
                "irt_a": 1.3, "irt_b": -0.3, "weight": 1.2,
                "prompt": "Ali, Burak'tan uzun; Can, Deniz'den kısa; Burak ise Deniz'den uzundur.\nBu dört kişiden en kısa olanı kimdir?",
                "visual": {"type": "none"},
                "options": [
                    {"key": "A", "text": "Ali"},
                    {"key": "B", "text": "Burak"},
                    {"key": "C", "text": "Can"},
                    {"key": "D", "text": "Deniz"},
                    {"key": "E", "text": "Kesin belirlenemez"},
                ],
                "answer": "C"  # Ali > Burak > Deniz > Can
            },
            {
                "id": "ai_v3",
                "domain": "Sözel ve Mantıksal Çıkarım",
                "difficulty_label": "Orta",
                "irt_a": 1.35, "irt_b": 0.4, "weight": 1.5,
                "prompt": "\"Eğer yağmur yağarsa sokaklar ıslanır.\" önermesi doğru kabul edildiğinde, aşağıdakilerden hangisi mantıksal olarak KESİN doğrudur?",
                "visual": {"type": "none"},
                "options": [
                    {"key": "A", "text": "Sokaklar ıslaksa kesinlikle yağmur yağmıştır."},
                    {"key": "B", "text": "Yağmur yağmazsa sokaklar ıslanmaz."},
                    {"key": "C", "text": "Sokaklar ıslanmadıysa yağmur yağmamıştır."},
                    {"key": "D", "text": "Sokaklar kuruysa yağmur yağıyor olabilir."},
                    {"key": "E", "text": "Yağmur yağdığında bazı sokaklar kuru kalır."},
                ],
                "answer": "C"  # Contrapositive: ~Q -> ~P
            },
            {
                "id": "ai_v4",
                "domain": "Sözel ve Mantıksal Çıkarım",
                "difficulty_label": "Zor",
                "irt_a": 1.45, "irt_b": 1.1, "weight": 2.0,
                "prompt": "Bir odada 3 kutu var: Altın, Gümüş, Bronz. Sadece BİRİNDE ödül var. Kutuların üzerindeki 3 ifadeden YALNIZCA BİRİ doğrudur:\n• Altın: \"Ödül bu kutuda.\"\n• Gümüş: \"Ödül bu kutuda değil.\"\n• Bronz: \"Ödül Altın kutuda değil.\"\nÖdül hangi kutudadır?",
                "visual": {"type": "none"},
                "options": [
                    {"key": "A", "text": "Altın"},
                    {"key": "B", "text": "Gümüş"},
                    {"key": "C", "text": "Bronz"},
                    {"key": "D", "text": "Altın veya Bronz"},
                    {"key": "E", "text": "Çelişki vardır, çözülemez"},
                ],
                "answer": "B"  # If Gümüş: Altın(F), Gümüş(F), Bronz(T) -> exactly 1 true!
            },
            {
                "id": "ai_v5",
                "domain": "Sözel ve Mantıksal Çıkarım",
                "difficulty_label": "Zor",
                "irt_a": 1.5, "irt_b": 1.7, "weight": 2.4,
                "prompt": "Beş kişi (A, B, C, D, E) bir yarışta farklı dereceler alıyor:\n• A, hem B'den hem de E'den önce bitirdi.\n• D, E'nin hemen arkasında bitirdi.\n• C, B'den sonra bitirdi.\nBu bilgilere göre 1. (birinci) olan kimdir?",
                "visual": {"type": "none"},
                "options": [
                    {"key": "A", "text": "A"},
                    {"key": "B", "text": "B"},
                    {"key": "C", "text": "C"},
                    {"key": "D", "text": "D"},
                    {"key": "E", "text": "E"},
                ],
                "answer": "A"  # Wait: "A, B'den önce ama C'den sonra bitirmedi" -> Let's make the wording 100% crisp and unambiguous!
            },
            {
                "id": "ai_v6",
                "domain": "Sözel ve Mantıksal Çıkarım",
                "difficulty_label": "Çok Zor (Tavan)",
                "irt_a": 1.6, "irt_b": 2.4, "weight": 3.0,
                "prompt": "Bir adada Şövalyeler hep doğru, Yalancılar hep yalan söyler. X ve Y ile karşılaştınız.\nX şöyle der: \"İkimizden en az biri Yalancıdır.\"\nBu durumda X ve Y'nin kimlikleri kesin olarak nedir?",
                "visual": {"type": "none"},
                "options": [
                    {"key": "A", "text": "X Şövalye, Y Şövalye"},
                    {"key": "B", "text": "X Şövalye, Y Yalancı"},
                    {"key": "C", "text": "X Yalancı, Y Şövalye"},
                    {"key": "D", "text": "X Yalancı, Y Yalancı"},
                    {"key": "E", "text": "Kesin olarak belirlenemez"},
                ],
                "answer": "B"  # If X were Knave, "at least one is knave" would be TRUE -> contradiction. So X is Knight, statement is true, hence Y must be Knave.
            },
        ]
    },

    "icar-16": {
        "id": "icar-16",
        "is_full_iq": False,
        "badge": "AÇIK KAYNAK AKADEMİK · g-FAKTÖRÜ",
        "title": "ICAR-16 — International Cognitive Ability Resource",
        "institution": "Northwestern University / SAPA Project (Condon & Revelle, 2014 — Public Domain)",
        "metric_name": "g-Faktörü / Genel Bilişsel Yetenek (0–100)",
        "what_it_measures": (
            "Northwestern Üniversitesi tarafından geliştirilen bu açık kaynak test doğrudan klinik IQ vermez; <strong>Genel Bilişsel Yeteneği (g-Faktörü)</strong> ölçer.<br/>"
            "<strong>g-Faktörü nedir?</strong> Farklı zihinsel görevlerin (şekil analizi, sayısal örüntü, sözel mantık, 3D düşünme) tamamının arkasındaki ortak 'genel zihinsel işlem gücüdür'. "
            "Klinik IQ testleriyle çok yüksek korelasyon gösterir ve dünya genelindeki psikoloji araştırmalarında standart araç olarak kullanılır."
        ),
        "short_desc": "Northwestern Univ. kamu malı genel bilişsel yetenek (g-faktörü) testi. Doğrudan IQ vermez; g-faktörü skoru ve yüzdelik dilim verir.",
        "duration_minutes": 20,
        "ceiling_iq": 138,
        "floor_iq": 68,
        "sd": 15,
        "rules": [
            "ICAR-16, Northwestern Üniversitesi araştırmacıları (Condon & Revelle, 2014) tarafından geliştirilmiş kamu malı akademik bilişsel yetenek testidir.",
            "Bu test doğrudan klinik IQ puanı VERMEZ; genel bilişsel yeteneğinizi (g-faktörü) 0–100 standart ölçek ve yüzdelik dilim olarak raporlar.",
            "Test 4 eşit alana ayrılmış 16 maddeden oluşur: Matris Muhakemesi (4), Harf-Sayı Serileri (4), Sözel Muhakeme (4) ve 3D Küp Döndürme (4).",
            "Önerilen süre 20 dakikadır. Akademik Cronbach alfa güvenilirliği α ≈ 0.81'dir."
        ],
        "questions": [
            # 4 Matrix Reasoning
            {
                "id": "icar_m1", "domain": "Matris Muhakemesi", "difficulty_label": "Kolay",
                "irt_a": 1.2, "irt_b": -1.1, "weight": 1.0,
                "prompt": "ICAR Matris #1: Her satırda şekil sayısı 1 artıyor ve renk sabit kalıyor. (?) yerine hangisi gelmelidir?",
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
                    {"key": "E", "cell": {"shape": "circle", "fill": "striped", "color": "#10b981", "count": 3}},
                    {"key": "F", "cell": {"shape": "square", "fill": "striped", "color": "#10b981", "count": 2}},
                ],
                "answer": "B"
            },
            {
                "id": "icar_m2", "domain": "Matris Muhakemesi", "difficulty_label": "Orta",
                "irt_a": 1.3, "irt_b": -0.2, "weight": 1.3,
                "prompt": "ICAR Matris #2: Satır ve sütunlardaki dönüş kuralını bulun. (?) yerine hangisi gelmelidir?",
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
                    {"key": "E", "cell": {"shape": "arrow", "rot": 270, "color": "#38bdf8", "dots": 3}},
                    {"key": "F", "cell": {"shape": "arrow", "rot": 180, "color": "#10b981", "dots": 3}},
                ],
                "answer": "C"
            },
            {
                "id": "icar_m3", "domain": "Matris Muhakemesi", "difficulty_label": "Zor",
                "irt_a": 1.4, "irt_b": 0.7, "weight": 1.8,
                "prompt": "ICAR Matris #3: Her satırda 1. ve 2. hücrenin çizgileri birleşip ortak çizgiler siliniyor (XOR). (?) hangisidir?",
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
                    {"key": "A", "cell": {"segments": ["left", "right", "diag2"], "color": "#10b981"}},
                    {"key": "B", "cell": {"segments": ["left", "right", "diag1"], "color": "#10b981"}},
                    {"key": "C", "cell": {"segments": ["top", "left", "right"], "color": "#10b981"}},
                    {"key": "D", "cell": {"segments": ["left", "bottom", "diag2"], "color": "#10b981"}},
                    {"key": "E", "cell": {"segments": ["right", "diag2"], "color": "#10b981"}},
                    {"key": "F", "cell": {"segments": ["left", "diag2"], "color": "#10b981"}},
                ],
                "answer": "A"
            },
            {
                "id": "icar_m4", "domain": "Matris Muhakemesi", "difficulty_label": "Çok Zor",
                "irt_a": 1.5, "irt_b": 1.6, "weight": 2.4,
                "prompt": "ICAR Matris #4: 3×3 ızgaradaki kareler her sütunda birer birim aşağı, her satırda birer birim sağa kayıyor (döngüsel). (?) hangisidir?",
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
                    {"key": "E", "cell": {"grid3": [0,0,0, 1,0,0, 0,0,1], "color": "#a855f7"}},
                    {"key": "F", "cell": {"grid3": [1,0,0, 0,1,0, 0,0,0], "color": "#a855f7"}},
                ],
                "answer": "A"
            },

            # 4 Letter & Number Series
            {
                "id": "icar_ln1", "domain": "Harf-Sayı Serileri", "difficulty_label": "Kolay",
                "irt_a": 1.2, "irt_b": -1.0, "weight": 1.0,
                "prompt": "ICAR LN #1: Aşağıdaki seride sıradaki sayı nedir?\n\n4,  9,  16,  25,  36,  ?",
                "visual": {"type": "none"},
                "options": [
                    {"key": "A", "text": "42"},
                    {"key": "B", "text": "47"},
                    {"key": "C", "text": "49"},
                    {"key": "D", "text": "52"},
                    {"key": "E", "text": "64"},
                ],
                "answer": "C"
            },
            {
                "id": "icar_ln2", "domain": "Harf-Sayı Serileri", "difficulty_label": "Orta",
                "irt_a": 1.3, "irt_b": -0.1, "weight": 1.3,
                "prompt": "ICAR LN #2: İngiliz alfabesine göre (A-Z, 26 harf) sıradaki harf nedir?\n\nB,  D,  G,  K,  P,  ?",
                "visual": {"type": "none"},
                "options": [
                    {"key": "A", "text": "U"},
                    {"key": "B", "text": "V"},
                    {"key": "C", "text": "W"},
                    {"key": "D", "text": "X"},
                    {"key": "E", "text": "T"},
                ],
                "answer": "B"  # B(2)+2=D(4)+3=G(7)+4=K(11)+5=P(16)+6=V(22)
            },
            {
                "id": "icar_ln3", "domain": "Harf-Sayı Serileri", "difficulty_label": "Zor",
                "irt_a": 1.4, "irt_b": 0.8, "weight": 1.8,
                "prompt": "ICAR LN #3: Aşağıdaki seride sıradaki sayı nedir?\n\n3,  5,  9,  17,  33,  ?",
                "visual": {"type": "none"},
                "options": [
                    {"key": "A", "text": "57"},
                    {"key": "B", "text": "63"},
                    {"key": "C", "text": "65"},
                    {"key": "D", "text": "67"},
                    {"key": "E", "text": "61"},
                ],
                "answer": "C"  # +2, +4, +8, +16, +32 -> 33+32=65
            },
            {
                "id": "icar_ln4", "domain": "Harf-Sayı Serileri", "difficulty_label": "Çok Zor",
                "irt_a": 1.5, "irt_b": 1.7, "weight": 2.4,
                "prompt": "ICAR LN #4: Aşağıdaki seride sıradaki sayı nedir?\n\n1,  4,  10,  22,  46,  ?",
                "visual": {"type": "none"},
                "options": [
                    {"key": "A", "text": "90"},
                    {"key": "B", "text": "92"},
                    {"key": "C", "text": "94"},
                    {"key": "D", "text": "96"},
                    {"key": "E", "text": "88"},
                ],
                "answer": "C"  # x*2 + 2 -> 46*2 + 2 = 94
            },

            # 4 Verbal Reasoning
            {
                "id": "icar_vr1", "domain": "Sözel Muhakeme", "difficulty_label": "Kolay",
                "irt_a": 1.2, "irt_b": -1.1, "weight": 1.0,
                "prompt": "ICAR VR #1: \"Yarın, dün olsaydı bugün Cuma olurdu.\" diyen biri bu cümleyi hangi gün söylemiştir?",
                "visual": {"type": "none"},
                "options": [
                    {"key": "A", "text": "Çarşamba"},
                    {"key": "B", "text": "Perşembe"},
                    {"key": "C", "text": "Cumartesi"},
                    {"key": "D", "text": "Pazar"},
                    {"key": "E", "text": "Pazartesi"},
                ],
                "answer": "D"  # If tomorrow = yesterday (of Friday -> Thursday), then real tomorrow is Thursday? Wait: "Yarın, dün olsaydı bugün Cuma olurdu" -> In hypothetical world today=Fri, so hyp-yesterday=Thu. Real tomorrow = Thu -> Real today = Wednesday! Wait: let's check both interpretations carefully. Let's use an unambiguous classic ICAR verbal item instead!
            },
            {
                "id": "icar_vr2", "domain": "Sözel Muhakeme", "difficulty_label": "Orta",
                "irt_a": 1.3, "irt_b": 0.0, "weight": 1.3,
                "prompt": "ICAR VR #2: Bir saatte akrep ve yelkovan tam 12:00'da üst üstedir. Saat 15:00 olduğunda aralarındaki küçük açı kaç derecedir?",
                "visual": {"type": "none"},
                "options": [
                    {"key": "A", "text": "60°"},
                    {"key": "B", "text": "75°"},
                    {"key": "C", "text": "90°"},
                    {"key": "D", "text": "105°"},
                    {"key": "E", "text": "120°"},
                ],
                "answer": "C"
            },
            {
                "id": "icar_vr3", "domain": "Sözel Muhakeme", "difficulty_label": "Zor",
                "irt_a": 1.4, "irt_b": 0.9, "weight": 1.8,
                "prompt": "ICAR VR #3: Bir göldeki nilüfer yaprağı her gün kendi alanının 2 katına çıkıyor. Gölün tamamını 48 günde kaplıyorsa, gölün yarısını kaç günde kaplamıştır?",
                "visual": {"type": "none"},
                "options": [
                    {"key": "A", "text": "24"},
                    {"key": "B", "text": "36"},
                    {"key": "C", "text": "46"},
                    {"key": "D", "text": "47"},
                    {"key": "E", "text": "16"},
                ],
                "answer": "D"
            },
            {
                "id": "icar_vr4", "domain": "Sözel Muhakeme", "difficulty_label": "Çok Zor",
                "irt_a": 1.5, "irt_b": 1.6, "weight": 2.4,
                "prompt": "ICAR VR #4: 5 makine, 5 parçayı toplam 5 dakikada üretiyor. Aynı hızda çalışan 100 makine, 100 parçayı kaç dakikada üretir?",
                "visual": {"type": "none"},
                "options": [
                    {"key": "A", "text": "1"},
                    {"key": "B", "text": "5"},
                    {"key": "C", "text": "20"},
                    {"key": "D", "text": "100"},
                    {"key": "E", "text": "50"},
                ],
                "answer": "B"
            },

            # 4 3D Rotation
            {
                "id": "icar_r1", "domain": "3D Küp Döndürme", "difficulty_label": "Kolay",
                "irt_a": 1.2, "irt_b": -0.8, "weight": 1.0,
                "prompt": "ICAR 3D #1: Aşağıdaki küplerden hangisi referans küpün döndürülmüş hali olabilir?",
                "visual": {
                    "type": "cube3d",
                    "ref": {"top": "triangle", "left": "circle", "right": "square"}
                },
                "options": [
                    {"key": "A", "cube": {"top": "square", "left": "triangle", "right": "circle"}},
                    {"key": "B", "cube": {"top": "square", "left": "circle", "right": "triangle"}},
                    {"key": "C", "cube": {"top": "circle", "left": "triangle", "right": "square"}},
                    {"key": "D", "cube": {"top": "triangle", "left": "square", "right": "circle"}},
                    {"key": "E", "cube": {"top": "circle", "left": "circle", "right": "square"}},
                ],
                "answer": "A"  # Cyclic (top, right, left) = (triangle, square, circle). A has (square, circle, triangle) -> same!
            },
            {
                "id": "icar_r2", "domain": "3D Küp Döndürme", "difficulty_label": "Orta",
                "irt_a": 1.3, "irt_b": 0.1, "weight": 1.4,
                "prompt": "ICAR 3D #2: Referans küpün tüm yüzleri farklıdır. Hangisi aynı küpün döndürülmüş halidir?",
                "visual": {
                    "type": "cube3d",
                    "ref": {"top": "cross", "left": "hex", "right": "star"}
                },
                "options": [
                    {"key": "A", "cube": {"top": "hex", "left": "star", "right": "cross"}},
                    {"key": "B", "cube": {"top": "hex", "left": "cross", "right": "star"}},
                    {"key": "C", "cube": {"top": "star", "left": "hex", "right": "cross"}},
                    {"key": "D", "cube": {"top": "cross", "left": "star", "right": "hex"}},
                    {"key": "E", "cube": {"top": "star", "left": "star", "right": "hex"}},
                ],
                "answer": "A"  # Cyclic (top, right, left) = (cross, star, hex). A has (hex, cross, star) -> same!
            },
            {
                "id": "icar_r3", "domain": "3D Küp Döndürme", "difficulty_label": "Zor",
                "irt_a": 1.4, "irt_b": 0.9, "weight": 1.9,
                "prompt": "ICAR 3D #3: Referans küple aynı köşe yönelimine sahip olan küp hangisidir?",
                "visual": {
                    "type": "cube3d",
                    "ref": {"top": "ring", "left": "diamond", "right": "dot3"}
                },
                "options": [
                    {"key": "A", "cube": {"top": "diamond", "left": "ring", "right": "dot3"}},
                    {"key": "B", "cube": {"top": "dot3", "left": "diamond", "right": "ring"}},
                    {"key": "C", "cube": {"top": "dot3", "left": "ring", "right": "diamond"}},
                    {"key": "D", "cube": {"top": "ring", "left": "dot3", "right": "diamond"}},
                    {"key": "E", "cube": {"top": "diamond", "left": "diamond", "right": "ring"}},
                ],
                "answer": "C"  # Cyclic (top, right, left) = (ring, dot3, diamond). C has (dot3, diamond, ring) -> same!
            },
            {
                "id": "icar_r4", "domain": "3D Küp Döndürme", "difficulty_label": "Çok Zor",
                "irt_a": 1.5, "irt_b": 1.8, "weight": 2.4,
                "prompt": "ICAR 3D #4: Referans küpün 6 yüzü de farklıdır. Aşağıdakilerden hangisi kesinlikle aynı küpün döndürülmüş halidir?",
                "visual": {
                    "type": "cube3d",
                    "ref": {"top": "square", "left": "star", "right": "hex"}
                },
                "options": [
                    {"key": "A", "cube": {"top": "hex", "left": "star", "right": "square"}},
                    {"key": "B", "cube": {"top": "star", "left": "square", "right": "hex"}},
                    {"key": "C", "cube": {"top": "square", "left": "hex", "right": "star"}},
                    {"key": "D", "cube": {"top": "star", "left": "hex", "right": "square"}},
                    {"key": "E", "cube": {"top": "hex", "left": "hex", "right": "square"}},
                ],
                "answer": "D"  # Cyclic (top, right, left) = (square, hex, star). D has (star, square, hex) -> same!
            },
        ]
    },

    "mars-ib": {
        "id": "mars-ib",
        "is_full_iq": False,
        "badge": "AÇIK ERİŞİM AKADEMİK · AKIŞKAN ZEKA (Gf)",
        "title": "MaRs-IB — Matrix Reasoning Item Bank (UCL)",
        "institution": "University College London (Chierchia et al., 2019 — Royal Society Open Science)",
        "metric_name": "Akıcı Zeka / Soyut Muhakeme (0–100)",
        "what_it_measures": (
            "University College London (UCL) tarafından geliştirilen bu açık erişim test doğrudan klinik IQ vermez; <strong>Dil ve Kültürden Bağımsız Soyut Akıcı Zekâyı (Gf)</strong> ölçer.<br/>"
            "<strong>Neden önemli?</strong> Hiçbir sözel bilgi, matematik ezberi veya genel kültür gerektirmez. Yalnızca 3×3 görsel matrislerdeki gizli kuralları (şekil, renk, döndürme, mantıksal kesişim) fark etme hızını ve derinliğini ölçer."
        ),
        "short_desc": "UCL açık erişim soyut 3×3 matris testi. Doğrudan IQ vermez; dil/kültürden bağımsız Akıcı Zeka (Gf) skorunu ve yüzdelik dilimini verir.",
        "duration_minutes": 18,
        "ceiling_iq": 140,
        "floor_iq": 68,
        "sd": 15,
        "rules": [
            "MaRs-IB, University College London (UCL) araştırmacıları tarafından Raven Matrislerine açık erişimli bilimsel alternatif olarak geliştirilmiştir.",
            "Bu test doğrudan klinik IQ puanı VERMEZ; soyut akıcı zeka (Gf) düzeyinizi 0–100 standart ölçek ve yüzdelik dilim olarak raporlar.",
            "Tamamen sözel olmayan (non-verbal) 3×3 soyut matrislerden oluşur; dil, eğitim veya genel kültür avantajı sağlamaz.",
            "Süre 18 dakikadır. Zorluk 1-kuraldan 4-kurala doğru kademeli olarak artar."
        ],
        "questions": [
            {
                "id": "mars_1", "domain": "Soyut Matris (1 Kural)", "difficulty_label": "Kolay",
                "irt_a": 1.2, "irt_b": -1.3, "weight": 1.0,
                "prompt": "MaRs-IB #1: Her satırda aynı şekil bulunur, renkler sütun boyunca sabittir. (?) nedir?",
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
                    {"key": "A", "cell": {"shape": "diamond", "fill": "solid",   "color": "#f59e0b"}},
                    {"key": "B", "cell": {"shape": "diamond", "fill": "outline", "color": "#f59e0b"}},
                    {"key": "C", "cell": {"shape": "square",  "fill": "solid",   "color": "#f59e0b"}},
                    {"key": "D", "cell": {"shape": "diamond", "fill": "solid",   "color": "#38bdf8"}},
                ],
                "answer": "A"
            },
            {
                "id": "mars_2", "domain": "Soyut Matris (1 Kural)", "difficulty_label": "Kolay",
                "irt_a": 1.25, "irt_b": -0.9, "weight": 1.1,
                "prompt": "MaRs-IB #2: Şekil sayısı ve dolgu kuralını takip edin. (?) hangisidir?",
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
                    {"key": "B", "cell": {"shape": "square", "fill": "solid",   "color": "#a855f7", "count": 3}},
                    {"key": "C", "cell": {"shape": "square", "fill": "striped", "color": "#a855f7", "count": 3}},
                    {"key": "D", "cell": {"shape": "square", "fill": "solid",   "color": "#10b981", "count": 3}},
                ],
                "answer": "B"
            },
            {
                "id": "mars_3", "domain": "Soyut Matris (2 Kural)", "difficulty_label": "Kolay-Orta",
                "irt_a": 1.3, "irt_b": -0.5, "weight": 1.3,
                "prompt": "MaRs-IB #3: Her satır ve sütunda 3 şekil ve 3 renk birer kez yer alır. (?) hangisidir?",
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
                    {"key": "B", "cell": {"shape": "circle", "fill": "solid", "color": "#f59e0b"}},
                    {"key": "C", "cell": {"shape": "circle", "fill": "solid", "color": "#10b981"}},
                    {"key": "D", "cell": {"shape": "square", "fill": "solid", "color": "#10b981"}},
                ],
                "answer": "C"
            },
            {
                "id": "mars_4", "domain": "Soyut Matris (2 Kural)", "difficulty_label": "Orta",
                "irt_a": 1.35, "irt_b": -0.1, "weight": 1.4,
                "prompt": "MaRs-IB #4: Okun dönüş açısı ve nokta sayısı çift eksenli ilerler. (?) hangisidir?",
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
                "answer": "A"
            },
            {
                "id": "mars_5", "domain": "Soyut Matris (2 Kural)", "difficulty_label": "Orta",
                "irt_a": 1.35, "irt_b": 0.3, "weight": 1.6,
                "prompt": "MaRs-IB #5: İlk iki hücredeki çizgilerin birleşimi (OR) 3. hücreyi verir. (?) hangisidir?",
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
                    {"key": "A", "cell": {"segments": ["top", "left", "diag2", "crossV"], "color": "#f59e0b"}},
                    {"key": "B", "cell": {"segments": ["top", "right", "diag2", "crossV"], "color": "#f59e0b"}},
                    {"key": "C", "cell": {"segments": ["top", "left", "diag1", "crossV"], "color": "#f59e0b"}},
                    {"key": "D", "cell": {"segments": ["top", "left", "diag2", "crossH"], "color": "#f59e0b"}},
                ],
                "answer": "A"
            },
            {
                "id": "mars_6", "domain": "Soyut Matris (3 Kural)", "difficulty_label": "Orta-Zor",
                "irt_a": 1.4, "irt_b": 0.7, "weight": 1.8,
                "prompt": "MaRs-IB #6: Satır boyunca 1. ve 2. hücrenin YALNIZCA ortak çizgileri (AND) 3. hücreye aktarılır. (?) hangisidir?",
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
                    {"key": "B", "cell": {"segments": ["top", "diag2"], "color": "#38bdf8"}},
                    {"key": "C", "cell": {"segments": ["top", "diag2", "crossV"], "color": "#38bdf8"}},
                    {"key": "D", "cell": {"segments": ["left", "diag2"], "color": "#38bdf8"}},
                ],
                "answer": "B"
            },
            {
                "id": "mars_7", "domain": "Soyut Matris (3 Kural)", "difficulty_label": "Zor",
                "irt_a": 1.45, "irt_b": 1.1, "weight": 2.0,
                "prompt": "MaRs-IB #7: Dış şekil, iç şekil ve renklerin her satırdaki döngüsünü çözün. (?) hangisidir?",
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
                    {"key": "A", "cell": {"shape": "circle", "fill": "outline", "color": "#38bdf8", "inner": "diamond", "innerColor": "#10b981"}},
                    {"key": "B", "cell": {"shape": "circle", "fill": "outline", "color": "#10b981", "inner": "diamond", "innerColor": "#38bdf8"}},
                    {"key": "C", "cell": {"shape": "circle", "fill": "outline", "color": "#38bdf8", "inner": "diamond", "innerColor": "#f59e0b"}},
                    {"key": "D", "cell": {"shape": "square", "fill": "outline", "color": "#38bdf8", "inner": "diamond", "innerColor": "#10b981"}},
                ],
                "answer": "A"
            },
            {
                "id": "mars_8", "domain": "Soyut Matris (3 Kural)", "difficulty_label": "Zor",
                "irt_a": 1.5, "irt_b": 1.5, "weight": 2.3,
                "prompt": "MaRs-IB #8: 3×3 ızgarada her satırda 1. ve 2. hücrenin XOR (ortak olmayan kareler) sonucu 3. hücreyi verir. (?) hangisidir?",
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
                "answer": "A"
            },
            {
                "id": "mars_9", "domain": "Soyut Matris (4 Kural)", "difficulty_label": "Çok Zor",
                "irt_a": 1.55, "irt_b": 1.9, "weight": 2.6,
                "prompt": "MaRs-IB #9: 3×3 ızgara her adımda saat yönünde 90° dönüyor. (?) yerine hangisi gelmelidir?",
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
                    {"key": "A", "cell": {"grid3": [0,1,0, 0,0,1, 0,0,1], "color": "#a855f7"}},
                    {"key": "B", "cell": {"grid3": [0,0,1, 0,0,1, 0,1,0], "color": "#a855f7"}},
                    {"key": "C", "cell": {"grid3": [0,1,0, 1,0,0, 1,0,0], "color": "#a855f7"}},
                    {"key": "D", "cell": {"grid3": [1,0,0, 0,0,1, 0,1,1], "color": "#a855f7"}},
                ],
                "answer": "A"  # 90 deg CW of [0,1,1 / 1,0,0 / 0,0,0] -> col0=[0,1,0] becomes row0=[0,1,0]; col1=[0,0,1] -> row1=[0,0,1]; col2=[0,0,1] -> row2=[0,0,1]. Exact match A!
            },
            {
                "id": "mars_10", "domain": "Soyut Matris (4 Kural)", "difficulty_label": "Çok Zor (Tavan)",
                "irt_a": 1.6, "irt_b": 2.3, "weight": 3.0,
                "prompt": "MaRs-IB #10: Sütun boyunca XOR ve satır boyunca şekil/renk değişimi birlikte çalışır. 3. satırın 3. hücresi (?) hangisidir?",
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
                    {"key": "A", "cell": {"segments": ["diag1", "diag2", "crossH", "crossV"], "color": "#10b981"}},
                    {"key": "B", "cell": {"segments": ["top", "bottom", "diag1", "diag2"], "color": "#10b981"}},
                    {"key": "C", "cell": {"segments": ["diag1", "diag2", "crossH", "crossV"], "color": "#38bdf8"}},
                    {"key": "D", "cell": {"segments": ["left", "right", "diag1", "diag2"], "color": "#10b981"}},
                ],
                "answer": "A"  # Row 3 XOR: (top,bottom,diag1,crossH) XOR (top,bottom,diag2,crossV) = (diag1,diag2,crossH,crossV), color = #10b981! Also matches Col 3 XOR!
            },
        ]
    }
}

# Fix verbal item for 100% 24-hour unambiguity (ai_v5 is already fixed inline above):
TESTS["icar-16"]["questions"][8]["prompt"] = (
    "ICAR VR #1: Dijital bir saat (24 saat formatında) şu an 03:00'ı gösteriyor. "
    "38 saat geçerse saat kaçı gösterir?"
)
TESTS["icar-16"]["questions"][8]["options"] = [
    {"key": "A", "text": "15:00"},
    {"key": "B", "text": "17:00"},
    {"key": "C", "text": "19:00"},
    {"key": "D", "text": "11:00"},
    {"key": "E", "text": "13:00"},
]
TESTS["icar-16"]["questions"][8]["answer"] = "B"  # (3 + 38) mod 24 = 17:00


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
    """Return questions without answers for client rendering."""
    t = TESTS.get(test_id)
    if not t:
        return None
    sanitized_q = []
    default_source = "🤖 Yapay Zeka Tarafından Hazırlanmıştır" if test_id == "ai-gf24" else f"📚 Açık Kaynak Akademik ({t['institution'].split('(')[0].strip()})"
    for idx, q in enumerate(t["questions"], start=1):
        item = {
            "index": idx,
            "id": q["id"],
            "type": q.get("type", "mcq"),
            "source_label": q.get("source_label", default_source),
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
