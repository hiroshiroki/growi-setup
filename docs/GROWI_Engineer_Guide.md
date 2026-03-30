---
marp: true
theme: gaia
paginate: true
backgroundColor: #0f172a
color: #e2e8f0
style: |
  section {
    font-family: 'Segoe UI', 'Noto Sans JP', sans-serif;
    font-size: 1.1rem;
  }
  section.lead {
    text-align: center;
    justify-content: center;
  }
  h1 {
    color: #38bdf8;
    font-size: 1.8rem;
    border-bottom: 2px solid #0ea5e9;
    padding-bottom: 0.3rem;
    margin-bottom: 0.8rem;
  }
  h2 {
    color: #7dd3fc;
    font-size: 1.3rem;
  }
  table {
    font-size: 0.85rem;
    width: 100%;
    border-collapse: collapse;
  }
  th {
    background-color: #1e3a5f;
    color: #7dd3fc;
    padding: 0.4rem 0.6rem;
  }
  td {
    padding: 0.35rem 0.6rem;
    border-bottom: 1px solid #1e3a5f;
  }
  tr:nth-child(even) td {
    background-color: #0f2a45;
  }
  code {
    background-color: #1e293b;
    color: #86efac;
    padding: 0.1rem 0.3rem;
    border-radius: 3px;
    font-size: 0.9em;
  }
  pre {
    background-color: #1e293b !important;
    border-left: 3px solid #0ea5e9;
    padding: 0.8rem 1rem;
    font-size: 0.78rem;
  }
  pre code {
    background-color: transparent;
    color: #86efac;
    padding: 0;
  }
  ul, ol {
    margin: 0.4rem 0;
    padding-left: 1.4rem;
  }
  li {
    margin: 0.3rem 0;
    line-height: 1.5;
  }
  .columns {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 1.5rem;
  }
  .badge {
    background-color: #0ea5e9;
    color: white;
    padding: 0.1rem 0.5rem;
    border-radius: 12px;
    font-size: 0.75rem;
    margin-left: 0.3rem;
  }
  .center-table {
    display: flex;
    justify-content: center;
  }
  .center-table table {
    width: auto;
    min-width: 85%;
  }
  .warn {
    background-color: #451a03;
    border-left: 3px solid #f59e0b;
    padding: 0.5rem 0.8rem;
    border-radius: 0 4px 4px 0;
    font-size: 0.85rem;
    margin-top: 0.5rem;
  }
---

<!-- _class: lead -->

# GROWI
## エンジニア向け説明資料

チームWikiシステム構築・活用ガイド

2026-03-31

---

# アジェンダ

1. **GROWIとは** — 概要・特徴
2. **システム構成** — アーキテクチャ
3. **主な機能** — 編集・検索・図表
4. **ページ設計** — 推奨ディレクトリ構成
5. **REST API連携** — 自動化・外部連携
6. **AI機能** — ナレッジアシスタント
7. **プラグイン** — 開発チーム向け拡張
8. **セキュリティ・運用** — 設定・バックアップ

---

# GROWIとは

<div class="columns">
<div>

## 概要
- **チームWikiシステム**（OSS）
- Markdownベースでページ作成・編集
- **Docker Composeで5分で構築**
- GitHub Stars: 2,000+
- バージョン: **v7.x**

## 特徴
- 日本語フレンドリーなUI
- ページ階層管理（パスベース）
- Elasticsearch全文検索
- Draw.io統合（図表埋め込み）

</div>
<div>

## ユースケース

| 用途 | 内容 |
|---|---|
| 開発ドキュメント | 設計・仕様・ADR |
| 運用手順書 | インフラ・障害対応 |
| 議事録管理 | スプリント・MTG |
| オンボーディング | 新メンバー向けガイド |
| ナレッジ共有 | How-to・トラブル事例 |

</div>
</div>

---

# システム構成

```
┌──────────────────────────────────────────────────────┐
│                 Docker Compose                        │
│                                                       │
│  ブラウザ                                             │
│     │                                                 │
│     ▼  :3000                                          │
│  ┌────────┐    ┌───────────┐    ┌────────────────┐   │
│  │ GROWI  │───▶│  MongoDB  │    │ Elasticsearch  │   │
│  │  v7.x  │    │   v8.0    │    │     v9.x       │   │
│  │        │◀───│ (データ   │    │  (全文検索)    │   │
│  │        │    │  永続化)  │    └────────────────┘   │
│  └──┬─────┘    └───────────┘           ▲             │
│     │                                  │             │
│     └──────────────────────────────────┘             │
│     │                                                 │
│     ├──▶ pdf-converter :3010  (PDF一括エクスポート)   │
│     └──▶ draw.io        :8080  (図表編集)             │
└──────────────────────────────────────────────────────┘
```

| サービス | イメージ | 役割 |
|---|---|---|
| app | `growilabs/growi:7` | WikiアプリUI |
| mongo | `mongo:8.0` | データ永続化 |
| elasticsearch | カスタムビルド | 全文検索 |
| pdf-converter | `growilabs/pdf-converter:1` | PDFエクスポート |
| drawio | `jgraph/drawio` | 図表編集 |

---

# 主な機能

<div class="columns">
<div>

## 編集機能
- **Markdown記法**（GFM拡張）
- 分割プレビュー（左入力・右表示）
- D&Dファイル・画像アップロード
- Draw.io図表の埋め込み
- MathJax数式サポート
- コメント機能

## 内蔵プラグイン
- `$lsx()` — ページ階層ツリー表示
- `$gallery()` — 添付ファイルギャラリー

</div>
<div>

## 検索機能

| 記法 | 説明 | 例 |
|---|---|---|
| スペース区切り | AND検索 | `AWS EC2` |
| `"..."` | フレーズ検索 | `"環境構築"` |
| `-keyword` | 除外検索 | `手順書 -旧版` |
| `prefix:` | パス絞り込み | `prefix:/tech` |

## ショートカット

| キー | 動作 |
|---|---|
| `e` | ページ編集開始 |
| `Ctrl+S` | 保存 |
| `Esc` | 編集キャンセル |

</div>
</div>

---

# ページ設計（推奨構成）

```
/
├── projects/                    ← プロジェクト別ナレッジ
│   └── project-a/
│       ├── overview             # 概要・目的・メンバー
│       ├── spec/                # 仕様・要件定義
│       ├── architecture/        # 設計・構成図（Draw.io活用）
│       ├── dev/                 # 開発ガイド・環境構築手順
│       ├── ops/                 # 運用・障害対応手順
│       ├── decisions/           # ADR（技術的意思決定の記録）
│       └── minutes/             # 議事録（YYYY-MM-DD形式）
│
├── tech/                        ← 技術資産（プロジェクト横断）
│   ├── standards/               # コーディング規約・設計標準
│   ├── how-to/                  # 技術的なHow-to・チュートリアル
│   ├── infra/                   # インフラ・環境構成
│   └── troubleshooting/         # 障害・トラブル事例集
│
└── team/                        ← チーム共通
    └── onboarding/              # 新メンバー向け導入ガイド
```

> **設計のポイント**: URLがそのままドキュメント階層になるため、
> パスを見ただけで「何が書いてあるか」わかる命名を心がける

---

# REST API連携

## 認証方式

```bash
# アクセストークン（推奨）: スコープ設定可・個別無効化可
curl -H "Authorization: Bearer <token>" http://localhost:3000/_api/v3/...
```

<div class="columns">
<div>

## 主なエンドポイント

| 操作 | メソッド | パス |
|---|---|---|
| 最近のページ一覧 | GET | `/_api/v3/pages/recent` |
| ページ作成 | POST | `/_api/v3/page/` |
| ページ更新 | PUT | `/_api/v3/page/` |
| ページ存在確認 | GET | `/_api/v3/page/exist?path=` |
| ヘルスチェック | GET | `/_api/v3/healthcheck` |

</div>
<div>

## 一括ページ作成（Python）

```python
import json, urllib.request

TOKEN = "your-token"
BASE = "http://localhost:3000/_api/v3/page/"

def create_page(path, body):
    data = json.dumps({
        "path": path,
        "body": body,
        "grant": 1  # 1=全員公開
    }).encode()
    req = urllib.request.Request(
        BASE, data=data,
        headers={
          "Authorization": f"Bearer {TOKEN}",
          "Content-Type": "application/json"
        }, method="POST"
    )
    urllib.request.urlopen(req)
```

</div>
</div>

---

# AI機能（v7.1以降）

<div class="columns">
<div>

## ナレッジアシスタント
- GROWIページをRAGとして活用
- チャット形式で質問・回答
- 最大 **3,000ページ** を参照
- チャット履歴保持（3日間）

**活用例:**
- 「環境構築の手順は？」
- 「EC2インスタンス作成方法は？」
- 「コーディング規約を教えて」

## エディターアシスタント
- 編集中にAIが文章生成
- 選択テキストの書き換え指示
- 「議事録を表形式に整理して」

</div>
<div>

## セットアップ

```yaml
# docker-compose.yml
environment:
  - AI_ENABLED=true
  - OPENAI_SERVICE_TYPE=openai
  - OPENAI_API_KEY=${OPENAI_API_KEY}
  - OPENAI_CHAT_ASSISTANT_MODEL=gpt-4o-mini
```

## 対応サービス

| サービス | サポート |
|---|---|
| OpenAI API | ✅ 公式 |
| Azure OpenAI | 🔜 対応予定 |
| AWS Bedrock | ⚠️ LiteLLM経由（非公式） |

<div class="warn">
⚠️ 機密ページをアシスタント参照対象に含めると、ページ権限を持たないユーザーにも情報が漏れる可能性あり
</div>

</div>
</div>

---

# プラグイン（開発チーム向け）

## インストール方法
管理画面 → プラグイン → GitHubリポジトリのURLを入力するだけ

## 推奨プラグイン

| 優先度 | プラグイン | 活用シーン |
|---|---|---|
| ★★★ | **datatables** | バグ管理表・機能一覧にフィルタ/ソート/CSV出力 |
| ★★★ | **copy-code-to-clipboard** | 手順書コードブロックにワンクリックコピーボタン |
| ★★☆ | **gantt**（コミュニティ） | スプリント計画・マイルストーン管理をWiki内で完結 |
| ★★☆ | **quickchart**（コミュニティ） | バーンダウンチャート・テスト結果グラフをMarkdownで描画 |
| ★☆☆ | **templates-for-office** | 障害報告・リリースノートのテンプレートを標準化 |

## 内蔵済み（追加不要）

| プラグイン | 記法 | 用途 |
|---|---|---|
| lsx | `$lsx(/projects/project-a)` | ページ階層をツリー一覧表示 |
| attachment-refs | `$gallery()` | 添付ファイルをギャラリー表示 |

---

# セキュリティ・運用

<div class="columns">
<div>

## セキュリティ設定

```yaml
# 初回起動前に必ず変更
- PASSWORD_SEED=<openssl rand -hex 32>

# 強制プライベートモード（推奨）
- FORCE_WIKI_MODE='private'

# APIキーは .env で管理
- OPENAI_API_KEY=${OPENAI_API_KEY}
```

**管理画面での設定:**
- ゲストアクセス → **無効**
- ユーザー登録 → **招待制**
- 全文検索インデックス → 初回構築必須

</div>
<div>

## 運用コマンド

```bash
# 起動 / 停止
docker compose up -d
docker compose down

# ログ確認
docker compose logs -f app

# 状態確認
docker compose ps
```

## バックアップ

```bash
# MongoDB バックアップ
docker compose exec mongo \
  mongodump --out /dump
docker cp growi-mongo-1:/dump \
  ./backup-$(date +%Y%m%d)

# リストア
docker cp ./backup-YYYYMMDD \
  growi-mongo-1:/dump
docker compose exec mongo \
  mongorestore /dump
```

</div>
</div>

---

# まとめ

<div class="center-table">

| 機能カテゴリ | ポイント |
|---|---|
| **構築** | Docker Composeで即起動、MongoDB+ES構成 |
| **編集** | Markdown+Draw.io、D&Dアップロード |
| **検索** | Elasticsearch全文検索、豊富な検索オプション |
| **API** | Bearer認証、Pythonで一括操作可能 |
| **AI** | RAGベースのナレッジアシスタント |
| **プラグイン** | UIだけでインストール、datatables等が強力 |
| **セキュリティ** | PASSWORD_SEED変更・プライベートモード必須 |

</div>

<div style="text-align: left">

## 参考リンク

- GROWI公式ドキュメント: `https://docs.growi.org/ja/`
- GROWI GitHub: `https://github.com/growilabs/growi`
- REST API v3: `https://docs.growi.org/en/api/rest-v3.html`

</div>

