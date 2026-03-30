growi-docker-compose MongoDB バックアップコンテナ構成例
===================================================

はじめに
-----------

GROWIはページやユーザーデータをMongoDBに保存します。

このガイドでは、[weseek/mongodb-awesome-backup](https://github.com/weseek/mongodb-awesome-backup) を使用してMongoDBを定期的にバックアップする方法を説明します。

必要条件
-----------

- バックアップファイルを保存するためのAWS S3バケットとIAMアカウント
- バックアップファイルを保存するためのGCSバケットとGCPアカウント

## クイックスタート

0. リポジトリのクローン
    ```
    git clone https://github.com/growilabs/growi-docker-compose.git growi
    cd growi
    ```
1. `docker-compose.override.yml` をリポジトリルートにコピー
    ```
    cp -p examples/backup-mongodb-data/docker-compose.override.yml .
    ```
2. AWSまたはGCSの環境変数を設定する `.env` ファイルを作成
    * AWS S3バケットの場合
        ```
        AWS_ACCESS_KEY_ID=${IAMアクセスキーID}
        AWS_SECRET_ACCESS_KEY=${IAMシークレットアクセスキー}
        ```
    * GCSバケットの場合
        ```
        GCP_PROJECT_ID=${GCPプロジェクトID}
        GCP_SERVICE_ACCOUNT_KEY_JSON_PATH=${GCPサービスアカウントキーのパス}
        ```
        または
        ```
        GCP_PROJECT_ID=${GCPプロジェクトID}
        GCP_ACCESS_KEY_ID=${GCS HMACアクセスID}
        GCP_SECRET_ACCESS_KEY=${GCS HMACシークレット}
        ```
3. `docker-compose.override.yml` を編集
    - `CRONMODE` を `true` に設定し、`CRON_EXPRESSION` でバックアップの実行タイミングを指定
    - `TARGET_BUCKET_URL` にS3またはGCSバケットの有効なURLを設定
4. バックアップ付きでGROWIを起動
    - `docker compose up`

バックアップコンテナが起動し、MongoDBのデータをS3またはGCSにバックアップします。


## 設定項目

`docker-compose.override.yml` の `environment` セクションで以下の環境変数を使用できます。

- AWS_ACCESS_KEY_ID
- AWS_SECRET_ACCESS_KEY
- GCP_SERVICE_ACCOUNT_KEY_JSON_PATH
- GCP_ACCESS_KEY_ID
- GCP_SECRET_ACCESS_KEY
- GCP_PROJECT_ID
- TARGET_BUCKET_URL
- BACKUPFILE_PREFIX
- MONGODB_HOST
- MONGODB_DBNAME
- MONGODB_USERNAME
- MONGODB_PASSWORD
- MONGODB_AUTHDB

詳細は公式サイト [weseek/mongodb-awesome-backup](https://github.com/weseek/mongodb-awesome-backup) を参照してください。


## オプション設定

### 環境変数ファイルを作成したくない場合は、`docker-compose.override.yml` に直接記述してください。

```yaml:docker-compose.override.yml
    : <snip>
  backup:
    image: weseek/mongodb-awesome-backup:0.6.3
    environment:
      - CRONMODE=true
      - CRON_EXPRESSION=0 4 * * *
      - TARGET_BUCKET_URL=s3://${バケット名に置き換えてください}/
      - AWS_ACCESS_KEY_ID=${IAMアクセスキーID}
      - AWS_SECRET_ACCESS_KEY=${IAMシークレットアクセスキー}
    links:
      - mongo:mongo
    : <snip>
```


# 注意

「mongodb-awesome-backup」はバックアップ用コンテナです。
詳細は公式サイト [weseek/mongodb-awesome-backup](https://github.com/weseek/mongodb-awesome-backup) を参照してください。
