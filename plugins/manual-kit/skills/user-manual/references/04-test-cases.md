# 取扱説明書・テスト画面テンプレートのテストケース

テストケースは、説明書とは別のファイルに書く。ビルドすると、全部のケースを 1 枚のテスト実施画面 (`testkit.html`) にまとめる。

```mermaid
flowchart LR
    file["tests/cases/TC-*.md<br>1 件 1 ファイル"] --> load["読み込みと検査<br>testcases_core.py"]
    load -- 誤りがある --> stop["ビルドが失敗する<br>ファイル名と理由が出る"]
    load -- 正しい --> html["HTML を作る<br>testcases.py"]
    html --> page["testkit.html<br>testkit の ZIP だけに入る"]
```

## 書式

1 件 1 ファイルで、`tests/cases/<ID>.md` に書く。ファイル名と `id` を同じにする。先頭は `---` で囲んだ YAML、本文は tmt の手動テストの書式である。

```markdown
---
id: TC-EXPORT-001
title: CSV をエクスポートできる
objective: 一覧データを CSV に書き出せることを確認する
priority: medium          # high / medium / low
platforms: [windows, macos, web]
howto: how-to/export      # 対応する手順のページ (任意)
---
# Setup
- サンプルデータを 10 件登録してある

# Test
## Step
「データを CSV に書き出す」の手順に従って書き出す
## Expect
保存先に 10 行 (見出しを除く) の CSV ができる

## Step
CSV を表計算ソフトで、文字コードに UTF-8 を指定して開く
## Expect
文字化けしない
```

## 項目

| 項目 | 必須 | 内容 | ISO/IEC/IEEE 29119-3 との対応 |
|---|---|---|---|
| `id` | 必須 | 一意な ID。ファイル名 (拡張子を除く) と同じにする | 識別子 |
| `title` | 必須 | 短い名前 | |
| `objective` | 必須 | 確かめたいこと | 目的 |
| `priority` | 必須 | `high`、`medium`、`low` のどれか。画面には「高」「中」「低」と出る | 優先度 |
| `platforms` | 必須 | `windows`、`macos`、`android`、`web` から 1 つ以上。リストで書く | |
| `howto` | 任意 | 対応する手順のページの名前 (`manual/` からの相対パス、拡張子なし) | トレーサビリティ |
| `# Setup` | 任意 | 前提条件 | 前提条件 |
| `## Step` と `## Expect` | 必須 | `# Test` の下に、操作と期待結果の組を 1 組以上、順に並べる | 入力、期待結果 |

- プラットフォームによって手順が違うときは、ケースを分ける。1 件の中で分岐させない (例: `TC-INSTALL-001` は Windows と macOS、`TC-INSTALL-002` は Android)。
- ケースの文は、書いたとおりの文字で出る。改行は保たれる。`**太字**` やリンクなどの Markdown は変換されない。
- ファイルは UTF-8 で保存する。BOM と Windows の改行 (CRLF) は読める。
- 名前が `.` で始まるファイルは読まない。
- 画面には、`id` の順に並ぶ。

## 書式の誤り

書式が違うと、testkit のビルドが失敗する。メッセージには、ケースのファイル名と理由が出る。

```text
.../manual/testkit.md:9: ERROR: .../tests/cases/TC-INSTALL-001.md: priority は high, medium, low のどれかにしてください: urgent
```

| 誤り | メッセージの例 |
|---|---|
| 先頭に YAML がない | `先頭に front matter（--- で囲んだ YAML）がありません` |
| YAML の書き方が違う | `front matter の YAML が不正です: ...` |
| 必須項目がない、または空 | `必須項目 objective がありません` |
| `id` とファイル名が違う | `id（TC-A）とファイル名（TC-B）が一致しません` |
| `priority` の値が違う | `priority は high, medium, low のどれかにしてください: ...` |
| `platforms` がリストではない | `platforms はリスト（例: [windows, macos]）で書いてください` |
| 知らない `platforms` の値 | `未知の platform です: ios（使える値: windows, macos, android, web）` |
| `howto` のページがない | `howto のページ how-to/xxx が見つかりません` |
| 決まった見出し (`# Setup`、`# Test`、`## Step`、`## Expect`) 以外の見出し | `使えない見出しです: ...` |
| 見出しの外に本文がある | `見出しの外に本文があります: ...` |
| `# Test` がない | `# Test の見出しがありません` |
| Step と Expect の数が合わない | `## Step の後に ## Expect がありません` など |
| Step か Expect が空 | `2 番目の Step または Expect が空です` |
| UTF-8 ではない | `UTF-8 で保存してください（文字コードを読み取れません）` |

`manual` のビルドは、テスト画面を作らない。ケースに誤りがあっても、`manual` のビルドは通る。

## テスト画面を使う (テスト担当者向け)

<img src="images/screen-testkit.png" alt="テスト実施画面。Windows で絞り込んだところ" width="720">

1. testkit の ZIP を展開し、`testkit.html` を開く。`index.html` の「テスト実施画面を開く」からも開ける。
2. 実施者、実施日、プラットフォームを入れる。対象の版には、`conf.py` の `release` が初めから入っている。
3. 各ケースの結果 (OK、NG、未実施) を選ぶ。初めは未実施である。要ればメモを書く。
4. 上の件数を見て、残りを確かめる。
5. ブラウザーの印刷で、紙に印刷するか、PDF に保存する。

| 動き | 内容 |
|---|---|
| 絞り込み | プラットフォームを選ぶと、該当しないケースが消える。件数も、見えているケースだけを数える。消えたケースは印刷にも出ない |
| URL で選ぶ | `testkit.html?platform=windows` のように開くと、そのプラットフォームを選んだ状態で始まる |
| 手順へのリンク | 「手順の詳細」のリンクは、新しいタブで開く。入力中のページは閉じない |
| ページを離れるとき | 入力がある状態で閉じようとすると、ブラウザーが確かめる |

### 入力は保存しない

入力はどこにも保存しない。ページを閉じると消える。印刷か PDF で残す。

ブラウザーによっては、再読み込みのあとや、戻るボタンで戻ったときに、入力が残ることがある。残ったときも、件数と印刷用の表示は残った入力に合わせる。

### 印刷

| 出るもの | 出ないもの |
|---|---|
| 実施情報、件数、各ケースの内容、選んだ結果、メモの全文 | サイドバー、目次、ページ上部の操作部品、絞り込みで消えたケース |

ケースの途中では改ページしない。

## 固定の文言を翻訳する

テスト画面の固定の文言 (「実施者」「OK」など) は、gettext のカタログ `testkit` を通る。翻訳するときは `tools/locales/<言語>/LC_MESSAGES/testkit.po` を作り、`.mo` にコンパイルする。用意しないと日本語のまま出る。ケースの本文は翻訳しない。英語版の作り方は [ビルドと配布](05-build-and-distribution.md#英語版を足す) にある。

## 次に読むもの

- ビルドして配る: [ビルドと配布](05-build-and-distribution.md)
