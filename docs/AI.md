# GROWI AI機能ガイド

GROWI v7.1以降で利用できるAI機能の概要・セットアップ・使い方をまとめます。

---

## ⚠️ AWS Bedrockについて

**GROWI v7はAWS Bedrockを公式サポートしていません。**

`OPENAI_SERVICE_TYPE` に設定できる値は現時点で `openai`（OpenAI公式API）のみです。
AzureOpenAIは将来対応予定として言及されていますが、BedrockはIssue・PRも含めて対応予定の記載がありません。

Bedrockを利用したい場合は、**LiteLLMプロキシ経由でOpenAI互換APIとして公開する方法**が現実的です（[BedrockをLiteLLM経由で使う](#bedrockをlitellm経由で使う) 参照）。
ただしこれはGROWI非公式の方法のため、動作保証はなく自己検証が必要です。

---

## 目次

1. [AI機能の概要](#1-ai機能の概要)
2. [前提条件](#2-前提条件)
3. [セットアップ手順（OpenAI）](#3-セットアップ手順openai)
4. [BedrockをLiteLLM経由で使う](#bedrockをlitellm経由で使う)
5. [ナレッジアシスタントの使い方](#5-ナレッジアシスタントの使い方)
6. [エディターアシスタントの使い方](#6-エディターアシスタントの使い方)
7. [コスト](#7-コスト)
8. [セキュリティ・プライバシーの注意事項](#8-セキュリティプライバシーの注意事項)

---

## 1. AI機能の概要

| 機能 | 概要 | 導入バージョン |
|---|---|---|
| **ナレッジアシスタント** | GROWI内のページを学習させ、チャット形式で質問に回答 | v7.1.0〜 |
| **エディターアシスタント** | 編集中にAIが文章生成・書き換えを支援 | v7.1.0〜 |

### ナレッジアシスタント

GROWIのページ内容をOpenAIのVector Storeに登録し、RAG（検索拡張生成）として活用する機能。

- チャット形式で「このプロジェクトの環境構築手順は？」などと質問できる
- v7.2以降はユーザーが独自アシスタントを作成・共有可能
- v7.3以降はチャット履歴を保持（最後の会話から3日間）
- 1アシスタントあたり最大3,000ページを参照可能

### エディターアシスタント

ページ編集画面でAIに文章生成・改善を依頼できる機能。

- プロンプトを入力して文章の下書きを生成
- 選択したテキストを書き換え指示
- クイックメニューでよく使うプロンプトを呼び出し
- ナレッジアシスタントと連携してWiki内容に基づいた文章生成も可能

---

## 2. 前提条件

- **GROWIバージョン**: v7.1.0以上
- **AIサービス**: OpenAI API（公式サポート）またはLiteLLM経由のBedrock（非公式）
- **対応サービス一覧**:

| サービス | サポート状況 |
|---|---|
| OpenAI API | ✅ 公式サポート |
| Azure OpenAI | 🔜 将来対応予定 |
| AWS Bedrock | ❌ 非対応（LiteLLM経由で代替可能・要検証） |

### OpenAI使用時の対応モデル

| GROWIバージョン | デフォルトモデル | モデル変更 |
|---|---|---|
| v7.1.0〜v7.1.1 | gpt-4o | 不可 |
| v7.1.2〜 | **gpt-4o-mini** | 環境変数で変更可能 |

---

## 3. セットアップ手順（OpenAI）

### docker-compose.yml の設定

`app` サービスの `environment` に以下を追加する。

```yaml
environment:
  # AI機能の有効化（必須）
  - AI_ENABLED=true
  - OPENAI_SERVICE_TYPE=openai
  - OPENAI_API_KEY=${OPENAI_API_KEY}     # .envで管理推奨

  # モデル指定（任意・v7.1.2以降）
  - OPENAI_CHAT_ASSISTANT_MODEL=gpt-4o-mini

  # 1アシスタントあたりの学習ページ上限（任意・デフォルト3000）
  - OPENAI_LIMIT_LEARNABLE_PAGE_COUNT_PER_ASSISTANT=3000
```

APIキーは `.env` ファイルで管理してdocker-compose.ymlに直接書かないことを推奨。

```bash
# .env ファイル
OPENAI_API_KEY=sk-xxxxxxxxxxxxxxxx
```

設定後、コンテナを再起動する。

```bash
docker compose restart app
```

左サイドバーに **「AI」アイコン** が表示されれば有効化完了。

---

## BedrockをLiteLLM経由で使う

> ⚠️ **非公式の方法です。GROWIによる動作保証はありません。**
> 利用前に検証環境で動作確認してください。

### 仕組み

LiteLLMをOpenAI互換プロキシとして立て、GROWIからはOpenAI APIとして見せる構成。

```
GROWI → LiteLLM（OpenAI互換プロキシ） → AWS Bedrock
```

### docker-compose.yml への追加

```yaml
services:
  litellm:
    image: ghcr.io/berriai/litellm:main-latest
    ports:
      - 127.0.0.1:4000:4000
    environment:
      - AWS_ACCESS_KEY_ID=${AWS_ACCESS_KEY_ID}
      - AWS_SECRET_ACCESS_KEY=${AWS_SECRET_ACCESS_KEY}
      - AWS_DEFAULT_REGION=ap-northeast-1
    command: >
      --model bedrock/anthropic.claude-3-5-sonnet-20241022-v2:0
      --port 4000
    restart: unless-stopped
```

### GROWIの環境変数設定

```yaml
# appサービスのenvironmentに追加
- AI_ENABLED=true
- OPENAI_SERVICE_TYPE=openai
- OPENAI_API_KEY=dummy                  # LiteLLMは認証不要だがGROWIが必須チェックする場合に設定
```

> **注意:** GROWIが `OPENAI_BASE_URL` の上書きに対応しているか未確認のため、
> この構成が動作するかどうかは**実際に検証が必要**です。
> 対応していない場合はGROWIのソースコードに手を加える必要があります。

### Bedrockで使えるモデル例

| モデル | LiteLLM指定名 |
|---|---|
| Claude 3.5 Sonnet v2 | `bedrock/anthropic.claude-3-5-sonnet-20241022-v2:0` |
| Claude 3.5 Haiku | `bedrock/anthropic.claude-3-5-haiku-20241022-v1:0` |
| Amazon Titan | `bedrock/amazon.titan-text-express-v1` |

---

## 5. ナレッジアシスタントの使い方

### チャットの開始

1. 左サイドバーの **「AI」アイコン** をクリック
2. 一覧からアシスタントを選択
3. 質問を入力して送信

### アシスタントの作成（v7.2以降）

1. サイドバーの「AI」→「アシスタントを追加する」
2. アシスタント名・メモ・共有範囲を設定
3. 参照させるページを追加（最大3,000ページ）
4. AIへの指示（回答スタイルなど）を設定
5. 保存してチャット開始

### 活用例

| シーン | 使い方 |
|---|---|
| 新メンバーのオンボーディング | `/team/onboarding` 配下を学習させ「環境構築の手順は？」と質問 |
| AWS手順書の検索 | `/tech/infra/aws` 配下を学習させ「EC2のインスタンス作成手順は？」と質問 |
| 技術標準の確認 | `/tech/standards` を学習させてコーディング規約を即座に参照 |

---

## 6. エディターアシスタントの使い方

1. ページを **編集モード** で開く
2. エディター **左下の「エディターアシスタント」ボタン** をクリック
3. 右サイドバーのフォームにプロンプトを入力して送信
4. 生成された文章を「採用」または「破棄」

テキストを選択した状態でプロンプトを送信すると、選択箇所を書き換えられる。

### 活用例

| シーン | プロンプト例 |
|---|---|
| 議事録の清書 | 「箇条書きをMarkdownの表形式に整理して」 |
| 手順書の作成補助 | 「コマンドの説明を初心者向けに補足して」 |
| 文章の改善 | 「この文章をより簡潔にして」 |

---

## 7. コスト

### OpenAI APIの料金目安

| モデル | 入力 | 出力 |
|---|---|---|
| gpt-4o-mini（デフォルト） | $0.15 / 1Mトークン | $0.60 / 1Mトークン |
| gpt-4o | $2.50 / 1Mトークン | $10.00 / 1Mトークン |

### AWS Bedrock（LiteLLM経由）の料金目安

| モデル | 入力 | 出力 |
|---|---|---|
| Claude 3.5 Sonnet v2 | $0.003 / 1Kトークン | $0.015 / 1Kトークン |
| Claude 3.5 Haiku | $0.0008 / 1Kトークン | $0.004 / 1Kトークン |

Bedrockはスループットモードによって料金体系が異なる。詳細は [AWS Bedrock料金ページ](https://aws.amazon.com/bedrock/pricing/) 参照。

### コスト管理

- `OPENAI_LIMIT_LEARNABLE_PAGE_COUNT_PER_ASSISTANT` で学習ページ数を制限
- スレッドとVector Storeファイルは **デフォルトで1時間ごとに自動削除** される設計
- OpenAIダッシュボードで使用量の上限アラートを設定しておくことを推奨

---

## 8. セキュリティ・プライバシーの注意事項

### 送信されるデータ

| タイミング | 送信先 | 送信内容 |
|---|---|---|
| ページ作成・更新・削除時 | OpenAI（またはBedrock） | ページ本文とメタデータ |
| チャット時 | OpenAI（またはBedrock） | ユーザーの質問テキスト |

OpenAIを使う場合はデータが外部サービスに送信される。
**Bedrockを使う場合はデータがAWS内に留まるため、データガバナンス面で有利。**

### バージョンによる対象ページの違い

| バージョン | 学習対象ページ |
|---|---|
| v7.1 | 公開ページのみ |
| v7.2以降 | プライベートページも含む（アシスタント設定次第） |

### 重要な注意事項

> ⚠️ **機密情報を含むページをアシスタントの参照ページに含めないよう注意してください。**
> アシスタントを共有する場合、参照ページの内容が他のユーザーへの回答に使われる可能性があります。
>
> **【補足】なぜ問題になるのか**
> GROWIのページアクセス権限とアシスタントの共有範囲は**独立しています**。
> たとえば、Aさんが機密ページ（例: `/hr/給与体系`）を参照するアシスタントを作成し、
> そのアシスタントをBさんと共有した場合、Bさんは当該ページへの直接アクセス権がなくても、
> チャットの回答を通じてページの内容を間接的に知ることができてしまいます。
> これはページのアクセス制限が意図せず迂回されるリスクです。

**推奨事項:**
- 機密情報を含むページはアシスタントの参照対象から除外する
- アシスタントの共有範囲を慎重に設定する（全体公開 / チーム限定 / 自分のみ）
- APIキーを `.env` ファイルで管理し、Gitリポジトリにコミットしない

---

## 参考リンク

- [AI連携機能のセットアップ | GROWI 公式ドキュメント](https://docs.growi.org/ja/admin-guide/management-cookbook/setup-ai.html)
- [ナレッジアシスタント | GROWI Docs](https://docs.growi.org/ja/guide/features/ai-knowledge-assistant.html)
- [エディターアシスタント | GROWI Docs](https://docs.growi.org/ja/guide/features/ai-editor-assistant.html)
- [環境変数一覧 | GROWI Docs](https://docs.growi.org/ja/admin-guide/admin-cookbook/env-vars.html)
- [LiteLLM Bedrock対応ドキュメント](https://docs.litellm.ai/docs/providers/bedrock)
- [AWS Bedrock料金](https://aws.amazon.com/bedrock/pricing/)
