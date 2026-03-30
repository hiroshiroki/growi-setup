# GROWI プラグインガイド

GROWIで使えるプラグインの一覧と導入方法をまとめます。

---

## 目次

1. [プラグインの種類](#1-プラグインの種類)
2. [インストール方法](#2-インストール方法)
3. [内蔵済みプラグイン（追加不要）](#3-内蔵済みプラグイン追加不要)
4. [公式プラグイン](#4-公式プラグイン)
5. [コミュニティプラグイン](#5-コミュニティプラグイン)
6. [推奨構成（開発チーム向け）](#6-推奨構成開発チーム向け)
7. [注意事項](#7-注意事項)

---

## 1. プラグインの種類

| 種類 | 説明 |
|---|---|
| **スクリプト** | Markdownのレンダリング拡張・UIコンポーネント追加など |
| **テンプレート** | ページ作成時に使えるテンプレートを追加 |
| **テーマ** | GROWIの見た目をカスタマイズ |

---

## 2. インストール方法

docker-compose.ymlの変更は不要です。**管理画面のUI操作のみ**で完結します。

```
1. 管理者アカウントでログイン
2. 管理メニュー → 「プラグイン」
3. GitHubリポジトリのURLを入力
   例: https://github.com/growilabs/growi-plugin-datatables
4. 「インストール」をクリック
5. プラグインカードのスイッチでON/OFFを切り替え
```

**注意: インストール元はGitHub（github.com）のみ対応。** GitLabやプライベートGitサーバーは非対応。

---

## 3. 内蔵済みプラグイン（追加不要）

v7ではGROWI本体に組み込まれており、すぐ使えます。

| プラグイン | 機能 | 使い方例 |
|---|---|---|
| **lsx** | ページ階層をツリー一覧表示 | `$lsx(/projects/project-a)` |
| **attachment-refs** | 添付ファイルをギャラリー表示 | `$gallery()` / `$refsimg()` |
| **pukiwiki-like-linker** | PukiWiki形式のリンク記法 | 日本語ページ名でのリンクに便利 |

---

## 4. 公式プラグイン

### スクリプト系

| プラグイン | 機能 | GitHub |
|---|---|---|
| **growi-plugin-datatables** | テーブルにソート・フィルタ・CSV出力を追加 | [growilabs/growi-plugin-datatables](https://github.com/growilabs/growi-plugin-datatables) |
| **growi-plugin-copy-code-to-clipboard** | コードブロックにコピーボタンを追加 | [growilabs/growi-plugin-copy-code-to-clipboard](https://github.com/growilabs/growi-plugin-copy-code-to-clipboard) |

### テンプレート系

| プラグイン | 含まれるテンプレート | GitHub |
|---|---|---|
| **growi-plugin-templates-for-office** | 社内お知らせ・緊急連絡網・プレスリリース | [growilabs/growi-plugin-templates-for-office](https://github.com/growilabs/growi-plugin-templates-for-office) |
| **growi-plugin-templates-for-designer** | イメージボード・デザイン用語集 | [growilabs/growi-plugin-templates-for-designer](https://github.com/growilabs/growi-plugin-templates-for-designer) |
| **growi-plugin-templates-for-marketing** | ペルソナ・競合分析・カスタマージャーニーマップ | [growilabs/growi-plugin-templates-for-marketing](https://github.com/growilabs/growi-plugin-templates-for-marketing) |

---

## 5. コミュニティプラグイン

公式以外のプラグインです。v7対応の保証はないため、**インストール前にGitHubリポジトリのREADMEと更新日を確認**してください。

| プラグイン | 機能 | GitHub |
|---|---|---|
| **growi-plugin-gantt** | ガントチャート・チケット管理（Redmine風） | [muro66/growi-plugin-gantt](https://github.com/muro66/growi-plugin-gantt) |
| **growi-plugin-quickchart** | グラフ・チャートをページ内に表示 | [kjmtks/growi-plugin-quickchart](https://github.com/kjmtks/growi-plugin-quickchart) |
| **growi-plugin-alerts** | ページに警告・通知ブロックを追加 | [Lanhild/growi-plugin-alerts](https://github.com/Lanhild/growi-plugin-alerts) |
| **growi-plugin-n8n** | n8nワークフローをページ内にプレビュー | [Lanhild/growi-plugin-n8n](https://github.com/Lanhild/growi-plugin-n8n) |

---

## 6. 推奨構成（開発チーム向け）

100名規模のソフトウェア開発チームに特に効果的なプラグインです。

| 優先度 | プラグイン | 活用シーン |
|---|---|---|
| ★★★ | **datatables** | バグ管理表・機能一覧・担当者リストをフィルタ・ソート可能にする |
| ★★★ | **copy-code-to-clipboard** | 手順書・コマンドリファレンスのコードブロックにコピーボタン追加 |
| ★★☆ | **gantt**（コミュニティ） | スプリント計画・マイルストーン管理をGROWI内で完結 |
| ★★☆ | **quickchart**（コミュニティ） | バーンダウンチャート・テスト結果グラフをMarkdownページ内に描画 |
| ★☆☆ | **templates-for-office** | 障害報告・リリースノートのテンプレートを標準化 |

---

## 7. 注意事項

### バージョン互換性
- GROWIのメジャーバージョンアップ後にプラグインが動作しなくなる場合がある
- アップデート後は各プラグインの動作確認を行う

### セキュリティ
- コミュニティプラグインは公式レビューなし。インストール前にソースコードを確認推奨
- AI機能を使う場合、ページ内容がOpenAI APIに送信される。機密情報を含むページへの適用は要注意

### インターネット接続
- プラグインのインストールにはGitHubへのアクセスが必要
- インターネット非接続環境では別途対応が必要

---

## 参考リンク

- [プラグイン管理 | GROWI 公式ドキュメント](https://docs.growi.org/ja/admin-guide/management-cookbook/plugins.html)
- [GROWI Plugin Site](https://growi.org/en/plugins)
