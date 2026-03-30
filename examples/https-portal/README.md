growi-docker-compose HTTPS プロキシ構成例
==============================================

この例では、Let's Encrypt を使用したnginxプロキシサーバーと組み合わせてGROWIを起動します。

インストールと起動
------------------

### リポジトリのクローンと docker-compose.override.yml のコピー

```bash
git clone https://github.com/growilabs/growi-docker-compose.git growi
cd growi
cp examples/https-portal/docker-compose.override.yml .
```

### 起動

```bash
docker compose up
```

起動後、以下のURLでアクセスできます。

* https://example.com
