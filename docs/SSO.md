# SSO 連携ガイド（GROWI / GitLab / Redmine）

AWS IAM Identity Center を IdP として GROWI・GitLab・Redmine に SSO を適用する手順と注意事項をまとめます。

---

## 基礎知識

### 認証と認可

| 概念 | 問い | 例 |
|---|---|---|
| **認証**（Authentication） | 「あなたは誰ですか？」 | IDとパスワードで本人確認 |
| **認可**（Authorization） | 「あなたは何をしていいですか？」 | 管理者だけが設定画面にアクセスできる |

SSO（シングルサインオン）は主に**認証**の仕組みです。

### SSO（シングルサインオン）

一度ログインすれば、複数のサービスに再ログインなしでアクセスできる仕組みです。

```
SSO なし：GROWI でログイン・GitLab でログイン・Redmine でログイン（3回）
SSO あり：IAM Identity Center で1回ログイン → 全サービスに入れる
```

### IdP と SP

| 用語 | 正式名称 | 役割 | このプロジェクトでの例 |
|---|---|---|---|
| **IdP** | Identity Provider | 「誰か」を管理・認証するサーバー | AWS IAM Identity Center |
| **SP** | Service Provider | IdP に認証を依頼するサービス | GROWI・GitLab・Redmine |

### SAML と OIDC

どちらも「IdP が認証した結果を SP に伝える」ためのプロトコルです。

| 比較軸 | SAML 2.0 | OIDC |
|---|---|---|
| 登場年 | 2002年 | 2014年 |
| データ形式 | XML（重い・複雑） | JSON / JWT（軽い・シンプル） |
| 設定難易度 | 高い（証明書管理が必要） | 低い（`/.well-known/openid-configuration` で自動設定） |
| モバイル・API 対応 | 苦手 | 得意 |
| IAM Identity Center 対応 | ✅ カスタムアプリ登録可 | ❌ 一般 Web アプリには非対応 |

### Keycloak

オープンソースの認証基盤サーバー（Red Hat 製）。SAML・OIDC の両方を話せる IdP として機能します。

IAM Identity Center は OIDC を一般 Web アプリに使えないため、Keycloak を中継させることで OIDC 構成が実現できます。

```
IAM Identity Center
  │ SAML（社員の身元を管理）
  ↓
Keycloak（SAML を受け取り OIDC で各サービスに転送）
  │ OIDC
  ├─→ GROWI
  ├─→ GitLab
  └─→ Redmine
```

### IAM Identity Center と Cognito の違い

どちらも AWS の認証サービスですが、**対象ユーザーが根本的に異なります**。

| 比較軸 | IAM Identity Center | Cognito |
|---|---|---|
| 対象ユーザー | **社員**（固定メンバー） | **一般ユーザー**（不特定多数） |
| 主な用途 | 社内ツールへの SSO | 自社アプリの認証機能実装 |
| ユーザー登録 | 管理者が追加（セルフ登録不可） | ユーザーが自分でサインアップ |
| 想定規模 | 数人〜数千人 | 数人〜数億人 |
| 料金 | 無料 | 月 50,000 MAU まで無料・以降従量課金 |
| プロトコル | SAML（外部アプリ向け） | OIDC / OAuth 2.0 |

このプロジェクト（社員向け社内ツールへの SSO）には **IAM Identity Center** が適切です。

---

## SAML と OIDC どちらを使うか

**AWS IAM Identity Center を IdP とする場合は SAML 一択です。**

IAM Identity Center の OIDC/OAuth 2.0 は AWS サービス向けの API アクセス制御が目的のため、
GROWI・GitLab・Redmine のような一般 Web アプリへの OIDC SSO には対応していません。

| プロトコル | IAM Identity Center | 設定難易度 | 各サービス対応 |
|---|---|---|---|
| **SAML 2.0** | ✅ カスタムアプリ登録可 | 高（XML証明書管理が必要） | GROWI・GitLab・Redmine いずれも対応 |
| **OIDC** | ❌ 一般 Web アプリ向けは非対応 | 低（JSON設定・自動検出） | GROWI・GitLab・Redmine いずれも対応 |

> **OIDC を使いたい場合:** Keycloak・Authentik などの OIDC 対応 IdP を別途導入する構成が必要です。
> その場合、IAM Identity Center から SAML でフェデレーションして Keycloak を経由し、
> 各サービスへは OIDC で接続できます（[OIDC 構成（Keycloak 経由）](#oidc-構成keycloak-経由) 参照）。

---

## 全体構成（SAML）

```
社員
 ↓ ログイン
AWS IAM Identity Center（IdP）
 ├─ SAML → GROWI
 ├─ SAML → GitLab（セルフホスト）
 └─ SAML → Redmine（プラグイン必要・要注意）
```

AWS IAM Identity Center はカスタム SAML 2.0 アプリを複数登録でき、各サービスをまとめて管理できます。

### 各サービスの対応状況

| サービス | SAML 対応 | 備考 |
|---|---|---|
| **GROWI v7** | ✅ 標準対応 | 管理画面・環境変数で設定可 |
| **GitLab（セルフホスト）** | ✅ 標準対応・全エディション | CE（無料版）でも動作 |
| **Redmine** | ⚠️ プラグイン必要 | 主要プラグインがアーカイブ化済み（後述） |

---

## 目次

1. [前提条件](#1-前提条件)
2. [IAM Identity Center の共通設定](#2-iam-identity-center-の共通設定)
3. [GROWI の設定](#3-growi-の設定)
4. [GitLab の設定](#4-gitlab-の設定)
5. [Redmine の設定](#5-redmine-の設定)
6. [共通の運用注意事項](#6-共通の運用注意事項)
7. [OIDC 構成（Keycloak 経由）](#7-oidc-構成keycloak-経由)
8. [IAM ロール運用からの移行](#8-iam-ロール運用からの移行)

> 用語が分からない場合は冒頭の [基礎知識](#基礎知識) を参照してください。

---

## 1. 前提条件

- **AWS IAM Identity Center** が有効化済みであること
  - AWSコンソール → IAM Identity Center → 有効化
  - AWS Organizations 未使用の単独アカウントでも利用可能
- 各サービスが **HTTPS** でアクセス可能であること（SAML の ACS URL に `https://` が必須）
- ローカル環境（`localhost`）では SAML は動作しない

---

## 2. IAM Identity Center の共通設定

各サービスに対して「カスタム SAML 2.0 アプリケーション」を個別に登録します。

### アプリの追加手順（共通）

1. AWSコンソール → **IAM Identity Center** → **アプリケーション** → **Customer managed** タブ → **アプリケーションの追加**
2. 「カスタム SAML 2.0 アプリケーションを追加する」を選択（「I have an application I want to set up」→「SAML 2.0」）
3. アプリ名を入力（例: `GROWI`、`GitLab`、`Redmine`）
4. **IAM Identity Center SAML メタデータファイル** と **IAM Identity Center 証明書** をダウンロードしておく（各サービスの設定で使用）
5. **Application metadata** で「Manually type your metadata values」を選択し、ACS URL と Audience（Issuer）を入力（各サービスの節で値を確認）
6. 保存後、**ユーザーとグループを割り当て** でアクセスを許可するメンバーを追加

### 属性マッピング（アプリごとに設定）

各アプリの「属性マッピング」タブで設定します。

| IAM Identity Center の属性 | SAML 属性名 |
|---|---|
| `${user:email}` | `email` |
| `${user:givenName}` | `firstName` |
| `${user:familyName}` | `lastName` |

---

## 3. GROWI の設定

### IAM Identity Center 側の設定値

| 項目 | 値 |
|---|---|
| ACS URL | `https://<GROWI_DOMAIN>/passport/saml/callback` |
| Audience（Issuer） | `https://<GROWI_DOMAIN>/` |

### GROWI 側の設定（管理画面）

管理画面 → **セキュリティ設定**（`/admin/security`）→ **認証機構設定** → **SAML** タブ

1. SAML を **有効化** する
2. 有効化後に表示される **コールバックURL** を確認し、IAM Identity Center の ACS URL に使用する
3. 以下を入力する

| 設定項目 | 入力値 |
|---|---|
| エントリーポイント | メタデータXMLの `SingleSignOnService Location` の値 |
| 発行者（Issuer） | `https://<GROWI_DOMAIN>/` |
| 証明書 | メタデータXMLの `X509Certificate` の値（`-----BEGIN CERTIFICATE-----` / `-----END CERTIFICATE-----` で囲む） |

4. 属性マッピングを設定する

| 属性マッピング項目 | 入力値 |
|---|---|
| ID | `email` |
| ユーザー名 | `email` |
| メールアドレス | `email` |
| 名（firstName） | `firstName` |
| 姓（lastName） | `lastName` |

5. 「更新」ボタンで保存する

### GROWI 側の設定（docker-compose.yml）

管理画面の代わりに環境変数で設定することもできます。`app` サービスの `environment` に以下を追加します。

```yaml
environment:
  - SAML_ENABLED=true
  - SAML_ENTRY_POINT=<メタデータXMLの SingleSignOnService Location 属性>
  - SAML_ISSUER=https://<GROWI_DOMAIN>/
  - SAML_CERT=<メタデータXMLの X509Certificate の値（1行）>
  - SAML_ATTR_MAPPING_ID=email
  - SAML_ATTR_MAPPING_USERNAME=email
  - SAML_ATTR_MAPPING_MAIL=email
```

メタデータ XML からの値の取り出し方:

```bash
# SAML_ENTRY_POINT
grep 'SingleSignOnService' metadata.xml | grep -oP 'Location="\K[^"]+'

# SAML_CERT（ヘッダー・フッターを除いた1行）
grep -oP '(?<=<ds:X509Certificate>)[^<]+' metadata.xml
```

設定後にコンテナを再起動します。

```bash
docker compose restart app
```

### 動作確認

1. GROWIのログイン画面に「SAML でログイン」ボタンが表示されることを確認
2. IAM Identity Center の認証画面にリダイレクトされ、ログインできることを確認
3. 初回ログイン時はアカウントが自動作成される

> **v7.2 以降の注意:** `SAML_ENABLED` 環境変数の挙動が変更されています。アップグレード後はプライベートブラウザで `/login` の動作確認を推奨します。

### ローカル認証の無効化

SAMLのみに限定する場合は管理メニュー → セキュリティ設定 でローカル認証を無効化します。
**無効化前に、管理者アカウントを SAML 経由で作成しておいてください。**

---

## 4. GitLab の設定

GitLab セルフホスト版は Community Edition（無料）を含む全エディションで SAML に対応しています。

### IAM Identity Center 側の設定値

| 項目 | 値 |
|---|---|
| ACS URL | `https://<GITLAB_DOMAIN>/users/auth/saml/callback` |
| Audience（Issuer） | `https://<GITLAB_DOMAIN>` |

### GitLab 側の設定

`/etc/gitlab/gitlab.rb` に以下を追加します（Linux package 構成の場合）。

```ruby
gitlab_rails['omniauth_allow_single_sign_on'] = ['saml']
gitlab_rails['omniauth_auto_sign_in_with_provider'] = 'saml'
gitlab_rails['omniauth_block_auto_created_users'] = false

gitlab_rails['omniauth_providers'] = [
  {
    name: "saml",
    args: {
      assertion_consumer_service_url: "https://<GITLAB_DOMAIN>/users/auth/saml/callback",
      idp_sso_target_url:             "<IAM Identity Center の SSO URL>",
      issuer:                         "https://<GITLAB_DOMAIN>",
      idp_cert:                       "-----BEGIN CERTIFICATE-----\n<ダウンロードした IAM Identity Center 証明書の内容>\n-----END CERTIFICATE-----",
      name_identifier_format:         "urn:oasis:names:tc:SAML:2.0:nameid-format:persistent",
      attribute_statements: {
        email:      ["email"],
        first_name: ["firstName"],
        last_name:  ["lastName"]
      }
    },
    label: "AWS SSO"
  }
]
```

> **`idp_cert` vs `idp_cert_fingerprint`:**
> フィンガープリントの代わりにフル証明書（`idp_cert`）を使うと、SHA1/SHA256 のアルゴリズム指定が不要で確実です。
> フィンガープリントを使う場合は `openssl x509 -noout -fingerprint -sha256 -in cert.pem` で SHA256 値を取得し、
> GitLab 17.10 以前では `idp_cert_fingerprint_algorithm: "http://www.w3.org/2001/04/xmlenc#sha256"` の追記も必要です。

設定を反映します。

```bash
sudo gitlab-ctl reconfigure
```

### GitLab メタデータの確認

GitLab のメタデータ URL（`https://<GITLAB_DOMAIN>/users/auth/saml/metadata`）から SP メタデータを取得し、IAM Identity Center に登録することもできます。

---

## 5. Redmine の設定

> ⚠️ **Redmine の SAML 対応は標準機能にありません。サードパーティプラグインが必要です。**
> ただし、主要プラグインが**メンテナンス終了（アーカイブ化）**しており、本番採用には注意が必要です。

### プラグインの状況

| プラグイン | リポジトリ | 対応バージョン | 状況 |
|---|---|---|---|
| redmine_saml（AlphaNodes） | [alphanodes/redmine_saml](https://github.com/alphanodes/redmine_saml) | Redmine 6.0以上 | **2025年10月アーカイブ・メンテ終了** |
| redmine_omniauth_saml（原作） | [chrodriguez/redmine_omniauth_saml](https://github.com/chrodriguez/redmine_omniauth_saml) | Redmine 3.x（古い） | **2021年アーカイブ・メンテ終了** |
| redmine_omniauth_saml（fork） | [yoshiokaCB/redmine_omniauth_saml](https://github.com/yoshiokaCB/redmine_omniauth_saml) | Redmine 5.0以上 | 活動限定的（個人フォーク） |

**現時点で積極的にメンテナンスされているプラグインは存在しません。**

### 採用判断の目安

| 条件 | 判断 |
|---|---|
| 検証環境で試す・内部利用のみ | `alphanodes/redmine_saml` または `yoshiokaCB` fork を試す価値あり |
| 本番環境・セキュリティを重視する場合 | **採用を慎重に検討**。プラグインのソースコードを確認し、自前でメンテできる体制が必要 |
| Redmine の SAML SSO を確実に実現したい場合 | 有償SSO製品（miniOrange 等）か、将来的な Redmine → GROWI 移行を検討 |

### alphanodes/redmine_saml のインストール手順（参考）

```bash
# プラグインディレクトリへ移動
cd /path/to/redmine/plugins

# クローン
git clone https://github.com/alphanodes/redmine_saml.git

# 依存 gem のインストール
cd /path/to/redmine
bundle install

# 再起動
sudo systemctl restart redmine  # または apache/nginx の再起動
```

`config/configuration.yml` または管理画面から SAML の設定を行います。
詳細はプラグインの README を参照してください。

### IAM Identity Center 側の設定値（参考）

| 項目 | 値 |
|---|---|
| ACS URL | `https://<REDMINE_DOMAIN>/auth/saml/callback` |
| Audience（Issuer） | `https://<REDMINE_DOMAIN>` |

---

## 6. 共通の運用注意事項

### 証明書のローテーション

IAM Identity Center の SAML 署名証明書が更新された場合、**全サービスの `SAML_CERT` / `idp_cert` を同時に更新**する必要があります。
更新漏れがあるとそのサービスにログインできなくなります。

証明書の有効期限は IAM Identity Center コンソールの「設定 → 認証」で確認できます。

### 緊急時のローカルログイン確保

IdP（IAM Identity Center）に障害が発生した場合、SAML 経由でのログインが不可能になります。
**各サービスでローカル認証（メール+パスワード）の管理者アカウントを最低1つ維持**してください。

| サービス | ローカル管理者の維持方法 |
|---|---|
| GROWI | セキュリティ設定でローカル認証を無効化しない（またはローカル管理者を別途保持） |
| GitLab | `root` アカウントのパスワードを安全な場所に保管 |
| Redmine | 管理者アカウントのパスワードログインを残しておく |

### JIT（Just-in-Time）プロビジョニング

SAML ログイン時にアカウントを自動作成する機能です。

| サービス | JIT | 初期ロール |
|---|---|---|
| GROWI | 有効（自動作成） | 一般ユーザー（管理者は手動付与） |
| GitLab | 設定次第（`omniauth_block_auto_created_users: false` で有効） | 一般ユーザー |
| Redmine | プラグイン依存 | プラグイン設定による |

### NameID フォーマットの統一

各サービスで NameID フォーマットが一致しないと認証に失敗します。
IAM Identity Center と各 SP で `persistent` または `emailAddress` に統一することを推奨します。

---

## 7. OIDC 構成（Keycloak 経由）

OIDC を使いたい場合は、OIDC 対応 IdP（Keycloak / Authentik など）を中間に置く構成が必要です。

```
社員
 ↓ ログイン
Keycloak / Authentik（OIDC IdP）
 ├─ OIDC → GROWI
 ├─ OIDC → GitLab
 └─ OIDC → Redmine
          ↑
 IAM Identity Center と SAML でフェデレーション（任意）
```

OIDC は SAML より設定が簡潔で、JSON ベースの自動検出（`/.well-known/openid-configuration`）が使えます。
また、Redmine の OIDC プラグインは SAML プラグインより活発にメンテナンスされているため、Redmine を含む構成では OIDC の方が現実的です。

### 各サービスの OIDC 対応状況

| サービス | OIDC 対応 | 設定方法 |
|---|---|---|
| **GROWI v7** | ✅ 標準対応 | 管理画面 → セキュリティ設定 → OIDC タブ |
| **GitLab（セルフホスト）** | ✅ 標準対応 | `gitlab.rb` の `omniauth_providers` |
| **Redmine** | ⚠️ プラグイン必要 | `nanego/redmine_omniauth_oidc`（Redmine 7.0.x 対応・2026年更新） |

### GROWI の OIDC 設定

管理画面 → **セキュリティ設定** → **認証機構設定** → **OIDC** タブ

| 項目 | 値 |
|---|---|
| Issuer URL | `https://<Keycloak_DOMAIN>/realms/<realm>` |
| Client ID | Keycloak で発行したクライアント ID |
| Client Secret | Keycloak で発行したクライアントシークレット |
| コールバック URL | `https://<GROWI_DOMAIN>/passport/oidc/callback` |

スコープは `openid email profile` を使用します。

### GitLab の OIDC 設定

`/etc/gitlab/gitlab.rb` に追加します。

```ruby
gitlab_rails['omniauth_providers'] = [
  {
    name: "openid_connect",
    label: "Keycloak SSO",
    args: {
      scope: ["openid", "profile", "email"],
      response_type: "code",
      issuer: "https://<Keycloak_DOMAIN>/realms/<realm>",
      discovery: true,   # /.well-known/openid-configuration を自動取得
      pkce: true,
      client_options: {
        identifier: "<CLIENT_ID>",
        secret: "<CLIENT_SECRET>",
        redirect_uri: "https://<GITLAB_DOMAIN>/users/auth/openid_connect/callback"
      }
    }
  }
]
```

```bash
sudo gitlab-ctl reconfigure
```

### Redmine の OIDC 設定（nanego/redmine_omniauth_oidc）

```bash
cd /path/to/redmine/plugins
git clone https://github.com/nanego/redmine_omniauth_oidc.git
cd /path/to/redmine
bundle install
sudo systemctl restart redmine
```

> `redmine_base_deface` プラグインが依存として必要です。先にインストールしてください。

管理画面 → プラグイン → `redmine_omniauth_oidc` の設定から Issuer URL・Client ID・Client Secret を入力します。

### SAML との比較まとめ

| 比較軸 | SAML（IAM Identity Center 直結） | OIDC（Keycloak 経由） |
|---|---|---|
| 追加インフラ | 不要 | Keycloak サーバーが必要 |
| 設定の複雑さ | 高い（XML 証明書管理） | 低い（JSON・自動検出） |
| Redmine プラグイン | メンテ終了済み | 2026年更新・Redmine 7.x 対応 |
| IAM Identity Center との連携 | 直接接続 | SAML フェデレーション経由 |
| 推奨シーン | Keycloak 導入コストを避けたい | Redmine SSO を安定させたい・OIDC で統一したい |

---

## 8. IAM ロール運用からの移行

「IAM ユーザーでログイン → IAM ロールにスイッチ」という運用は、Identity Center への移行に最も向いているパターンです。

### 現在の構成との対応関係

やっていることは同じで、**手動のロールスイッチが自動化されるイメージ**です。

```
現在：
  IAM ユーザー（ログイン用）
    │ AssumeRole（ロールスイッチ・手動）
    ↓
  IAM ロール（実際の権限）

移行後：
  IAM Identity Center（ログイン）
    │ AssumeRole（自動）
    ↓
  Permission Set（= IAM ロールの後継）
```

Permission Set の実態は各 AWS アカウントに自動作成される IAM ロールです（`AWSReservedSSO_<名前>_<ランダム文字列>` という名前）。

### 移行前後の操作比較

**コンソールログイン**

| | 移行前 | 移行後 |
|---|---|---|
| ログイン | IAM ユーザー名＋パスワード | Identity Center ポータル（SSO） |
| ロール切替 | 右上メニュー → アカウントID・ロール名を手入力 | ポータル画面でアカウントと Permission Set をクリック |

**AWS CLI**

```bash
# 移行前：assume_role プロファイル
[profile developer]
role_arn = arn:aws:iam::123456789012:role/DeveloperRole
source_profile = default

# 移行後：sso プロファイル（aws configure sso で自動生成）
[profile developer]
sso_start_url  = https://xxxxx.awsapps.com/start
sso_account_id = 123456789012
sso_role_name  = Developer
```

```bash
# 一時認証情報の取得（ブラウザが開いてログイン）
aws sso login --profile developer
```

### 移行手順

**Step 1: 現在のロール構成を棚卸し**

```
確認項目：
  ・IAM ロールの種類と権限（Admin / Developer / ReadOnly など）
  ・誰がどのロールを使っているか
  ・対象の AWS アカウント数
```

**Step 2: Permission Set を作成**

現在の IAM ロールに対応する Permission Set を Identity Center で作成します。既存のインラインポリシー・カスタム管理ポリシーはそのままコピーできます。

| 現在の IAM ロール | Identity Center Permission Set |
|---|---|
| AdminRole | AdministratorAccess |
| DeveloperRole | Developer（既存ポリシーをコピー） |
| ReadOnlyRole | ReadOnlyAccess |

**Step 3: ユーザーを登録・アサイン**

```
IAM ユーザー 1人ずつ → Identity Center ユーザーに追加
  ↓
アカウント × Permission Set をアサイン
```

**Step 4: 動作確認後に IAM ユーザーを無効化・削除**

```
1. Identity Center 経由でのログイン・操作を確認
2. IAM ユーザーのパスワード・アクセスキーを無効化
3. 問題なければ IAM ユーザーを削除
```

### 移行しても変わらないもの

以下は Identity Center の対象外のため、**そのまま何も変更不要**です。

| 対象 | 理由 |
|---|---|
| EC2・Lambda・ECS の実行ロール | 機械が使うロールは対象外 |
| S3 バケットポリシーの Principal | サービスロールの ARN は変わらない |
| CodePipeline・GitHub Actions の OIDC ロール | これも機械間認証 |
| 既存の手動作成 IAM ロール | 残っても問題なし（サービスが使うものはそのまま） |

### マルチアカウント構成の場合

ロールスイッチを複数アカウントで使っている場合、Identity Center は特に効果的です。

```
移行前：
  各アカウントに IAM ロールを個別作成
  信頼ポリシーに IAM ユーザーの ARN を記載
  → アカウントが増えるたびに管理が煩雑

移行後：
  Identity Center で Permission Set を1回作成
  → 対象アカウントにアサインするだけで全アカウントにロールが自動展開
```

---

## 参考リンク

- [SAML認証 | GROWI 公式ドキュメント](https://docs.growi.org/ja/admin-guide/management-cookbook/saml.html)
- [SAML SSO for Self-Managed GitLab | GitLab Docs](https://docs.gitlab.com/integration/saml/)
- [AWS IAM Identity Center カスタムSAMLアプリの設定](https://docs.aws.amazon.com/ja_jp/singlesignon/latest/userguide/customermanagedapps-saml2-setup.html)
- [alphanodes/redmine_saml（アーカイブ）](https://github.com/alphanodes/redmine_saml)
- [yoshiokaCB/redmine_omniauth_saml](https://github.com/yoshiokaCB/redmine_omniauth_saml)
- [nanego/redmine_omniauth_oidc（OIDC用）](https://github.com/nanego/redmine_omniauth_oidc)
- [GitLab OIDC ドキュメント](https://docs.gitlab.com/administration/auth/oidc/)
- [AWS EC2構築ガイド](./EC2.md)
- [ユーザー管理ガイド](./USER_MANAGEMENT.md)
