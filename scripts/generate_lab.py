import json
import os
from pathlib import Path
import subprocess
import sys
import time
import urllib.error
import urllib.request

BACKLOG_PATH = Path("backlog.json")
ROOT_README_PATH = Path("README.md")
API_URL = "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions"
DEFAULT_MODEL = os.getenv("LLM_MODEL", "gemini-2.5-flash")

MAX_ATTEMPTS = 3
API_MAX_RETRIES = 5
RETRYABLE_STATUS_CODES = {429, 500, 502, 503, 504}
REQUIRED_KEYS = ("module_code", "test_code", "lab_readme")


def set_github_output(key: str, value: str) -> None:
    """GitHub Actions adimlari arasinda degisken tasimak icin GITHUB_OUTPUT'a yazar."""
    output_file = os.getenv("GITHUB_OUTPUT")
    if output_file:
        with open(output_file, "a", encoding="utf-8") as f:
            f.write(f"{key}={value}\n")


def get_next_pending_item(backlog: list[dict]) -> dict | None:
    for item in backlog:
        if item.get("status") == "pending":
            return item
    return None


def call_gemini(messages: list[dict]) -> dict:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY ortam degiskeni tanimli degil!")

    payload = {
        "model": DEFAULT_MODEL,
        "messages": messages,
        "temperature": 0.2,
        "response_format": {"type": "json_object"},
    }

    req = urllib.request.Request(
        API_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        },
        method="POST",
    )

    body = None
    for retry in range(1, API_MAX_RETRIES + 1):
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                body = json.loads(resp.read().decode("utf-8"))
            break
        except urllib.error.HTTPError as exc:
            err_body = exc.read().decode("utf-8", errors="ignore")
            if exc.code in RETRYABLE_STATUS_CODES and retry < API_MAX_RETRIES:
                wait_seconds = 5 * (2 ** (retry - 1))
                print(
                    f"Gemini API gecici hata ({exc.code}), "
                    f"{wait_seconds} sn beklenip tekrar denenecek ({retry}/{API_MAX_RETRIES})...",
                    flush=True,
                )
                time.sleep(wait_seconds)
                continue
            raise RuntimeError(f"Gemini API hatasi ({exc.code}): {err_body}") from exc
        except (urllib.error.URLError, TimeoutError) as exc:
            if retry < API_MAX_RETRIES:
                wait_seconds = 5 * (2 ** (retry - 1))
                print(
                    f"Baglanti/zaman asimi hatasi ({exc}), "
                    f"{wait_seconds} sn beklenip tekrar denenecek ({retry}/{API_MAX_RETRIES})...",
                    flush=True,
                )
                time.sleep(wait_seconds)
                continue
            raise RuntimeError(f"Gemini API baglanti hatasi: {exc}") from exc

    raw_content = body["choices"][0]["message"]["content"].strip()
    if raw_content.startswith("```"):
        raw_content = raw_content.strip("`")
        if raw_content.startswith("json"):
            raw_content = raw_content[4:].strip()

    parsed = json.loads(raw_content)
    if not isinstance(parsed, dict):
        raise ValueError("Model ciktisi JSON nesnesi degil.")

    missing = [k for k in REQUIRED_KEYS if k not in parsed or not isinstance(parsed[k], str) or not parsed[k].strip()]
    if missing:
        raise ValueError(
            f"Eksik veya hatali alanlar: {', '.join(missing)}. "
            f"Gelen anahtarlar: {list(parsed.keys())}"
        )

    return parsed


def run_pytest(test_file: Path) -> tuple[bool, str]:
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "-v", str(test_file)],
        capture_output=True,
        text=True,
    )
    output = (result.stdout + "\n" + result.stderr).strip()
    return result.returncode == 0, output


def update_root_readme(item: dict) -> None:
    if not ROOT_README_PATH.exists():
        return

    content = ROOT_README_PATH.read_text(encoding="utf-8")
    marker = "<!-- LABS_LIST -->"
    placeholder = "*İlk otomatik lab Pull Request'i bekleniyor...*"
    new_entry = (
        f"- **[{item['title']}](./labs/{item['id']}/)** "
        f"`{item['category']}` — {item['description']}"
    )

    if new_entry in content:
        return

    content = content.replace(placeholder, "")
    if marker in content:
        content = content.replace(marker, f"{marker}\n{new_entry}", 1)
    else:
        content = content.rstrip() + f"\n\n{new_entry}\n"

    ROOT_README_PATH.write_text(content, encoding="utf-8")


def main() -> None:
    if not BACKLOG_PATH.exists():
        raise FileNotFoundError("backlog.json bulunamadi.")

    backlog = json.loads(BACKLOG_PATH.read_text(encoding="utf-8"))
    item = get_next_pending_item(backlog)

    if not item:
        print("Backlog icinde bekleyen (pending) konu kalmadi.")
        set_github_output("has_item", "false")
        sys.exit(0)

    print(f"Secilen lab: {item['id']} — {item['title']} (Model: {DEFAULT_MODEL})")

    system_prompt = (
        "Sen kidemli bir Yapay Zeka ve Yazilim Muhendisisin. "
        "Verilen muhendislik konusu icin uretim kalitesinde, temiz ve test edilebilir bir Python mini labi uret. "
        "KESIN KURALLAR:\n"
        "1. main.py icinde SADECE Python 3.11 standart kutuphanelerini kullan (math, sqlite3, statistics, dataclasses, collections, typing vb.). Harici pip paketi KULLANMA.\n"
        "2. test_main.py icinde pytest kullanarak main.py'yi test eden en az 3 anlamli birim testi yaz. "
        "Import icin test dosyasinin en ustune 'import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent))' ekle ve 'from main import ...' kullan.\n"
        "3. Testlerdeki beklenen degerleri (assert) matematiksel olarak dikkatlice dogrula.\n"
        "4. README.md dosyasini Turkce, net ve mulakatta anlatilabilir teknik ozet seklinde yaz.\n"
        "5. SADECE asagidaki tam 3 string anahtara sahip duz (ic ice olmayan) bir JSON nesnesi dondur:\n"
        '{"module_code": "...", "test_code": "...", "lab_readme": "..."}'
    )

    user_prompt = (
        f"Lab ID: {item['id']}\n"
        f"Baslik: {item['title']}\n"
        f"Kategori: {item['category']}\n"
        f"Aciklama: {item['description']}\n\n"
        "Tum kodlarin syntax hatasiz ve pytest ile gecerli oldugundan emin ol. "
        "Yaniti mutlaka module_code, test_code ve lab_readme anahtarlariyla JSON olarak ver."
    )

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt},
    ]

    lab_dir = Path("labs") / item["id"]
    lab_dir.mkdir(parents=True, exist_ok=True)
    test_file = lab_dir / "test_main.py"

    passed = False
    last_error = ""

    for attempt in range(1, MAX_ATTEMPTS + 1):
        print(f"--- Deneme {attempt}/{MAX_ATTEMPTS} ---")
        try:
            generated = call_gemini(messages)
        except (ValueError, json.JSONDecodeError) as exc:
            print(f"Deneme {attempt} JSON/format hatasi: {exc}. Tekrar deneniyor...")
            last_error = str(exc)
            messages.append(
                {
                    "role": "user",
                    "content": (
                        f"Onceki yanitin format hatasi verdi: {exc}. "
                        "Lutfen SADECE duz bir JSON nesnesi dondur ve tam olarak su 3 string anahtari kullan: "
                        '"module_code", "test_code", "lab_readme".'
                    ),
                }
            )
            continue

        (lab_dir / "main.py").write_text(generated["module_code"].strip() + "\n", encoding="utf-8")
        (lab_dir / "test_main.py").write_text(generated["test_code"].strip() + "\n", encoding="utf-8")
        (lab_dir / "README.md").write_text(generated["lab_readme"].strip() + "\n", encoding="utf-8")

        passed, test_output = run_pytest(test_file)
        if passed:
            print(f"Basarili! Tum pytest testleri {attempt}. denemede gecti.")
            break

        print(f"Deneme {attempt} pytest basarisiz oldu, hata modele geri gonderiliyor...")
        last_error = test_output
        messages.append({"role": "assistant", "content": json.dumps(generated, ensure_ascii=False)})
        messages.append(
            {
                "role": "user",
                "content": (
                    "Pytest asagidaki hatayi verdi. Hatayi analiz et, main.py veya test_main.py "
                    "dosyalarini duzelt ve tam olarak module_code, test_code, lab_readme anahtarlariyla "
                    f"guncel JSON'u dondur:\n\n{test_output[-2000:]}"
                ),
            }
        )

    if not passed:
        raise RuntimeError(f"{MAX_ATTEMPTS} denemede basarili olunamadi:\n{last_error}")

    item["status"] = "completed"
    BACKLOG_PATH.write_text(
        json.dumps(backlog, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    update_root_readme(item)

    set_github_output("has_item", "true")
    set_github_output("lab_id", item["id"])
    set_github_output("lab_title", item["title"])
    set_github_output("lab_category", item["category"])

    print(f"Lab hazir ve testlerden gecti: {lab_dir}")


if __name__ == "__main__":
    main()
