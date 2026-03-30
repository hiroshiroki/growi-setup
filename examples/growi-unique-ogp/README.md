growi-docker-compose と growi-unique-ogp の連携例
=====================================================

この例では、GROWIと growi-unique-ogp を連携させ、OGP画像の生成を可能にします。

インストールと起動
------------------

### リポジトリのクローンと docker-compose.override.yml のコピー

```bash
git clone https://github.com/growilabs/growi-docker-compose.git growi
cd growi
cp examples/growi-unique-ogp/docker-compose.override.yml .
```

### `app` コンテナへの環境変数の追加

| 変数名               | 設定例                          | 説明                                                                                                       |
| ------------------- | ------------------------------- | ---------------------------------------------------------------------------------------------------------- |
| `OGP_URI`           | `https://CHANGE-HERE`           | GROWIからアクセス可能なOGPサービスのURI |


1. `docker-compose.yml` を開く
2. `app` コンテナの設定を編集する
3. `OGP_URI` を設定する

以下のように `OGP_URI` を docker-compose.yml に追加してください。
```yml
environment:
  - MONGO_URI=mongodb://mongo:27017/growi
  - ELASTICSEARCH_URI=http://elasticsearch:9200/growi
  - PASSWORD_SEED=changeme
  # 追加
  - OGP_URI=http://ogp:8088
```

### 起動

```bash
docker compose up
```

### OGPをインターネットに公開する設定

1. http://localhost:3000/admin/security にアクセス
2. 「ゲストユーザーのアクセス」を「許可（ゲストは閲覧のみ可）」に変更

![accept_guests_can_read_only](https://user-images.githubusercontent.com/83065937/155471123-397a71b4-296c-4ca0-bf65-d03cdf8da0bc.PNG)

1. http://localhost:3000/admin/app にアクセス
2. サイトURL設定（データベースURL）を、インターネットに公開するURLに更新する

![ogp_url_setting](https://user-images.githubusercontent.com/83065937/155470209-8514ba80-4fd9-4f83-9972-dee6d6417a3d.PNG)

1. http://localhost:3000/admin/app にアクセス
2. ファイルアップロード設定を更新する
3. 以下の画像はMongoDBファイルアップロードシステムを使用する場合の例

![file_upload_setting](https://user-images.githubusercontent.com/83065937/155473751-8e7f63d0-787a-4953-be25-789fa1ed78ff.PNG)

### 確認

OGP画像を直接確認するには以下のURLにアクセスしてください。

* http://localhost:3000/ogp/<PAGE_ID>

SlackやSNS、各ページに以下のURLを貼り付けてOGPが表示されることを確認してください。

* <YOUR_SITE_URL>/<PAGE_PATH>
* 例: https://growi.org/page-path
