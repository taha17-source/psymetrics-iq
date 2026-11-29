import json
import os
import urllib.parse
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

import database
import scoring
import tests_data

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_DIR = os.path.join(BASE_DIR, "static")


class IQRequestHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=STATIC_DIR, **kwargs)

    def _send_json(self, status_code: int, payload: dict):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _read_json_body(self):
        length = int(self.headers.get("Content-Length", "0"))
        if length <= 0:
            return {}
        raw = self.rfile.read(length)
        return json.loads(raw.decode("utf-8"))

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path
        qs = urllib.parse.parse_qs(parsed.query)

        if path == "/api/check-username":
            username = (qs.get("username", [""])[0]).strip()
            if len(username) < 2:
                return self._send_json(200, {"available": False, "reason": "En az 2 karakter olmalıdır."})
            avail = database.check_username_available(username)
            return self._send_json(200, {"available": avail})

        if path == "/api/me":
            raw_id = qs.get("user_id", [""])[0]
            try:
                uid = int(raw_id)
            except (TypeError, ValueError):
                return self._send_json(400, {"error": "Geçersiz kullanıcı kimliği."})
            user = database.get_user(uid)
            if not user:
                return self._send_json(404, {"error": "Hesap bulunamadı."})
            return self._send_json(200, {"user": user})

        if path == "/api/tests":
            return self._send_json(200, {
                "tests": tests_data.get_public_test_list(),
                "classification_table": scoring.IQ_CLASSIFICATION_TABLE,
                "cognitive_table": scoring.COGNITIVE_LEVEL_TABLE,
            })

        if path.startswith("/api/tests/"):
            test_id = path.split("/api/tests/", 1)[1].strip("/")
            data = tests_data.get_public_test_questions(test_id)
            if not data:
                return self._send_json(404, {"error": "Test bulunamadı."})
            return self._send_json(200, data)

        if path == "/api/leaderboard":
            test_id = qs.get("test_id", ["all"])[0]
            city = qs.get("city", [""])[0]
            board = database.get_leaderboard(test_id=test_id, city=city, limit=100)
            return self._send_json(200, board)

        # Serve static files; default to index.html
        if path == "/" or path == "":
            self.path = "/index.html"
        return super().do_GET()

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        if path == "/api/register":
            try:
                body = self._read_json_body()
            except Exception:
                return self._send_json(400, {"error": "Geçersiz JSON verisi."})
            if not isinstance(body, dict):
                return self._send_json(400, {"error": "JSON nesnesi bekleniyor."})

            username = str(body.get("username") or "").strip()
            password = str(body.get("password") or "")
            city = str(body.get("city") or "").strip()
            try:
                age = int(body.get("age", 22))
            except (TypeError, ValueError):
                return self._send_json(400, {"error": "Lütfen geçerli bir yaş girin (10–100)."})
            country = str(body.get("country") or "Türkiye").strip() or "Türkiye"

            if len(username) < 2 or len(username) > 28:
                return self._send_json(400, {"error": "Kullanıcı adı 2–28 karakter arasında olmalıdır."})
            if len(password) < 4:
                return self._send_json(400, {"error": "Şifre/PIN en az 4 karakter olmalıdır."})
            if len(city) < 2:
                return self._send_json(400, {"error": "Lütfen geçerli bir şehir seçin veya yazın."})
            if age < 10 or age > 100:
                return self._send_json(400, {"error": "Lütfen geçerli bir yaş girin (10–100)."})

            user = database.register_user(username, city, age, password, country)
            if not user:
                return self._send_json(409, {"error": "Bu kullanıcı adı zaten alınmış. Kendi hesabınızsa 'Giriş Yap' sekmesinden girin."})
            return self._send_json(201, {"user": user})

        if path == "/api/login":
            try:
                body = self._read_json_body()
            except Exception:
                return self._send_json(400, {"error": "Geçersiz JSON verisi."})
            if not isinstance(body, dict):
                return self._send_json(400, {"error": "JSON nesnesi bekleniyor."})

            username = str(body.get("username") or "").strip()
            password = str(body.get("password") or "")
            if len(username) < 2 or len(password) < 4:
                return self._send_json(400, {"error": "Kullanıcı adı ve şifrenizi girin."})

            res = database.login_user(username, password)
            if res is None:
                return self._send_json(404, {"error": "Bu kullanıcı adı bulunamadı. Önce 'Kayıt Ol' sekmesinden hesap açın."})
            if res is False:
                return self._send_json(401, {"error": "Şifre/PIN hatalı."})
            return self._send_json(200, {"user": res})

        if path == "/api/submit":
            try:
                body = self._read_json_body()
            except Exception:
                return self._send_json(400, {"error": "Geçersiz JSON verisi."})
            if not isinstance(body, dict):
                return self._send_json(400, {"error": "JSON nesnesi bekleniyor."})

            user_id = body.get("user_id")
            test_id = body.get("test_id")
            answers = body.get("answers", {})
            if not isinstance(user_id, int) or isinstance(user_id, bool):
                return self._send_json(400, {"error": "Geçersiz kullanıcı kimliği."})
            if not isinstance(test_id, str):
                return self._send_json(400, {"error": "Geçersiz test kimliği."})
            if not isinstance(answers, dict):
                return self._send_json(400, {"error": "Geçersiz yanıt formatı."})
            try:
                duration_seconds = max(1, int(body.get("duration_seconds", 1)))
            except (TypeError, ValueError):
                duration_seconds = 1

            user = database.get_user(user_id)
            if not user:
                return self._send_json(400, {"error": "Geçersiz kullanıcı oturumu."})

            test_def = tests_data.TESTS.get(test_id)
            if not test_def:
                return self._send_json(404, {"error": "Test bulunamadı."})

            age_group = user.get("age_group", "18-24")
            wmi_norm = database.get_effective_age_norm("wmi", age_group)
            psi_norm = database.get_effective_age_norm("psi", age_group)
            item_stats = database.get_all_item_stats()

            result = scoring.score_test_submission(
                test_def, answers, duration_seconds,
                age_group=age_group, wmi_norm=wmi_norm, psi_norm=psi_norm, item_stats=item_stats,
            )

            # Outlier & bot protection: count only valid question IDs with non-empty answers
            valid_qids = {q["id"] for q in test_def["questions"]}
            answered_count = sum(
                1 for qid, v in answers.items()
                if qid in valid_qids and v not in (None, "", {}, [])
            )
            is_valid_norm_sample = (duration_seconds >= 30) and (answered_count >= max(1, len(test_def["questions"]) // 2))
            mcq_outcomes = result.pop("mcq_outcomes", [])
            wmi_raw = result.pop("wmi_raw", None)
            psi_raw = result.pop("psi_raw", None)
            if is_valid_norm_sample:
                database.update_item_stats(mcq_outcomes)
                if wmi_raw is not None:
                    database.update_age_norm("wmi", age_group, float(wmi_raw))
                if psi_raw is not None:
                    database.update_age_norm("psi", age_group, float(psi_raw))
            attempt_id = database.save_attempt(
                user_id=user["id"],
                test_id=test_id,
                test_name=test_def["title"],
                raw_score=result["raw_score"],
                total_questions=result["total_questions"],
                weighted_score=result["weighted_score"],
                max_weighted_score=result["max_weighted_score"],
                iq_score=result["iq_score"],
                percentile=result["percentile"],
                classification=result["classification"],
                duration_seconds=duration_seconds,
                domain_breakdown_json=json.dumps(result["domain_breakdown"], ensure_ascii=False),
            )
            rankings = database.get_rankings_for_attempt(attempt_id)

            return self._send_json(200, {
                "attempt_id": attempt_id,
                "user": user,
                "test_id": test_id,
                "test_name": test_def["title"],
                "what_it_measures": test_def.get("what_it_measures", ""),
                "result": result,
                "rankings": rankings,
                "classification_table": scoring.IQ_CLASSIFICATION_TABLE,
            })

        return self._send_json(404, {"error": "Endpoint bulunamadı."})

    def log_message(self, format, *args):
        # Clean concise server log
        print(f"[IQ-SERVER] {self.address_string()} - {format % args}")


def run(port: int | None = None):
    database.init_db()
    env_port = os.environ.get("PORT")
    listen_port = int(env_port) if env_port else (port or 8765)
    host = "0.0.0.0" if env_port else "127.0.0.1"
    server = ThreadingHTTPServer((host, listen_port), IQRequestHandler)
    print(f"Psikometrik IQ Test Platformu hazır: http://{host}:{listen_port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nSunucu kapatılıyor...")
        server.server_close()


if __name__ == "__main__":
    run()
