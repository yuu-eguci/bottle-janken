BottleJanken
===

Python の Web サーバライブラリ Bottle に挑戦して作った、じゃんけんアプリだよ。

- Docker: 対応!
- Python: 3.15!
- Bottle: 0.13.4!
- Linter: Ruff 0.17.0!
- Test: pytest 9.1.1 + WebTest 3.0.7!

## パッと実行してみたい

```bash
# アプリをビルドして起動!
docker compose up --build

# Ctrl+C で止めたら、コンテナとネットワークを片付けよう。
docker compose down

# テストを実行!
docker compose run --rm --build dev pytest

# lint とフォーマットもチェック。
docker compose run --rm --build dev ruff check .
docker compose run --rm --build dev ruff format --check .
```

- 起動したら `http://localhost:8000` をブラウザで開くと遊べる。
- ポート 8000 が使用中なら `JANKEN_PORT=8080 docker compose up --build` のように変えられる。
- 公開先は `127.0.0.1` だけ。自分の PC から遊ぶ設定だよ。

![1](media/JANKEN.jpg)

## 遊び方

- 下に並んだグー・チョキ・パーのどれかを押すと、コンピュータが手を出して勝敗が表示される。
- 勝ち (赤) ・あいこ (黒) ・負け (青) の回数が積み上がる。
- `reset` を押すと 0 に戻る。
- 回数は 99999 でストップ。
- 回数はフォームの hidden 値で持ち回る。サーバには何も保存しない。

## CI

GitHub Actions ( `.github/workflows/ci.yml` ) で、 Docker 上の lint・テスト・アプリ起動確認を回すよ。
