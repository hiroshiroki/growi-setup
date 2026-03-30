# Growi Docker Compose セットアップガイド

チームWikiシステム [GROWI](https://github.com/growilabs/growi) をDocker Composeで起動するための設定です。

## 構成

| サービス | バージョン | 役割 |
|---|---|---|
| GROWI | 7.x | WikiアプリケーションUI |
| MongoDB | 8.0 | データ永続化 |
| Elasticsearch | 9.x | 全文検索エンジン |
| pdf-converter | 1.x | PDF一括エクスポート |

### 各サービスの詳細

**GROWI**
WikiアプリケーションのメインUI。ページの作成・編集・閲覧を担う。

**MongoDB**
ページ内容・ユーザー情報・設定など全データを保存するデータベース。GROWIの動作に必須。

**Elasticsearch**
ページの全文検索エンジン。ヘッダーの検索バーで使われる。
使わない場合は削除可能だが、ページ検索が使えなくなる。

**pdf-converter**
複数のWikiページをまとめてPDFとして一括エクスポートする機能のバックエンド。
管理画面の「ページの一括エクスポート」から利用する。
この機能を使わない場合はコンテナごと削除してリソースを節約できる。

---

## クイックスタート

### 1. 起動

```bash
docker compose up -d
```

### 2. アクセス

ブラウザで http://localhost:3000 を開く。
初回は初期設定画面（`/installer`）が表示されるので、管理者アカウントを作成してください。

---

## 運用コマンド

```bash
# 起動
docker compose up -d

# 停止
docker compose down

# ログ確認（アプリのみ）
docker compose logs -f app

# 全サービスの状態確認
docker compose ps

# 再起動
docker compose restart
```

---

## 他のホストからアクセスする場合

デフォルトはlocalhost限定（`127.0.0.1:3000`）です。
LAN内の他のPCからアクセスしたい場合は `docker-compose.yml` を編集してください。

```yaml
# 変更前
services:
  app:
    ports:
      - 127.0.0.1:3000:3000

# 変更後
services:
  app:
    ports:
      - 3000:3000
```

変更後に再起動：

```bash
docker compose down && docker compose up -d
```

---

## アップグレード

> **注意:** アップグレード前に必ず [GROWI 公式ドキュメント](https://docs.growi.org/ja/admin-guide/) のUpgradeセクションを確認してください。

```bash
# 停止
docker compose stop

# 古いコンテナ・イメージを削除
docker compose rm app
docker rmi growilabs/growi:7

# 最新設定を取得してビルド
git pull
docker compose build

# 起動
docker compose up -d
```

---

## データバックアップ

MongoDBのデータはDockerボリュームに保存されています。

```bash
# バックアップ
docker compose exec mongo mongodump --out /dump
docker cp growi-mongo-1:/dump ./backup-$(date +%Y%m%d)

# リストア
docker cp ./backup-YYYYMMDD growi-mongo-1:/dump
docker compose exec mongo mongorestore /dump
```

---

## メモリの調整

メモリに余裕がある場合、Elasticsearchのヒープサイズを増やすと検索が高速になります。
`docker-compose.yml` の以下の値を変更してください（デフォルト: 256m）。

```yaml
environment:
  - "ES_JAVA_OPTS=-Xms2g -Xmx2g"
```

---

## 環境変数（変更不可）

以下は `docker-compose.yml` で設定済みのため、`.env` での上書きは無効です。

| 変数 | 説明 |
|---|---|
| `MONGO_URI` | MongoDB接続先 |
| `ELASTICSEARCH_URI` | Elasticsearch接続先 |
| `PASSWORD_SEED` | パスワードハッシュのseed（初回起動前に変更推奨） |

変更する場合は `docker-compose.yml` を直接編集してください。

---

## トラブルシューティング

### 起動しない場合

```bash
# 全サービスのログを確認
docker compose logs

# コンテナを再作成して起動
docker compose down && docker compose up -d
```

### ポート3000が使用中の場合

`docker-compose.yml` のportsを変更してください。

```yaml
ports:
  - 8080:3000  # 左側のポート番号を変更
```

---

## 参考リンク

- [GROWI 公式ドキュメント（日本語）](https://docs.growi.org/ja/admin-guide/)
- [GROWI GitHub](https://github.com/growilabs/growi)
- [初期設定ガイド](./docs/SETUP.md)
- [Growi Wiki使い方ガイド](./docs/USAGE.md)
- [GROWI API利用ガイド](./docs/API.md)
- [AWS EC2構築ガイド](./docs/EC2.md)
- [プラグインガイド](./docs/PLUGINS.md)
- [AI機能ガイド](./docs/AI.md)
- [Slack連携ガイド](./docs/SLACK.md)
- [AWS IAM Identity Center SSO連携ガイド](./docs/SSO.md)
- [ユーザー管理ガイド](./docs/USER_MANAGEMENT.md)
- [Redmine移行ガイド](./docs/MIGRATION.md)
- [運用ルール・ガバナンス](./docs/GOVERNANCE.md)
