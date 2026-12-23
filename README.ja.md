# claude-dev-kit

**English: [README.md](README.md)**

[Claude Code](https://github.com/anthropics/claude-code) のスキル集です。長く続けた複数エージェントでの開発で作った決まりと道具を、どのリポジトリでも使えるように一般化しました。2 つのプラグインを持つマーケットプレイスです。

## インストール

```text
/plugin marketplace add kousuke-takeuchi/claude-dev-kit
/plugin install dev-workflow@claude-dev-kit
/plugin install manual-kit@claude-dev-kit
```

シェルからは `claude plugin marketplace add kousuke-takeuchi/claude-dev-kit` のあと、`claude plugin install dev-workflow@claude-dev-kit` を実行します。

## プラグインとスキル

### dev-workflow

| スキル | 内容 |
|---|---|
| `test-as-spec` | すべてのテストに英語 1 文と日本語 1 文を書く。`gen_spec.py` が二言語の仕様書を作り、CI が鮮度を検査する |
| `docstring-rules` | すべてに Google 形式の docstring、公開しているものすべてに単体テスト。`check_docstrings.py`、`check_test_coverage.py`、ruff の設定 |
| `doc-structure` | 文書の置き場所（番号付きの章、目次の README、内部資料の索引と先頭情報、設計書と計画）、人気のリポジトリを参考にした README のひな形、文書の言語（1 言語だけで書き、仕様や計画など文書の種類ごとに指定できる）、図の選択（Mermaid か draw.io と SVG）、画面の画像と GIF。`check_docs.py` が、リンク、画像、Mermaid の ID、索引、言語の対、先頭情報、商標の表記（任意）を検査する |
| `git-release-safety` | AI の署名を入れない。worktree と `feature/` ブランチ（`--no-track`、push の先を明示）。1 変更 1 PR で main 向け。検証した sha を push。merge 後に worktree を片付けるとき、追跡されていない秘密情報を消さない。本番は人が判断 |
| `plugin-for-one-off-features` | 1 つの顧客だけの機能は、機能フラグ付きのプラグインにする |
| `agent-team-policy` | 調査と設計は main のセッション、Sonnet が実装、Opus がレビューと修正。小さな変更は直接実装。画面は先にデザイン。段階ごとの後始末 |
| `local-ci` | `check-all.sh`: CI の検査を手元で並列に流し、PASS / FAIL / SKIP の一覧を出す |
| `setup-project-rules` | テンプレートからプロジェクトの `CLAUDE.md`（と任意でグローバルの規則）を足す |
| `kit-settings` | キット全体の設定。返事の言語（既定は日本語）、無効にするルール、検査の制限時間、実装とレビューのモデル、確認なしの push。利用者ごと（プラグインの設定）とプロジェクトごと（`.claude/claude-dev-kit.json`）に変更できる |
| `fast-checks` | テストとビルドを制限時間に収める。長くなったら計測し、並列実行と遅い処理の見直しをする。テストは減らさない |
| `research-before-design` | 仕様と画面の前に、同じ分野の製品と手本のアプリを調べる。画面ごとの手本の表。調べたことと決めたことをリポジトリに書く |
| `design-in-opendesign` | 画面はすべて先に OpenDesign でデザインする。数値ではなくデザインの方向性と手本の製品名で依頼し、1 回に 1 つの観点だけを変更する。デザインシステムのファイル (`DESIGN.md`) と一緒に `design/opendesign/` で git に入れ、承認を得てから、そのデザインのとおりに実装する |
| `no-real-data` | 見本と計画は仮の値にする。社外秘の資料の値をコミットしない。push の前に検索する |
| `backend-api-rules` | サービス層、エラーの形、API ごとの権限とテナント分離のテスト、CI での OpenAPI の差分、同時実行のテスト、機能フラグを API で強制 |

### 設定

| キー | 既定 | 意味 |
|---|---|---|
| `language` | `Japanese` | やり取りと報告の言語 |
| `doclanguage` | 空 | すべての文書（README、docs、仕様、計画、マニュアル）の言語。空のときは `language` と同じ。文書はこの言語だけで書き、別の言語の写しは作らない |
| `doclanguages` | 空 | 別の言語で書く文書の種類。例: `spec=English, plan=English`（種類: `readme`、`docs`、`internal`、`spec`、`plan`、`research`、`manual`） |
| `disabled` | 空 | 無効にするスキル。カンマ区切り（例: `test-as-spec, backend-api-rules`） |
| `fullbudget` | `180` | ローカルの検査全体の制限時間（秒） |
| `quickbudget` | `30` | 対象を絞ったテストの制限時間（秒） |
| `implementer` | `sonnet` | 実装のサブエージェントのモデル |
| `reviewer` | `opus` | レビューと修正のモデル |
| `autopush` | `false` | `true` にすると、レビューと検証のあと、確認なしで開発ブランチに push する（本番には push しない）。`false` では、push のたびに確認する |

すべてのプロジェクトに共通の設定は、Claude Code の `/plugin` で dev-workflow を選んで変更します。シェルからは次のコマンドで変更します。

```bash
echo '{"language": "English", "fullbudget": "300"}' | claude plugin configure dev-workflow@claude-dev-kit --values-stdin
```

プロジェクトごとの設定は、リポジトリの `.claude/claude-dev-kit.json` に書いてコミットします。こちらが優先されます。

```json
{ "disabled": ["backend-api-rules"], "fullbudget": 300, "doclanguages": { "plan": "English" } }
```

次のセッションから反映されます。フックは `python3` を使います。`python3` が無い環境では、言語の設定だけが反映されます。

### manual-kit

| スキル | 内容 |
|---|---|
| `user-manual` | Sphinx + MyST の雛形。オフラインで開ける説明書と、`TC-*.md` から作るテスト実施画面（testkit）。ページの書き方 |
| `manual-screenshots` | `shots.yaml` から Playwright で画面を撮り、手順の番号とそろえた四角い枠と番号を描く |
| `ja-help-writing` | 画面の文言、説明書、文書の日本語の決まり。語の選び方、文体、画面の文言、［］の表記、用語集の雛形 |

![番号付きの枠](plugins/manual-kit/skills/manual-screenshots/example/_images/example-form.png)

## 必要なもの

- スクリプトは Python 3.11 以上（`gen_spec.py` が `tomllib` を使う）。説明書の雛形は Python 3.12。
- 画面の撮影には `pyyaml` と `playwright`。説明書には `scaffold/requirements*.txt` の固定した版。

## 一緒に使うと良いもの

別のプロジェクトで、それぞれのライセンスがあります。このリポジトリにはコードを含めていません。

- [superpowers](https://github.com/obra/superpowers)（マーケットプレイス: `obra/superpowers-marketplace`）: ブレインストーミング、計画、サブエージェントでの開発、コードレビュー。`agent-team-policy` はこれを前提にしています。
- [caveman](https://github.com/JuliusBrussee/caveman): 出力を短くしてトークンを節約する。
- [context-mode](https://github.com/mksglu/context-mode): 大きなツールの出力をコンテキストに入れない。

## 開発

```bash
python3 -m pip install pytest pyyaml sphinx==9.1.1 myst-parser==5.2.0 sphinx-design==0.8.0 furo==2025.12.19
python3 -m pytest plugins
claude plugin validate .
```

## ライセンス

[MIT](LICENSE)。説明書の雛形の出力には、Sphinx、Furo、sphinx-basic-ng、sphinx-design、Pygments の CSS と JavaScript（BSD-2-Clause と MIT）が入ります。`plugins/manual-kit/skills/user-manual/references/05-build-and-distribution.md` を参照してください。
