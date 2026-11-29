import hashlib
import json
import os
import sys
import threading
import time
import traceback
import urllib.parse
from collections import defaultdict
from datetime import datetime, timezone
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

import database
import scoring
import tests_data

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_DIR = os.path.join(BASE_DIR, "static")
MAX_BODY_BYTES = 64 * 1024  # 64 KB cap against memory abuse

_RATE_LOCK = threading.Lock()
_RATE_BUCKETS: dict[tuple[str, str], list[float]] = defaultdict(list)

# Pure in-memory live online user tracker (zero database load!)
_ONLINE_LOCK = threading.Lock()
_ONLINE_CLIENTS: dict[str, float] = {}
ONLINE_TTL_SEC = 90.0


def _touch_online(client_key: str) -> int:
    now = time.monotonic()
    cutoff = now - ONLINE_TTL_SEC
    with _ONLINE_LOCK:
        _ONLINE_CLIENTS[client_key] = now
        stale = [k for k, ts in _ONLINE_CLIENTS.items() if ts < cutoff]
        for k in stale:
            del _ONLINE_CLIENTS[k]
        if len(_ONLINE_CLIENTS) > 10000:
            # Emergency cap against synthetic flood
            newest = sorted(_ONLINE_CLIENTS.items(), key=lambda x: x[1], reverse=True)[:5000]
            _ONLINE_CLIENTS.clear()
            _ONLINE_CLIENTS.update(newest)
        return max(1, len(_ONLINE_CLIENTS))



def _check_rate_limit(ip: str, bucket: str, limit: int, window_sec: int) -> bool:
    now = time.monotonic()
    cutoff = now - window_sec
    key = (ip, bucket)
    with _RATE_LOCK:
        hits = [t for t in _RATE_BUCKETS[key] if t > cutoff]
        if len(hits) >= limit:
            _RATE_BUCKETS[key] = hits
            return False
        hits.append(now)
        _RATE_BUCKETS[key] = hits
        if len(_RATE_BUCKETS) > 5000:
            _RATE_BUCKETS.clear()
        return True


class IQRequestHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=STATIC_DIR, **kwargs)

    def _client_ip(self) -> str:
        xff = self.headers.get("X-Forwarded-For", "").strip()
        if xff:
            return xff.split(",")[0].strip()
        return self.client_address[0] if self.client_address else "unknown"

    def _bearer_token(self) -> str:
        auth = self.headers.get("Authorization", "").strip()
        if auth.lower().startswith("bearer "):
            return auth[7:].strip()
        return ""

    def _presence_key(self, qs: dict | None = None) -> str:
        cid = self.headers.get("X-Client-Id", "").strip()
        if not cid and qs:
            cid = (qs.get("cid", [""])[0]).strip()
        if cid and 6 <= len(cid) <= 64:
            return "c:" + cid
        ua = self.headers.get("User-Agent", "")
        raw = f"{self._client_ip()}|{ua}".encode("utf-8", errors="ignore")
        return "i:" + hashlib.sha256(raw).hexdigest()[:16]

    def end_headers(self):
        if getattr(self, "_is_static_req", False):
            self.send_header("Cache-Control", "no-cache")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Referrer-Policy", "strict-origin-when-cross-origin")
        self.send_header(
            "Content-Security-Policy",
            "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; object-src 'none'; frame-ancestors 'none';",
        )
        super().end_headers()

    def _send_json(self, status_code: int, payload: dict):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _read_json_body(self):
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            raise ValueError("Geçersiz Content-Length")
        if length <= 0:
            return {}
        if length > MAX_BODY_BYTES:
            raise OverflowError("İstek boyutu çok büyük.")
        raw = self.rfile.read(length)
        return json.loads(raw.decode("utf-8"))

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path
        qs = urllib.parse.parse_qs(parsed.query)

        if path == "/api/online":
            online_cnt = _touch_online(self._presence_key(qs))
            return self._send_json(200, {"online": online_cnt})

        if path == "/api/ping":
            online_cnt = _touch_online(self._presence_key(qs))
            ok = database.ping()
            return self._send_json(200 if ok else 503, {"ok": ok, "db": "neon" if database.DATABASE_URL else "sqlite", "online": online_cnt})

        if path == "/api/check-username":
            if not _check_rate_limit(self._client_ip(), "check_user", 40, 60):
                return self._send_json(429, {"error": "Çok fazla istek. Lütfen biraz bekleyin."})
            username = (qs.get("username", [""])[0]).strip()
            if len(username) < 2:
                return self._send_json(200, {"available": False, "reason": "En az 2 karakter olmalıdır."})
            try:
                avail = database.check_username_available(username)
            except Exception as exc:
                print(f"[IQ-ERROR] /api/check-username: {exc}")
                return self._send_json(503, {"error": "Veritabanına geçici olarak ulaşılamadı."})
            return self._send_json(200, {"available": avail})

        if path == "/api/me":
            _touch_online(self._presence_key(qs))
            token = self._bearer_token()
            try:
                user = database.get_user_by_token(token)
            except Exception as exc:
                print(f"[IQ-ERROR] /api/me: {exc}")
                return self._send_json(503, {"error": "Veritabanına geçici olarak ulaşılamadı."})
            if not user:
                return self._send_json(401, {"error": "Oturum süresi doldu. Lütfen tekrar giriş yapın."})
            return self._send_json(200, {"user": user})

        if path == "/api/tests":
            _touch_online(self._presence_key(qs))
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
            _touch_online(self._presence_key(qs))
            test_id = qs.get("test_id", ["all"])[0]
            city = qs.get("city", [""])[0]
            try:
                board = database.get_leaderboard(test_id=test_id, city=city, limit=100)
            except Exception as exc:
                print(f"[IQ-ERROR] /api/leaderboard: {exc}")
                return self._send_json(503, {"error": "Liderlik tablosu geçici olarak yüklenemedi."})
            return self._send_json(200, board)

        if path == "/" or path == "":
            self.path = "/index.html"
        self._is_static_req = True
        return super().do_GET()

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path
        ip = self._client_ip()

        if path == "/api/register":
            if not _check_rate_limit(ip, "register", 8, 600):
                return self._send_json(429, {"error": "Çok fazla kayıt denemesi. Lütfen birkaç dakika sonra tekrar deneyin."})
            try:
                body = self._read_json_body()
            except OverflowError:
                return self._send_json(413, {"error": "İstek boyutu sınırı aşıldı."})
            except Exception:
                return self._send_json(400, {"error": "Geçersiz veri formatı."})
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
            if len(password) < 4 or len(password) > 64:
                return self._send_json(400, {"error": "Şifre/PIN 4–64 karakter arasında olmalıdır."})
            if len(city) < 2 or len(city) > 40:
                return self._send_json(400, {"error": "Lütfen geçerli bir şehir seçin veya yazın."})
            if age < 10 or age > 100:
                return self._send_json(400, {"error": "Lütfen geçerli bir yaş girin (10–100)."})

            try:
                user = database.register_user(username, city, age, password, country)
                if not user:
                    return self._send_json(409, {"error": "Bu kullanıcı adı zaten alınmış. Kendi hesabınızsa 'Giriş Yap' sekmesinden girin."})
                token = database.create_session(user["id"])
                return self._send_json(201, {"user": user, "token": token})
            except Exception as exc:
                print(f"[IQ-ERROR] /api/register: {exc}\n{traceback.format_exc()}")
                return self._send_json(503, {"error": "Kayıt sırasında geçici veritabanı hatası oluştu. Lütfen tekrar deneyin."})

        if path == "/api/login":
            if not _check_rate_limit(ip, "login", 12, 300):
                return self._send_json(429, {"error": "Çok fazla hatalı giriş denemesi. Lütfen 5 dakika sonra tekrar deneyin."})
            try:
                body = self._read_json_body()
            except OverflowError:
                return self._send_json(413, {"error": "İstek boyutu sınırı aşıldı."})
            except Exception:
                return self._send_json(400, {"error": "Geçersiz veri formatı."})
            if not isinstance(body, dict):
                return self._send_json(400, {"error": "JSON nesnesi bekleniyor."})

            username = str(body.get("username") or "").strip()
            password = str(body.get("password") or "")
            if len(username) < 2 or len(password) < 4:
                return self._send_json(400, {"error": "Kullanıcı adı ve şifrenizi girin."})

            try:
                res = database.login_user(username, password)
                if not res:
                    return self._send_json(401, {"error": "Kullanıcı adı veya şifre hatalı."})
                token = database.create_session(res["id"])
                return self._send_json(200, {"user": res, "token": token})
            except Exception as exc:
                print(f"[IQ-ERROR] /api/login: {exc}\n{traceback.format_exc()}")
                return self._send_json(503, {"error": "Giriş sırasında geçici veritabanı hatası oluştu. Lütfen tekrar deneyin."})

        if path == "/api/logout":
            try:
                self._read_json_body()
            except Exception:
                pass
            token = self._bearer_token()
            if token:
                try:
                    database.revoke_session(token)
                except Exception:
                    pass
            return self._send_json(200, {"ok": True})

        if path == "/api/submit":
            if not _check_rate_limit(ip, "submit", 20, 600):
                return self._send_json(429, {"error": "Çok sık test gönderimi. Lütfen biraz bekleyin."})
            token = self._bearer_token()
            try:
                user = database.get_user_by_token(token)
            except Exception as exc:
                print(f"[IQ-ERROR] /api/submit auth: {exc}")
                return self._send_json(503, {"error": "Veritabanı uyanıyor, lütfen tekrar deneyin."})
            if not user:
                return self._send_json(401, {"error": "Oturum doğrulanamadı. Lütfen tekrar giriş yapın."})

            try:
                body = self._read_json_body()
            except OverflowError:
                return self._send_json(413, {"error": "İstek boyutu sınırı aşıldı."})
            except Exception:
                return self._send_json(400, {"error": "Geçersiz veri formatı."})
            if not isinstance(body, dict):
                return self._send_json(400, {"error": "JSON nesnesi bekleniyor."})

            test_id = body.get("test_id")
            answers = body.get("answers", {})
            psi_input_mode = body.get("psi_input_mode", "keyboard")
            if psi_input_mode not in ("keyboard", "touch"):
                psi_input_mode = "keyboard"

            if not isinstance(test_id, str):
                return self._send_json(400, {"error": "Geçersiz test kimliği."})
            if not isinstance(answers, dict):
                return self._send_json(400, {"error": "Geçersiz yanıt formatı."})
            try:
                duration_seconds = max(1, min(7200, int(body.get("duration_seconds", 1))))
            except (TypeError, ValueError):
                duration_seconds = 1

            test_def = tests_data.TESTS.get(test_id)
            if not test_def:
                return self._send_json(404, {"error": "Test bulunamadı."})

            age_group = user.get("age_group", "18-24")
            try:
                wmi_norm, psi_norm, item_stats = database.get_scoring_context(age_group)
            except Exception as exc:
                print(f"[IQ-WARN] get_scoring_context fallback: {exc}")
                wmi_norm, psi_norm, item_stats = None, None, {}

            result = scoring.score_test_submission(
                test_def,
                answers,
                duration_seconds,
                age_group=age_group,
                wmi_norm=wmi_norm,
                psi_norm=psi_norm,
                item_stats=item_stats,
                psi_input_mode=psi_input_mode,
            )

            valid_qids = {q["id"] for q in test_def["questions"]}
            answered_count = sum(
                1 for qid, v in answers.items()
                if qid in valid_qids and v not in (None, "", {}, [])
            )
            is_valid_norm_sample = (
                (duration_seconds >= 45)
                and (answered_count >= max(1, len(test_def["questions"]) // 2))
                and (result.get("validity_warning") is None)
            )
            mcq_outcomes = result.pop("mcq_outcomes", [])
            wmi_raw = result.pop("wmi_raw", None)
            psi_raw = result.pop("psi_raw", None)
            review = result.pop("review", [])

            # 1. CRITICAL FIRST: Persist the user's attempt and get rankings in a single DB connection
            try:
                attempt_id, rankings = database.save_attempt_and_get_rankings(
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
            except Exception as exc:
                print(f"[IQ-ERROR] save_attempt failed: {exc}\n{traceback.format_exc()}")
                return self._send_json(503, {"error": "Sonuç kaydedilirken geçici veritabanı hatası oluştu. Lütfen 'Bitir' butonuna tekrar basın."})

            # 2. NON-CRITICAL SECOND: Update live norms & item stats (failure here NEVER loses the user's score)
            if is_valid_norm_sample:
                try:
                    database.update_live_stats_batch(
                        mcq_outcomes=mcq_outcomes,
                        age_group=age_group,
                        wmi_raw=wmi_raw,
                        psi_raw=(psi_raw if psi_input_mode == "keyboard" else None),
                    )
                except Exception as exc:
                    print(f"[IQ-WARN] Live stats update skipped (attempt {attempt_id} already saved): {exc}")

            now_utc = datetime.now(timezone.utc)
            cert_id = f"PM-{now_utc.strftime('%Y%m')}-{attempt_id:05d}"

            return self._send_json(200, {
                "attempt_id": attempt_id,
                "certificate_id": cert_id,
                "completed_at": now_utc.isoformat(),
                "user": user,
                "test_id": test_id,
                "test_name": test_def["title"],
                "what_it_measures": test_def.get("what_it_measures", ""),
                "result": result,
                "rankings": rankings,
                "review": review,
                "classification_table": scoring.IQ_CLASSIFICATION_TABLE,
            })

        return self._send_json(404, {"error": "Endpoint bulunamadı."})

    def log_message(self, format, *args):
        print(f"[IQ-SERVER] {self._client_ip()} - {format % args}")


class PsyMetricsHTTPServer(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True

    def handle_error(self, request, client_address):
        _, exc_val, _ = sys.exc_info()
        if isinstance(exc_val, (BrokenPipeError, ConnectionResetError, TimeoutError)):
            return
        super().handle_error(request, client_address)


def run(port: int | None = None):
    database.init_db()
    env_port = os.environ.get("PORT")
    listen_port = int(env_port) if env_port else (port or 8765)
    host = "0.0.0.0" if env_port else "127.0.0.1"
    server = PsyMetricsHTTPServer((host, listen_port), IQRequestHandler)
    print(f"PsyMetrics IQ Test Platformu hazır: http://{host}:{listen_port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nSunucu kapatılıyor...")
        server.server_close()


if __name__ == "__main__":
    run()
