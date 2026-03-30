# GROWI API でページを作成する

GROWIのREST APIを使ってページを作成する手順と、はまりやすいポイントをまとめます。

---

## 前提

- GROWI v7
- APIトークン（レガシー）を使用

---

## APIトークンの種類

GROWIには2種類のAPIトークンがあります。

| 種類 | 発行場所 | 特徴 |
|---|---|---|
| **レガシーAPIトークン** | アカウント設定 > APIトークン設定 | 1ユーザー1つのみ。スコープ設定不可 |
| **アクセストークン**（新形式） | アカウント設定 > アクセストークン | 複数発行・個別削除可。スコープを細かく設定できる |

**推奨はアクセストークンです。** 漏えい時に個別無効化でき、必要最小限の権限に絞れます。

対応エンドポイント数にも差があります。
- **レガシーAPIトークン**: `acceptLegacy: true` が設定されたエンドポイントのみ対応（全体の約1/3）
- **アクセストークン**: ほぼ全エンドポイントに対応

本ドキュメントではレガシーAPIトークンを使った手順を記載しています（→ [はまったポイント](#はまったポイント) 参照）。

---

## 1. APIトークンの取得

1. http://localhost:3000 にログイン
2. 左下のユーザーアイコン → **アカウント設定**
3. **「APIトークン設定」** タブを開く
4. **「トークンを発行・再発行する」** ボタンを押す
5. 表示されたトークンをコピー

---

## 2. 動作確認

認証が通っているか確認するには、`/recent` エンドポイントを使う。

```bash
TOKEN="your-api-token-here"

curl -s \
  -H "Authorization: Bearer ${TOKEN}" \
  "http://localhost:3000/_api/v3/pages/recent"
```

ページ一覧がJSONで返ってくれば認証成功。

---

## 3. ページの作成（curl）

```bash
TOKEN="your-api-token-here"

curl -X POST \
  -H "Authorization: Bearer ${TOKEN}" \
  -H "Content-Type: application/json" \
  -d '{
    "path": "/your/page/path",
    "body": "# ページタイトル\n\n本文をここに書く",
    "grant": 1
  }' \
  "http://localhost:3000/_api/v3/page/"
```

### パラメータ

| パラメータ | 説明 |
|---|---|
| `path` | ページのパス（`/` 始まり） |
| `body` | ページ本文（Markdown） |
| `grant` | 公開範囲（`1`=全員、`2`=ログインユーザーのみ、`4`=自分のみ） |

---

## 4. ページの一括作成（Python）

複数ページをまとめて作成する場合はPythonスクリプトが便利。

```python
import json
import urllib.request
import urllib.error

TOKEN = "your-api-token-here"
BASE_URL = "http://localhost:3000/_api/v3/page/"

def create_page(path, body):
    data = json.dumps({"path": path, "body": body, "grant": 1}).encode()
    req = urllib.request.Request(
        BASE_URL,
        data=data,
        headers={
            "Authorization": f"Bearer {TOKEN}",
            "Content-Type": "application/json"
        },
        method="POST"
    )
    try:
        with urllib.request.urlopen(req) as res:
            result = json.load(res)
            print(f"OK: {path}")
            return result
    except urllib.error.HTTPError as e:
        print(f"ERR: {path} -> {e.code} {e.read().decode()[:100]}")

pages = [
    ("/projects", "# プロジェクト一覧\n\n"),
    ("/projects/project-a", "# project-a\n\n"),
    # 必要なだけ追加
]

for path, body in pages:
    create_page(path, body)
```

---

## はまったポイント

### 1. 認証が通らず `/login` にリダイレクトされる

**症状**
```
HTTP_CODE:302
Found. Redirecting to /login
```

**原因**
テストに使ったエンドポイント（`/_api/v3/me`、`/_api/v3/pages` など）が
レガシーAPIトークンに**非対応**だった。

GROWI v7ではエンドポイントごとに `acceptLegacy: true` が設定されているものだけ
レガシートークンが使える。

**解決策**
レガシートークン対応のエンドポイントを使う。

| 用途 | エンドポイント | レガシー対応 |
|---|---|---|
| 動作確認 | `GET /_api/v3/pages/recent` | ○ |
| ページ作成 | `POST /_api/v3/page/` | ○ |
| ページ更新 | `PUT /_api/v3/page/` | ○ |
| ユーザー情報 | `GET /_api/v3/me` | ✗ |

レガシートークン非対応のエンドポイントを使う場合は、
アカウント設定の **「アクセストークン」**（新形式）を発行して使う必要がある。

---

### 2. ページ作成のエンドポイントURLが違う

**症状**
```
HTTP ERROR: 404
Cannot POST /_api/v3/page/create-page
```

**原因**
エンドポイントは `/_api/v3/page/create-page` ではなく `/_api/v3/page/`（末尾スラッシュ）。

**解決策**
```bash
# ✗ 間違い
POST /_api/v3/page/create-page

# ○ 正しい
POST /_api/v3/page/
```

---

### 3. ヘルスチェックは認証なしで通る

**症状**
`/_api/v3/healthcheck` は `200 OK` を返すが、他のエンドポイントは `302` になる。

**原因**
ヘルスチェックは認証不要のパブリックエンドポイントのため、
トークンが無効でも `200` になる。動作確認には使えない。

**解決策**
動作確認は `/_api/v3/pages/recent` を使う。

---

### 4. `access_token` クエリパラメータはURLエンコードが必要

トークンに `+`、`/`、`=` が含まれる場合、クエリパラメータでそのまま渡すと
文字が壊れて認証失敗する。

```bash
# ✗ そのまま渡すと + がスペースに解釈される
?access_token=lsuR/itTSYqGv1I+o4wK6...

# ○ URLエンコードする
ENCODED=$(python3 -c "import urllib.parse; print(urllib.parse.quote('your-token'))")
?access_token=${ENCODED}
```

`Authorization: Bearer` ヘッダーで渡す方が確実でシンプル。

---

## 参考リンク

- [GROWI REST API v3 公式ドキュメント](https://docs.growi.org/en/api/rest-v3.html)

---

## 参考：主なAPIエンドポイント一覧

| 操作 | メソッド | エンドポイント |
|---|---|---|
| 最近のページ一覧 | GET | `/_api/v3/pages/recent` |
| ページ作成 | POST | `/_api/v3/page/` |
| ページ更新 | PUT | `/_api/v3/page/` |
| ページ情報取得 | GET | `/_api/v3/page/?pageId=<id>` |
| ページ存在確認 | GET | `/_api/v3/page/exist?path=<path>` |
| リビジョン一覧 | GET | `/_api/v3/revisions/list?pageId=<id>` |
| ヘルスチェック | GET | `/_api/v3/healthcheck` |
