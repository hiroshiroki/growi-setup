# GROWI Slack連携ガイド

GROWIのページ更新などをSlackへ通知する設定手順をまとめます。

---

## 目次

1. [連携方式の選択](#1-連携方式の選択)
2. [Incoming Webhook方式](#2-incoming-webhook方式)
3. [Slack App方式（公式推奨）](#3-slack-app方式公式推奨)
4. [通知の設定](#4-通知の設定)
5. [トラブルシューティング](#5-トラブルシューティング)

---

## 1. 連携方式の選択

| 方式 | 特徴 | 推奨シーン |
|---|---|---|
| **Incoming Webhook** | 設定が簡単。通知の送信のみ | まず試したい・小規模チーム |
| **Slack App（公式推奨）** | 通知先チャンネルをGROWI側で柔軟に設定可能。Slack側でページ作成コマンドも使える | 本格運用・チャンネルを細かく使い分けたい場合 |

---

## 2. Incoming Webhook方式

### Slack側の設定

1. [Slack API](https://api.slack.com/apps) にアクセス →「Create New App」→「From scratch」
2. App名（例: `GROWI通知`）とワークスペースを選択して作成
3. 左メニュー「Incoming Webhooks」→「Activate Incoming Webhooks」をONにする
4. 「Add New Webhook to Workspace」→ 通知先チャンネルを選択 → 許可
5. 発行された Webhook URL をコピー（`https://hooks.slack.com/services/...`）

### GROWI側の設定

1. 管理メニュー → **外部連携** → **Slack連携**
2. 「Incoming Webhook」タブを選択
3. Webhook URL を貼り付けて保存
4. 「テスト通知」でSlackにメッセージが届くことを確認

---

## 3. Slack App方式（公式推奨）

### Slack App の作成

1. [Slack API](https://api.slack.com/apps) →「Create New App」→「From scratch」
2. App名・ワークスペースを設定して作成
3. 左メニュー「OAuth & Permissions」→「Bot Token Scopes」に以下を追加:

| スコープ | 用途 |
|---|---|
| `chat:write` | チャンネルへのメッセージ送信 |
| `channels:join` | パブリックチャンネルへの自動参加 |

4. 「Install to Workspace」→ 許可
5. 「Bot User OAuth Token」（`xoxb-...`）をコピー

### GROWI側の設定

1. 管理メニュー → **外部連携** → **Slack連携**
2. 「Slack App」タブを選択
3. Bot Token（`xoxb-...`）を入力して保存
4. 「テスト通知」で動作確認

---

## 4. 通知の設定

### 通知するイベントの選択

管理メニュー → 外部連携 → Slack連携 → 通知設定

| イベント | 説明 |
|---|---|
| ページ作成 | 新規ページが作成されたとき |
| ページ更新 | ページが編集・保存されたとき |
| コメント | ページにコメントが投稿されたとき |

### ページごとの通知チャンネル設定

Slack App方式では、ページ編集画面からそのページの更新通知先チャンネルを個別に指定できます。

1. ページを編集モードで開く
2. 右上の「Slack通知」アイコンをクリック
3. 通知先チャンネル名（例: `#wiki-updates`）を入力
4. 「更新」ボタンで保存

---

## 5. トラブルシューティング

### 通知が届かない

```bash
# GROWIのログを確認
docker compose logs -f app | grep -i slack
```

- Webhook URLが正しいか確認
- Slack Appがチャンネルに招待されているか確認（`/invite @アプリ名` をチャンネルで実行）
- GROWIコンテナからSlack APIへの外部通信が許可されているか確認

### テスト通知は届くがページ更新で届かない

- 通知設定で対象イベントが有効になっているか確認
- ページごとの通知設定で通知先チャンネルが指定されているか確認

---

## 参考リンク

- [Slack連携 | GROWI 公式ドキュメント](https://docs.growi.org/ja/admin-guide/management-cookbook/slack-integration/)
- [管理者向けセットアップガイド](../README.md)
