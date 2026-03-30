growi-docker-compose マルチサイト構成例
============================================

この例では、GROWIサイトを3つ同時に起動します。

インストールと起動
------------------

### イメージのビルド

```bash
git clone https://github.com/growilabs/growi-docker-compose.git growi
cd growi
docker build -t growimulti_app .
```

### docker-compose.yml の置き換え
```bash
cp examples/multi-app/docker-compose.yml .
```

### 起動

```bash
docker compose up
```

起動後、以下のURLでアクセスできます。

* http://localhost:3001 (app-1)
* http://localhost:3002 (app-2)
* http://localhost:3003 (app-3)


アップグレード
-------

### 準備
```bash
# growi-docker-compose の作業ディレクトリへ移動
cd growi
```

### 停止

```bash
docker compose stop
```

### appコンテナとイメージの削除
```bash
docker compose rm app-1
docker compose rm app-2
docker compose rm app-3
docker rmi growimulti_app
docker rmi growilabs/growi:7
```

### イメージの再ビルド
```bash
git pull
docker build -t growimulti_app .
```

### 起動

```bash
docker compose up
```
