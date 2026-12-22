# 取扱説明書・テスト画面テンプレートのビルドと配布

`tools/build.py` が、説明書とテスト一式を `dist/` に作る。リリースの前に、受け取る人が使うブラウザーで開いて確かめる。

```mermaid
flowchart TD
    conf["conf.py の project と release を読む"] --> name{"英数字と . _ - だけか"}
    name -- いいえ --> bad["エラーで終わる"]
    name -- はい --> sphinx["Sphinx でビルドする<br>-E -W --keep-going"]
    sphinx -- 警告がある --> fail["ビルドの失敗"]
    sphinx -- 警告がない --> scan["出力の HTML と CSS を調べる<br>外部 URL の script と stylesheet"]
    scan -- 見つかった --> fail
    scan -- ない --> zip["ZIP を作る"]
    zip --> again{"次の出力があるか"}
    again -- ある --> sphinx
    again -- ない --> done["終わる"]
```

## ビルドする

```bash
.venv/bin/python tools/build.py
.venv/bin/python tools/build.py --only manual
.venv/bin/python tools/build.py --only testkit
```

| オプション | 意味 |
|---|---|
| (なし) | `manual` と `testkit` の両方を作る |
| `--only manual` | 利用者向けの説明書だけを作る |
| `--only testkit` | テスト担当者向けの一式だけを作る |

- 毎回、全部のページを作り直す (`-E`)。前の出力のフォルダと ZIP は、消してから作る。
- 警告が 1 つでもあれば、失敗にする (`-W`)。`--keep-going` で、全部の警告を出してから止まる。
- 失敗すると、終了コードが 0 以外になる。

`sphinx-build` を直接動かすときは、テストケースのファイルを足したあとに `-E` を付ける。付けないと、新しいケースが画面に入らないことがある。

## 出力

| 出力 | 渡す相手 | 中身 |
|---|---|---|
| `dist/<project>-manual-<release>/` と `.zip` | 利用者 | 説明書。テスト画面は入らない |
| `dist/<project>-testkit-<release>/` と `.zip` | テスト担当者 | 説明書と `testkit.html`。`index.html` に「テスト実施画面を開く」が出る |

- ZIP の中は、フォルダ 1 つ (`<project>-manual-<release>/`) である。展開すると、そのフォルダができる。
- testkit にするかどうかは、Sphinx のタグ `-t testkit` で切り替える。タグがないと、`conf.py` が `testkit.md` を外す。
- Sphinx の `.buildinfo` は出力から消す。

## オフラインで開けることの検査

ビルドの最後に、出力の全部の `.html` と `.css` を調べる。外部の URL (`http://`、`https://`、`//` で始まるもの) の script と stylesheet を読んでいたら、ビルドを失敗させる。

```text
エラー: 外部 URL を参照しています。オフラインで開けません:
  index.html: <script src="https://...
```

この検査は、`<script>` と `<link>` の `src` と `href`、CSS の `url()` を見る。本文の中の普通のリンク (`<a href="https://...">`) は止めない。

## ブラウザーで確かめる

テンプレートの開発では、macOS の Chrome で確かめている。リリースの前に、次のブラウザーで ZIP を展開して `testkit.html` を開き、下の項目を確かめる。

- Firefox、Edge、Safari (使う環境のもの)
- Android の端末 (説明書を端末で見る場合)

| # | 確かめること |
|---|---|
| 1 | 説明書のページの間を移動できる。画像と CSS が読み込まれている |
| 2 | 検索で「設定画面」と入れると、結果が出る |
| 3 | 手順のページでタブを切り替えると、同じページのほかのタブも切り替わる。別のページに移っても選んだタブが保たれるかを確かめ、結果を記録する |
| 4 | テスト画面でプラットフォームを選ぶと、該当しないケースが消え、件数が変わる |
| 5 | 印刷プレビューに、選んだ結果とメモの全文が出ている。サイドバーが出ていない |

## 英語版を足す

今は日本語版だけを作る。`conf.py` には、初めから `language = "ja"`、`locale_dirs = ["locales/"]`、`gettext_compact = False` が入っている。英語版は次の手順で作る。

1. sphinx-intl を入れる。

   ```bash
   .venv/bin/pip install sphinx-intl
   ```

2. 翻訳の元になるファイルを作る。

   ```bash
   .venv/bin/python -m sphinx -b gettext manual build/gettext
   ```

3. 英語の `.po` ファイルを作る。

   ```bash
   .venv/bin/sphinx-intl update -p build/gettext -l en -d manual/locales
   ```

4. `manual/locales/en/LC_MESSAGES/` の `.po` ファイルを翻訳する。
5. 英語版をビルドする。

   ```bash
   .venv/bin/python -m sphinx -E -b html -D language=en manual build/en
   ```

- テストケースの本文は翻訳しない。
- テスト画面の固定の文言は、gettext のカタログ `testkit` (`tools/locales/<言語>/LC_MESSAGES/testkit.po` を `.mo` にコンパイルしたもの) で翻訳する。用意しないと日本語のまま出る。
- 日本語以外の版では、日本語検索の分割 (`ja-search.js`) を読み込まない。
- `tools/build.py` は英語版を作らない。英語版の ZIP は、上の出力を手で ZIP にする。

## 次に読むもの

