# GROWI AWS EC2 構築ガイド

GROWIをAWS EC2上にDocker Composeで構築する手順と考慮事項をまとめます。

---

## 目次

1. [EC2インスタンス選定](#1-ec2インスタンス選定)
2. [セキュリティグループ設定](#2-セキュリティグループ設定)
3. [構築手順](#3-構築手順)
4. [本番運用の考慮事項](#4-本番運用の考慮事項)
5. [コスト試算](#5-コスト試算)
6. [セキュリティ考慮事項](#6-セキュリティ考慮事項)

---

## 1. EC2インスタンス選定

### インスタンスタイプ（100名規模）

GROWIのDocker Composeはapp / MongoDB / Elasticsearch / pdf-converterの4コンテナで構成されます。
特にElasticsearchがJVM上で動作するためメモリを多く消費します。

月額目安は平日6:00〜22:00稼働（352時間/月）で算出。

| インスタンス | vCPU | メモリ | 月額目安 | 評価 |
|---|---|---|---|---|
| t3.medium | 2 | 4GB | 約2,800円 | 本番不向き（メモリ不足） |
| **t3.large** | **2** | **8GB** | **約5,300円** | **推奨（100名規模）** |
| t3.xlarge | 4 | 16GB | 約10,600円 | 同時利用が多い場合 |
| m5.large | 2 | 8GB | 約6,500円 | バースト制限なし・安定稼働優先 |

**推奨: t3.large**
- t3.micro / t2.microはElasticsearchのJVMメモリで即座に枯渇するため不可
- 常時高負荷が予想される場合はバースト制限のないm5.largeも選択肢

### OS

**Ubuntu 22.04 LTS** を推奨。Dockerの公式サポートが充実しており、2027年4月までLTSサポートがある。

### EBSストレージ

| 用途 | 容量目安 |
|---|---|
| OS + Docker + アプリ | 20GB |
| MongoDBデータ | 20〜50GB（ページ数・添付ファイル次第） |
| Elasticsearchインデックス | 10〜30GB |
| ログ・一時ファイル | 10GB |
| **合計（推奨）** | **100GB** |

- ボリュームタイプ: **gp3**（gp2より約20%安価、3,000 IOPS・125MB/sが基本無料で含まれる）
- 料金目安: 東京リージョンで約$0.096/GB/月（100GBで約1,500円/月）

---

## 2. アーキテクチャ

ALBがSSL終端・ドメイン解決を担い、EC2上のGROWIコンテナへトラフィックを転送する構成。

```
インターネット
    ↓ HTTPS(443)
  ALB（ドメイン・SSL証明書はACMで管理）
    ↓ HTTP(3000)
  ターゲットグループ
    ↓
  EC2（GROWI コンテナ :3000）
```

### ALB設定

| 項目 | 設定値 |
|---|---|
| リスナー | HTTPS 443 |
| SSL証明書 | ACM（AWS Certificate Manager）で発行・自動更新 |
| ターゲットグループ | EC2のポート3000 |
| ヘルスチェック | HTTP GET `/` → 200/302 |

---

## 3. セキュリティグループ設定

ALB経由のアクセスのみ許可する構成。EC2のポート3000はインターネットに直接公開しない。

### ALBのセキュリティグループ

| ポート | プロトコル | ソース | 用途 |
|---|---|---|---|
| 443 | TCP | 0.0.0.0/0 | ユーザーからのHTTPSアクセス |
| 80 | TCP | 0.0.0.0/0 | HTTPSへのリダイレクト用（任意） |

### EC2のセキュリティグループ

| ポート | プロトコル | ソース | 用途 |
|---|---|---|---|
| 3000 | TCP | ALBのセキュリティグループ | GROWIアプリへの転送 |
| 22 | TCP | 社内IPのみ | SSH（Session Manager利用時は不要） |

### 重要な原則

- **EC2のポート3000はALBのセキュリティグループからのみ許可** — インターネットから直接アクセスさせない
- **MongoDBポート27017、Elasticsearchポート9200はDockerネットワーク内のみ** — 外部公開不要
- Session Managerを利用する場合はポート22を閉鎖できる（[セキュリティ考慮事項](#6-セキュリティ考慮事項) 参照）

---

## 3. 構築手順

### ステップ1: Dockerのインストール

```bash
# パッケージ更新
sudo apt update && sudo apt upgrade -y

# Docker公式GPGキーの追加
sudo apt install -y ca-certificates curl gnupg
sudo install -m 0755 -d /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | \
  sudo gpg --dearmor -o /etc/apt/keyrings/docker.gpg
sudo chmod a+r /etc/apt/keyrings/docker.gpg

# Dockerリポジトリ登録
echo \
  "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] \
  https://download.docker.com/linux/ubuntu \
  $(. /etc/os-release && echo "$VERSION_CODENAME") stable" | \
  sudo tee /etc/apt/sources.list.d/docker.list > /dev/null

# Dockerインストール
sudo apt update
sudo apt install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin

# sudoなしでdockerを実行できるようにする
sudo usermod -aG docker $USER
newgrp docker

# 動作確認
docker --version
docker compose version
```

### ステップ2: GROWIの起動

```bash
# リポジトリのクローン
git clone https://github.com/growilabs/growi-docker-compose.git growi
cd growi

# PASSWORD_SEEDを必ず変更する（デフォルトの changeme から変更）
nano docker-compose.yml

# 起動
docker compose up -d

# ログ確認
docker compose logs -f app
```

起動後、`http://<EC2のIPアドレス>:3000` に一時アクセスして初期設定画面が表示されれば成功。

### ステップ3: ドメイン・SSL設定（ALB + ACM）

SSL終端はALBで行うため、EC2側での証明書設定は不要。
`examples/https-portal/` の設定も使用しない。

**AWS側の設定手順:**

1. **ACMで証明書を発行**
   - AWSコンソール → Certificate Manager → 「証明書をリクエスト」
   - ドメイン名を入力（例: `wiki.example.com`）
   - DNS検証を選択 → Route 53を使っている場合は自動でCNAMEレコードが作成される

2. **ターゲットグループを作成**
   - ターゲットタイプ: インスタンス
   - プロトコル: HTTP / ポート: **3000**
   - ヘルスチェック: HTTP GET `/`

3. **ALBリスナーの設定**
   - HTTPS 443 → 作成したターゲットグループに転送
   - SSL証明書: ACMで発行した証明書を選択

4. **DNSレコードの設定**
   - Route 53（またはDNSプロバイダー）でAliasレコード（またはCNAME）をALBのDNS名に向ける

**EC2側の設定（docker-compose.yml）:**

ポート3000をALBからの接続のみ受け付けるよう、バインドアドレスを確認する。
デフォルト設定（`127.0.0.1:3000`）の場合はALBから到達できないため変更が必要。

```yaml
services:
  app:
    ports:
      - 3000:3000   # ALBからのアクセスを受け付ける（セキュリティグループで制限）
```

---

## 4. 本番運用の考慮事項

### バックアップ

**方法1: EBSスナップショット（推奨・最もシンプル）**
- AWSコンソールまたはData Lifecycle Manager (DLM) で自動化
- 復元はEBSボリュームを新しいインスタンスにアタッチするだけ

**方法2: mongodump → S3（きめ細かいバックアップが必要な場合）**

`docker-compose.override.yml` にバックアップコンテナを追加:

```yaml
services:
  backup:
    image: weseek/mongodb-awesome-backup
    environment:
      - MONGODB_HOST=mongo
      - AWS_ACCESS_KEY_ID=${AWS_ACCESS_KEY_ID}
      - AWS_SECRET_ACCESS_KEY=${AWS_SECRET_ACCESS_KEY}
      - TARGET_BUCKET_URL=s3://your-backup-bucket/growi/
      - CRONMODE=true
      - CRON_EXPRESSION=0 2 * * *   # 毎日午前2時
    depends_on:
      - mongo
```

リストア:
```bash
docker compose exec mongo mongorestore /dump
```

### ログ管理（CloudWatch Logs連携）

`docker-compose.yml` の各サービスに `logging` セクションを追加:

```yaml
services:
  app:
    logging:
      driver: awslogs
      options:
        awslogs-region: ap-northeast-1
        awslogs-group: /growi/app
        awslogs-create-group: "true"
  mongo:
    logging:
      driver: awslogs
      options:
        awslogs-region: ap-northeast-1
        awslogs-group: /growi/mongo
        awslogs-create-group: "true"
```

EC2インスタンスのIAMロールに以下のポリシーを付与:
- `logs:CreateLogGroup`
- `logs:CreateLogStream`
- `logs:PutLogEvents`

### モニタリング（CloudWatch）

推奨アラート設定:

| メトリクス | 閾値 | 備考 |
|---|---|---|
| CPUUtilization | 80%超 | EC2デフォルトで収集 |
| MemoryUtilization | 80%超 | CloudWatchエージェント導入が必要 |
| DiskSpaceUtilization | 80%超 | CloudWatchエージェント導入が必要 |
| StatusCheckFailed | 1以上 | インスタンス障害検知 |

```bash
# CloudWatchエージェントのインストール（メモリ・ディスク監視用）
wget https://s3.amazonaws.com/amazoncloudwatch-agent/ubuntu/amd64/latest/amazon-cloudwatch-agent.deb
sudo dpkg -i amazon-cloudwatch-agent.deb
sudo /opt/aws/amazon-cloudwatch-agent/bin/amazon-cloudwatch-agent-config-wizard
```

### アップデート手順

```bash
cd ~/growi

# 1. 事前にバックアップを取得

# 2. 公式のアップグレードノートを確認
#    https://docs.growi.org/ja/admin-guide/upgrading/

# 3. コンテナ停止
docker compose down

# 4. リポジトリ更新
git pull
docker compose pull

# 5. 起動・ログ確認
docker compose up -d
docker compose logs -f app

# 6. 管理画面から全文検索インデックスを再構築
#    /admin/search → 「インデックスを再構築」
```

---

## 5. コスト試算

### 稼働時間の前提

**平日 6:00〜22:00 のみ稼働**（時間外はEC2インスタンスを停止）

| 項目 | 値 |
|---|---|
| 稼働日数 | 平均22日/月（平日のみ） |
| 稼働時間 | 16時間/日（6:00〜22:00） |
| 月間稼働時間 | 22日 × 16時間 = **352時間/月** |
| 参考：24時間365日換算 | 730時間/月 |

### 月額目安（東京リージョン・t3.large構成）

EC2の料金は稼働時間分のみ発生。EBS・Elastic IPは停止中も課金される。

| コンポーネント | 計算根拠 | 月額目安 |
|---|---|---|
| EC2（t3.large） | $0.1008/時間 × 352時間 × 150円/$ | 約5,300円 |
| EBS（gp3 100GB） | 稼働に関わらず常時課金 | 約1,500円 |
| ALB | $0.0243/時間（固定）× 730時間 + LCU料金 | 約3,000円〜 |
| ACM（SSL証明書） | ALBに紐付けた場合は無料 | 無料 |
| CloudWatch Logs | ログ保存 | 数百円〜 |
| S3バックアップ | mongodump保存 | 数百円〜 |
| **合計目安** | | **約10,000〜12,000円/月** |

> **Elastic IPについて:** ALBを使う場合、EC2にElastic IPを付ける必要はない。ALBのDNS名をRoute 53のAliasレコードに向ければよい。
>
> **参考：EC2を24時間稼働にした場合は約18,000〜22,000円/月**（ALB込み）

### 自動起動・停止の設定（EventBridge + Lambda）

平日6:00起動・22:00停止を自動化するにはAWS EventBridgeを使う。

```bash
# 起動スケジュール（平日 6:00 JST = UTC 21:00 前日）
aws events put-rule \
  --name "growi-start" \
  --schedule-expression "cron(0 21 ? * SUN-THU *)" \
  --state ENABLED

# 停止スケジュール（平日 22:00 JST = UTC 13:00）
aws events put-rule \
  --name "growi-stop" \
  --schedule-expression "cron(0 13 ? * MON-FRI *)" \
  --state ENABLED
```

EventBridgeからEC2を操作するLambda関数（Python）:

```python
import boto3

def lambda_handler(event, context):
    ec2 = boto3.client('ec2', region_name='ap-northeast-1')
    instance_id = 'i-xxxxxxxxxxxxxxxxx'
    action = event.get('action')  # 'start' or 'stop'

    if action == 'start':
        ec2.start_instances(InstanceIds=[instance_id])
    elif action == 'stop':
        ec2.stop_instances(InstanceIds=[instance_id])
```

> **注意:** 起動直後はMongoDBとElasticsearchの初期化に数分かかるため、実際に使えるようになるのは6:05〜6:10頃になる。

### コスト削減オプション

| 方法 | 削減率 | 備考 |
|---|---|---|
| 平日昼間のみ稼働（上記） | 約50% | 自動起動・停止の設定が必要 |
| Savings Plans（1年） | 約30% | 24時間稼働の場合に有効 |
| Savings Plans（3年） | 約40〜50% | 長期運用時 |
| Graviton（t4g.large） | 約20% | ARMアーキテクチャ対応確認が必要 |

---

## 6. セキュリティ考慮事項

### AWS Systems Manager Session Manager（推奨）

Session Managerを使用することで、**SSHポート(22)を完全に閉鎖**しながら安全にEC2へアクセスできる。

**設定手順:**
1. EC2インスタンスのIAMロールに `AmazonSSMManagedInstanceCore` ポリシーをアタッチ
2. SSM AgentがEC2にインストール済みであることを確認（Ubuntu 22.04は標準搭載）
3. セキュリティグループのアウトバウンド443（HTTPS）を許可

```bash
# ローカルPCからSSM経由で接続（AWS CLIとSession Managerプラグインが必要）
aws ssm start-session --target i-xxxxxxxxxxxxxxxxx --region ap-northeast-1
```

**メリット:**
- SSH鍵管理が不要
- 接続ログがCloudTrailに記録され監査証跡として利用可能
- IAMポリシーでアクセス制御可能

### データ暗号化

| 対象 | 方法 |
|---|---|
| EBSボリューム | インスタンス作成時に暗号化を有効化（AWS KMS） |
| 通信（クライアント） | Let's Encrypt証明書（HTTPS-PORTALが自動設定） |
| S3バックアップ | S3バケットのデフォルト暗号化を有効化（SSE-S3） |

### その他の推奨事項

- **PASSWORD_SEED** を必ず変更する（デフォルトの `changeme` は絶対に使わない）
- **OSパッチ適用** を月次等で実施: `sudo apt update && sudo apt upgrade -y`
- **GROWIイメージの更新** を定期的に実施（脆弱性対応）
- **IMDSv2の強制**: EC2のメタデータサービスをIMDSv2のみに制限（SSRF攻撃対策）

---

## まとめ

| 項目 | 推奨 |
|---|---|
| インスタンスタイプ | t3.large |
| OS | Ubuntu 22.04 LTS |
| ストレージ | EBS gp3 100GB |
| SSL | ACM（ALBに紐付け・自動更新・無料） |
| ドメイン解決 | ALB + Route 53 Aliasレコード |
| バックアップ | EBSスナップショット + mongodump→S3 |
| ログ管理 | CloudWatch Logs（awslogs driver） |
| アクセス管理 | Session Manager（SSHポート不要） |
| 月額目安 | 約10,000〜12,000円/月（平日6:00〜22:00稼働・ALB込み） |

---

## 参考リンク

- [GROWI Docker Compose 公式ドキュメント](https://docs.growi.org/ja/admin-guide/getting-started/docker-compose.html)
- [Let's Encrypt による HTTPS 運用 | GROWI Docs](https://docs.growi.org/ja/admin-guide/admin-cookbook/lets-encrypt.html)
- [MongoDB バックアップ/リストア | GROWI Docs](https://docs.growi.org/ja/admin-guide/admin-cookbook/mongodb-backup.html)
- [GROWI アップグレードガイド](https://docs.growi.org/ja/admin-guide/upgrading/)
- [AWS Systems Manager Session Manager](https://docs.aws.amazon.com/ja_jp/systems-manager/latest/userguide/session-manager.html)
- [管理者向けセットアップガイド（ローカル）](../README.md)
