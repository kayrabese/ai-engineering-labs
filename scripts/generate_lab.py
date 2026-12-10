import json
import os
from pathlib import Path
import sys
import urllib.error
import urllib.request

BACKLOG_PATH = Path("backlog.json")
ROOT_README_PATH = Path("README.md")
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
DEFAULT_MODEL = os.getenv("OPENROUTER_MODEL", "openai/gpt-4o-mini")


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


def call_openrouter(item: dict) -> dict:
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        raise RuntimeError("OPENROUTER_API_KEY ortam degiskeni tanimli degil!")

    system_prompt = (
        "Sen kidemli bir Yapay Zeka ve Yazilim Muhendisisin. "
        "Verilen muhendislik konusu icin uretim kalitesinde, temiz ve test edilebilir bir Python mini labi uret. "
        "KESIN KURALLAR:\n"
        "1. main.py icinde SADECE Python 3.11 standart kutuphanelerini kullan (math, sqlite3, statistics, dataclasses, collections, typing vb.). Harici pip paketi KULLANMA.\n"
        "2. test_main.py icinde pytest kullanarak main.py'yi test eden en az 3 anlamli birim testi yaz. "
        "Import icin test dosyasinin en ustune 'import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent))' ekle ve 'from main import ...' kullan.\n"
        "3. README.md dosyasini Turkce, net ve mulakatta anlatilabilir teknik ozet seklinde yaz.\n"
        "4. SADECE su 3 anahtara sahip gecerli bir JSON nesnesi dondur: module_code, test_code, lab_readme."
    )

    user_prompt = (
        f"Lab ID: {item['id']}\n"
        f"Baslik: {item['title']}\n"
        f"Kategori: {item['category']}\n"
        f"Aciklama: {item['description']}\n\n"
        "Tum kodlarin syntax hatasiz ve pytest ile ilk seferde gecerli oldugundan emin ol."
    )

    payload = {
        "model": DEFAULT_MODEL,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        "temperature": 0.2,
        "response_format": {"type": "json_object"},
    }

    req = urllib.request.Request(
        OPENROUTER_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
            "HTTP-Referer": "https://github.com/ai-engineering-labs",
            "X-Title": "AI Engineering Labs Bot",
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            body = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        err_body = exc.read().decode("utf-8", errors="ignore")
        raise RuntimeError(f"OpenRouter API hatasi ({exc.code}): {err_body}") from exc

    raw_content = body["choices"][0]["message"]["content"].strip()
    if raw_content.startswith("```"):
        raw_content = raw_content.strip("`")
        if raw_content.startswith("json"):
            raw_content = raw_content[4:].strip()

    parsed = json.loads(raw_content)
    for key in ("module_code", "test_code", "lab_readme"):
        if key not in parsed or not isinstance(parsed[key], str):
            raise ValueError(f"Model ciktisinda eksik veya hatali alan: {key}")

    return parsed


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
    generated = call_openrouter(item)

    lab_dir = Path("labs") / item["id"]
    lab_dir.mkdir(parents=True, exist_ok=True)

    (lab_dir / "main.py").write_text(generated["module_code"].strip() + "\n", encoding="utf-8")
    (lab_dir / "test_main.py").write_text(generated["test_code"].strip() + "\n", encoding="utf-8")
    (lab_dir / "README.md").write_text(generated["lab_readme"].strip() + "\n", encoding="utf-8")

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

    print(f"Lab dosyalari olusturuldu: {lab_dir}")


if __name__ == "__main__":
    main()
