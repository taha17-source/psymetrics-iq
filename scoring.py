import math

IQ_CLASSIFICATION_TABLE = [
    {"min": 140, "max": 160, "label": "Çok Üstün / Olağanüstü", "percentile": "%99.6+", "rarity": "~260'ta 1", "color": "#a855f7"},
    {"min": 130, "max": 139, "label": "Çok Üstün (Mensa Sınırı)", "percentile": "%97.7 – %99.5", "rarity": "~44'te 1", "color": "#38bdf8"},
    {"min": 120, "max": 129, "label": "Üstün Zeka", "percentile": "%90.9 – %97.6", "rarity": "~11'de 1", "color": "#10b981"},
    {"min": 110, "max": 119, "label": "Ortalamanın Üstü", "percentile": "%75.0 – %90.8", "rarity": "~4'te 1", "color": "#34d399"},
    {"min": 90,  "max": 109, "label": "Ortalama / Normal", "percentile": "%25.0 – %74.9", "rarity": "2'de 1 (%50)", "color": "#94a3b8"},
    {"min": 80,  "max": 89,  "label": "Ortalamanın Altı", "percentile": "%9.1 – %24.9", "rarity": "~6'da 1", "color": "#f59e0b"},
    {"min": 70,  "max": 79,  "label": "Sınır Düzey", "percentile": "%2.3 – %9.0", "rarity": "~15'te 1", "color": "#f97316"},
    {"min": 55,  "max": 69,  "label": "Çok Düşük", "percentile": "< %2.3", "rarity": "~44'te 1", "color": "#ef4444"},
]

COGNITIVE_LEVEL_TABLE = [
    {"min": 95, "max": 100, "label": "Çok Yüksek Düzey", "percentile": "%95+", "rarity": "Üst %5", "color": "#a855f7"},
    {"min": 82, "max": 94,  "label": "Yüksek Düzey", "percentile": "%82 – %94", "rarity": "Üst %18", "color": "#38bdf8"},
    {"min": 65, "max": 81,  "label": "Ortalamanın Üstü", "percentile": "%65 – %81", "rarity": "Üst %35", "color": "#10b981"},
    {"min": 35, "max": 64,  "label": "Ortalama / Normal Düzey", "percentile": "%35 – %64", "rarity": "Orta %30", "color": "#94a3b8"},
    {"min": 18, "max": 34,  "label": "Ortalamanın Altı", "percentile": "%18 – %34", "rarity": "Alt %34", "color": "#f59e0b"},
    {"min": 0,  "max": 17,  "label": "Geliştirilmesi Gereken Düzey", "percentile": "< %18", "rarity": "Alt %17", "color": "#ef4444"},
]


def normal_cdf(x: float, mean: float = 100.0, sd: float = 15.0) -> float:
    z = (x - mean) / (sd * math.sqrt(2.0))
    return 0.5 * (1.0 + math.erf(z))


def classify_iq(iq: int) -> dict:
    for row in IQ_CLASSIFICATION_TABLE:
        if iq >= row["min"]:
            return row
    return IQ_CLASSIFICATION_TABLE[-1]


def classify_cognitive(score_100: int) -> dict:
    for row in COGNITIVE_LEVEL_TABLE:
        if score_100 >= row["min"]:
            return row
    return COGNITIVE_LEVEL_TABLE[-1]


def estimate_theta_irt_with_se(responses: list[dict], prior_sd: float = 1.45) -> tuple[float, float]:
    """
    3PL-IRT Bayesian MAP ability estimator + posterior standard error (SE).
    Uses a realistic N(0, prior_sd^2) population prior so short item sets
    do not inflate extreme scores.
    """
    if not responses:
        return 0.0, 1.0

    def log_posterior(theta: float) -> float:
        lp = -0.5 * ((theta / prior_sd) ** 2)
        for item in responses:
            a = item.get("a", 1.3)
            b = item.get("b", 0.0)
            c = item.get("c", 1.0 / max(2, item.get("num_options", 4)))
            exp_val = math.exp(max(-20.0, min(20.0, -a * (theta - b))))
            p = c + (1.0 - c) / (1.0 + exp_val)
            p = max(1e-6, min(1.0 - 1e-6, p))
            lp += math.log(p) if item["is_correct"] else math.log(1.0 - p)
        return lp

    best_theta = 0.0
    best_lp = -1e18
    for step in range(-320, 321, 5):
        t = step / 100.0
        lp = log_posterior(t)
        if lp > best_lp:
            best_lp = lp
            best_theta = t

    low = int(round((best_theta - 0.1) * 1000))
    high = int(round((best_theta + 0.1) * 1000))
    for step in range(low, high + 1):
        t = step / 1000.0
        lp = log_posterior(t)
        if lp > best_lp:
            best_lp = lp
            best_theta = t

    # Posterior information = Prior precision + Fisher information at theta_hat
    info = 1.0 / (prior_sd ** 2)
    for item in responses:
        a = item.get("a", 1.3)
        b = item.get("b", 0.0)
        c = item.get("c", 1.0 / max(2, item.get("num_options", 4)))
        exp_val = math.exp(max(-20.0, min(20.0, -a * (best_theta - b))))
        p = c + (1.0 - c) / (1.0 + exp_val)
        p = max(1e-5, min(1.0 - 1e-5, p))
        num = (a ** 2) * ((p - c) ** 2) * (1.0 - p)
        den = ((1.0 - c) ** 2) * p
        if den > 1e-9:
            info += num / den

    se = 1.0 / math.sqrt(max(0.25, info))
    return best_theta, se


def estimate_theta_irt(responses: list[dict]) -> float:
    theta, _ = estimate_theta_irt_with_se(responses)
    return theta


def score_test_submission(
    test_def: dict,
    answers: dict,
    duration_seconds: int,
    age_group: str = "18-24",
    wmi_norm: dict | None = None,
    psi_norm: dict | None = None,
    item_stats: dict | None = None,
    psi_input_mode: str = "keyboard",
) -> dict:
    questions = test_def["questions"]
    total_q = len(questions)
    is_full_iq = bool(test_def.get("is_full_iq", False))
    item_stats = item_stats or {}

    raw_score = 0
    weighted_score = 0.0
    max_weighted_score = 0.0
    irt_responses = []
    mcq_outcomes = []
    domain_stats = {}
    index_irt = {"PRI": [], "VCI": []}
    wmi_passed_count = None
    psi_correct_count = None
    review_items = []
    mcq_total = 0
    mcq_answered = 0

    for idx, q in enumerate(questions, start=1):
        qid = q["id"]
        domain = q["domain"]
        qtype = q.get("type", "mcq")
        if domain not in domain_stats:
            domain_stats[domain] = {"correct": 0, "total": 0}

        weight = q.get("weight", 1.0)
        max_weighted_score += weight
        user_ans = answers.get(qid)

        if qtype == "digit_span":
            tot_trials = max(1, len(q.get("trials", [])))
            has_data = isinstance(user_ans, dict) and ("passed" in user_ans)
            if has_data:
                try:
                    passed = max(0, min(tot_trials, int(user_ans.get("passed", 0))))
                except (TypeError, ValueError):
                    passed = 0
                wmi_passed_count = passed
            else:
                passed = 0
            domain_stats[domain]["total"] += tot_trials
            domain_stats[domain]["correct"] += passed
            if passed >= tot_trials // 2:
                raw_score += 1
            weighted_score += weight * (passed / tot_trials)
            review_items.append({
                "index": idx,
                "id": qid,
                "type": "digit_span",
                "domain": domain,
                "prompt": q["prompt"],
                "passed": passed,
                "total": tot_trials,
                "is_correct": passed >= tot_trials // 2,
                "explanation": f"8 aşamalı sayı dizisi testinde {passed}/{tot_trials} turu doğru tamamladınız.",
            })
            continue

        if qtype == "symbol_coding":
            has_data = isinstance(user_ans, dict) and ("correct" in user_ans)
            if has_data:
                try:
                    corr = max(0, min(140, int(user_ans.get("correct", 0))))
                    wrong = max(0, min(140, int(user_ans.get("wrong", 0))))
                except (TypeError, ValueError):
                    corr, wrong = 0, 0
                net = max(0, corr - wrong)
                psi_correct_count = net
                if isinstance(user_ans.get("input_mode"), str) and user_ans["input_mode"] in ("touch", "keyboard"):
                    psi_input_mode = user_ans["input_mode"]
            else:
                corr, wrong, net = 0, 0, 0
            domain_stats[domain]["total"] += 60
            domain_stats[domain]["correct"] += min(60, net)
            if net >= 35:
                raw_score += 1
            weighted_score += weight * min(1.0, net / 60.0)
            review_items.append({
                "index": idx,
                "id": qid,
                "type": "symbol_coding",
                "domain": domain,
                "prompt": q["prompt"],
                "correct": corr,
                "wrong": wrong,
                "net": net,
                "is_correct": net >= 35,
                "explanation": f"60 saniyede {corr} doğru, {wrong} yanlış ile net {net} puan elde ettiniz ({'dokunmatik' if psi_input_mode == 'touch' else 'klavye'} normu uygulandı).",
            })
            continue

        # Standard MCQ with Bayesian live 3PL IRT difficulty blending
        mcq_total += 1
        if user_ans is not None and str(user_ans).strip() != "":
            mcq_answered += 1
        domain_stats[domain]["total"] += 1
        user_key = str(user_ans) if user_ans is not None else None
        correct_key = str(q["answer"])
        is_correct = (user_key is not None and user_key == correct_key)
        mcq_outcomes.append((qid, is_correct))
        if is_correct:
            raw_score += 1
            weighted_score += weight
            domain_stats[domain]["correct"] += 1

        prior_b = q.get("irt_b", 0.0)
        num_opts = max(2, len(q.get("options", [])))
        c_guess = 1.0 / num_opts
        st = item_stats.get(qid)
        if st and st["attempts"] >= 15:
            p_emp = st["correct"] / st["attempts"]
            p_adj = max(0.05, min(0.95, (p_emp - c_guess) / max(0.1, 1.0 - c_guess)))
            b_emp = -math.log(p_adj / (1.0 - p_adj)) / q.get("irt_a", 1.3)
            blend_w = min(0.65, st["attempts"] / (st["attempts"] + 30.0))
            eff_b = (1.0 - blend_w) * prior_b + blend_w * b_emp
        else:
            eff_b = prior_b

        item_rec = {
            "a": q.get("irt_a", 1.3),
            "b": eff_b,
            "c": c_guess,
            "num_options": num_opts,
            "is_correct": is_correct,
        }
        irt_responses.append(item_rec)
        idx_code = q.get("index_code")
        if idx_code in index_irt:
            index_irt[idx_code].append(item_rec)

        review_items.append({
            "index": idx,
            "id": qid,
            "type": "mcq",
            "domain": domain,
            "difficulty_label": q.get("difficulty_label", ""),
            "prompt": q["prompt"],
            "visual": q.get("visual", {"type": "none"}),
            "options": q.get("options", []),
            "user_answer": user_key,
            "correct_answer": correct_key,
            "is_correct": is_correct,
            "explanation": q.get("explanation", ""),
        })

    # Realism / validity warning if user rushed through MCQs (< 3 sec per question on average)
    validity_warning = None
    if mcq_total > 0 and duration_seconds < max(20, mcq_total * 3):
        validity_warning = "Test çok kısa sürede bitirildiği için ölçüm güvenilirliği düşük olabilir. Gerçekçi bir sonuç için soruları dikkatle okuyarak çözmeniz önerilir."

    if is_full_iq:
        pri_theta, pri_se = estimate_theta_irt_with_se(index_irt["PRI"], prior_sd=1.45)
        vci_theta, vci_se = estimate_theta_irt_with_se(index_irt["VCI"], prior_sd=1.45)
        pri_iq = max(62, min(145, int(round(100 + 15 * pri_theta))))
        vci_iq = max(62, min(145, int(round(100 + 15 * vci_theta))))

        # Age-normed WMI (Digit Span: 4 forward + 4 backward(3-6))
        wn = wmi_norm or {"mean": 5.1, "sd": 1.4, "live_n": 0, "prior_n": 25}
        wmi_val = wmi_passed_count if wmi_passed_count is not None else 0
        wmi_z = max(-2.4, min(2.4, (wmi_val - wn["mean"]) / max(0.6, wn["sd"])))
        wmi_iq = max(62, min(142, int(round(100.0 + 15.0 * wmi_z))))

        # Age-normed PSI (60s 6-Symbol Coding) adjusted fairly for touch vs keyboard
        pn = psi_norm or {"mean": 54.0, "sd": 10.5, "live_n": 0, "prior_n": 25}
        psi_val = psi_correct_count if psi_correct_count is not None else 0
        eff_psi_mean = pn["mean"] * (0.84 if psi_input_mode == "touch" else 1.0)
        eff_psi_sd = max(3.5, pn["sd"] * (0.90 if psi_input_mode == "touch" else 1.0))
        psi_z = max(-2.4, min(2.4, (psi_val - eff_psi_mean) / eff_psi_sd))
        psi_iq = max(62, min(142, int(round(100.0 + 15.0 * psi_z))))

        # Composite IQ (g-weighted with calibrated 1.32 SD-restoration factor)
        weighted_avg = 0.32 * pri_iq + 0.28 * vci_iq + 0.22 * wmi_iq + 0.18 * psi_iq
        raw_cci = 100.0 + 1.32 * (weighted_avg - 100.0)
        cci = max(60, min(145, int(round(raw_cci))))

        # Combined Standard Error of Measurement (SEM) — realistic ±4 to ±7 band, always symmetric
        sem_pri = min(11.0, pri_se * 15.0)
        sem_vci = min(11.0, vci_se * 15.0)
        sem_wmi = 7.0
        sem_psi = 6.5
        combined_sem = math.sqrt(
            (0.32 * sem_pri) ** 2 + (0.28 * sem_vci) ** 2 + (0.22 * sem_wmi) ** 2 + (0.18 * sem_psi) ** 2
        ) * 1.15
        ci_margin = max(4, min(7, int(round(combined_sem))))
        ci_low = cci - ci_margin
        ci_high = cci + ci_margin

        percentile = round(normal_cdf(cci, 100.0, 15.0) * 100.0, 2)
        cls = classify_iq(cci)

        return {
            "is_full_iq": True,
            "score_label": f"Tahmini IQ (CCI-4 · Yaş {age_group})",
            "primary_score": cci,
            "iq_score": cci,
            "ci_low": ci_low,
            "ci_high": ci_high,
            "ci_margin": ci_margin,
            "percentile": percentile,
            "classification": cls["label"],
            "classification_color": cls["color"],
            "rarity": cls["rarity"],
            "raw_score": raw_score,
            "total_questions": total_q,
            "weighted_score": round(weighted_score, 2),
            "max_weighted_score": round(max_weighted_score, 2),
            "duration_seconds": duration_seconds,
            "domain_breakdown": domain_stats,
            "mcq_outcomes": mcq_outcomes,
            "wmi_raw": wmi_passed_count,
            "psi_raw": psi_correct_count,
            "psi_input_mode": psi_input_mode,
            "validity_warning": validity_warning,
            "review": review_items,
            "norm_info": f"Yaş grubu ({age_group}) kalibre normu · Güven Aralığı: {ci_low} – {ci_high} (±{ci_margin} puan).",
            "index_scores": {
                "Görsel Mantık (PRI)": pri_iq,
                "Sözel Mantık (VCI)": vci_iq,
                "Çalışma Belleği (WMI)": wmi_iq,
                "İşlem Hızı (PSI)": psi_iq,
            },
        }

    theta, se = estimate_theta_irt_with_se(irt_responses, prior_sd=1.45)
    if raw_score == 0:
        pct = 0.5
        std_score_100 = 0
    elif raw_score == total_q:
        pct = 99.0
        std_score_100 = 99
    else:
        pct = max(0.5, min(98.5, round(normal_cdf(100.0 + 15.0 * theta, 100.0, 15.0) * 100.0, 1)))
        std_score_100 = max(1, min(99, int(round(pct))))
    cls = classify_cognitive(std_score_100)

    return {
        "is_full_iq": False,
        "score_label": test_def.get("metric_name", "Bilişsel Yetenek Skoru (0–100)"),
        "primary_score": std_score_100,
        "iq_score": std_score_100,
        "theta": round(theta, 2),
        "percentile": pct,
        "classification": cls["label"],
        "classification_color": cls["color"],
        "rarity": cls["rarity"],
        "raw_score": raw_score,
        "total_questions": total_q,
        "weighted_score": round(weighted_score, 2),
        "max_weighted_score": round(max_weighted_score, 2),
        "duration_seconds": duration_seconds,
        "domain_breakdown": domain_stats,
        "mcq_outcomes": mcq_outcomes,
        "validity_warning": validity_warning,
        "review": review_items,
        "index_scores": None,
    }
