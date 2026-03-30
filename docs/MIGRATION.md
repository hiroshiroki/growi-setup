# Redmine Wiki → GROWI 移行ガイド

RedmineのWikiページをGROWIへ移行する手順をまとめます。

---

## 目次

1. [移行の考え方](#1-移行の考え方)
2. [フォーマット変換（Textile → Markdown）](#2-フォーマット変換textile--markdown)
3. [ページの一括インポート（API利用）](#3-ページの一括インポートapi利用)
4. [画像・添付ファイルの移行](#4-画像添付ファイルの移行)
5. [ページ構成の設計](#5-ページ構成の設計)
6. [移行後の確認チェックリスト](#6-移行後の確認チェックリスト)

---

## 1. 移行の考え方

### 一括移行 vs 段階移行

| 方式 | メリット | デメリット |
|---|---|---|
| **一括移行** | 移行完了後すぐに全ページがGROWIで参照できる | 変換精度に限界があり、手動修正が必要なページが出る |
| **段階移行** | 優先度の高いページから品質を確保して移行できる | 移行期間中はRedmineとGROWIを並行運用する必要がある |

ページ数が多い場合は**段階移行**を推奨します。
まず新規ページはGROWIで作成し、過去の重要なページから順次移行するとスムーズです。

### Redmineで残すもの

GROWIはWikiの代替ですが、Redmineのチケット管理・工数管理はそのまま継続できます。

| 機能 | 移行先 |
|---|---|
| WikiページのコンテンツUse | GROWI |
| チケット（Issue）管理 | Redmine のまま継続 |
| 工数管理 | Redmine のまま継続 |

---

## 2. フォーマット変換（Textile → Markdown）

Redmine WikiはTextile記法で書かれており、GROWIはMarkdownです。
**pandoc** を使って一括変換できます。

### pandocのインストール

```bash
# Ubuntu/Debian
sudo apt install -y pandoc

# macOS
brew install pandoc
```

### 単一ファイルの変換

```bash
pandoc -f textile -t gfm input.textile -o output.md
```

### 複数ファイルの一括変換

```bash
# Redmineからエクスポートしたtextileファイルが ./textile/ にある場合
mkdir -p ./markdown
for f in ./textile/*.textile; do
  filename=$(basename "$f" .textile)
  pandoc -f textile -t gfm "$f" -o "./markdown/${filename}.md"
done
```

### 変換後に手動確認が必要な箇所

pandocで自動変換できない・変換精度が低い記法があります。移行後に確認してください。

| Textile記法 | Markdown相当 | 変換精度 |
|---|---|---|
| `h1. 見出し` | `# 見出し` | ○ 自動変換可 |
| `*太字*` | `**太字**` | ○ 自動変換可 |
| `[[ページ名]]` | `[ページ名](/パス)` | △ リンク先パスは手動修正必要 |
| `{{include(ページ名)}}` | GROWIの `$lsx()` で代替 | ✕ 手動対応必要 |
| テーブル記法 | Markdownテーブル | △ 複雑なテーブルは崩れる可能性あり |
| 添付画像参照 | `![alt](URL)` | ✕ 画像URLは移行後に差し替え必要 |

---

## 3. ページの一括インポート（API利用）

変換済みのMarkdownファイルをGROWI APIで一括インポートします。
APIの詳細は [GROWI API利用ガイド](./API.md) を参照してください。

### インポートスクリプト例

```python3
#!/usr/bin/env python3
"""
Redmine WikiページをGROWI APIで一括インポートするスクリプト
"""
import os
import requests
from pathlib import Path

GROWI_URL = "http://localhost:3000"
API_TOKEN = os.environ["GROWI_API_TOKEN"]  # .envで管理
MARKDOWN_DIR = "./markdown"  # 変換済みMarkdownファイルのディレクトリ
BASE_PATH = "/tech/infra/aws"  # GROWIでのインポート先パス

headers = {"Authorization": f"Bearer {API_TOKEN}"}

def import_page(file_path: Path, growi_path: str) -> None:
    """1ページをGROWIにインポートする"""
    body = file_path.read_text(encoding="utf-8")
    payload = {
        "path": growi_path,
        "body": body,
        "grant": 1,  # 1=公開, 2=ログインユーザーのみ
    }
    resp = requests.post(f"{GROWI_URL}/_api/v3/page/", json=payload, headers=headers)
    if resp.ok:
        print(f"OK: {growi_path}")
    else:
        print(f"FAIL: {growi_path} → {resp.status_code} {resp.text}")

for md_file in sorted(Path(MARKDOWN_DIR).glob("*.md")):
    page_name = md_file.stem  # ファイル名（拡張子なし）をページ名に使用
    growi_path = f"{BASE_PATH}/{page_name}"
    import_page(md_file, growi_path)
```

```bash
# 実行
export GROWI_API_TOKEN=your-token-here
python3 import_pages.py
```

> **注意:** 既存パスにページが存在する場合はエラーになります（上書きではなく新規作成）。
> 上書きする場合は `PUT /_api/v3/page/` エンドポイントを使用してください。

---

## 4. 画像・添付ファイルの移行

### 方針

Redmineの添付ファイルはREST APIでダウンロードし、GROWIのページに再アップロードします。
ページ数・添付ファイル数が多い場合は優先度の高いページから手動で対応するのが現実的です。

### Redmineからの添付ファイルダウンロード

```bash
# Redmine APIで添付ファイル一覧を取得
curl -H "X-Redmine-API-Key: ${REDMINE_API_KEY}" \
  "https://your-redmine.example.com/attachments/<attachment_id>.json"

# ダウンロード
curl -H "X-Redmine-API-Key: ${REDMINE_API_KEY}" \
  -o "./attachments/<filename>" \
  "https://your-redmine.example.com/attachments/download/<id>/<filename>"
```

### GROWIへのアップロード

現時点ではGROWI APIを通じたファイルアップロードの自動化は複雑なため、
ページ編集画面へのドラッグ&ドロップによる手動アップロードを推奨します。

---

## 5. ページ構成の設計

Redmineのプロジェクト構造とGROWIのページ階層のマッピング例です。

```
Redmine（プロジェクト別Wiki）    →    GROWI（統合ページ階層）

プロジェクトA / Wiki             →    /projects/project-a/
  トップ                         →      overview
  環境構築                       →      dev/setup
  APIドキュメント                 →      dev/api

プロジェクトB / Wiki             →    /projects/project-b/
  ...

共通Wiki                        →    /tech/
  AWS手順書                     →      infra/aws/
  コーディング規約                →      standards/coding
```

USAGE.md の推奨ページ構成も参考にしてください（[Growi Wiki使い方ガイド](./USAGE.md)）。

---

## 6. 移行後の確認チェックリスト

### コンテンツ確認

- [ ] 見出し・本文が正しく変換されている
- [ ] テーブルが崩れていない
- [ ] コードブロックの言語指定が正しい
- [ ] 内部リンクが正しいGROWIパスに修正されている
- [ ] 画像が表示されている

### GROWI設定確認

- [ ] 全文検索インデックスを再構築した（管理画面 → 全文検索管理）
- [ ] 移行したページのアクセス権限が適切に設定されている
- [ ] Redmineへの導線（GROWI上からRedmineチケットへのリンク）を `request` ページなどに追加した

---

## 参考リンク

- [GROWI API利用ガイド](./API.md)
- [Growi Wiki使い方ガイド](./USAGE.md)
- [pandoc ドキュメント](https://pandoc.org/MANUAL.html)
- [Redmine REST API](https://www.redmine.org/projects/redmine/wiki/Rest_api)
