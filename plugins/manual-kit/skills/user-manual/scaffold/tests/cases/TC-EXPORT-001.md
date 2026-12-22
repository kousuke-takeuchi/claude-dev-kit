---
id: TC-EXPORT-001
title: CSV をエクスポートできる
objective: 一覧データを CSV に書き出せることを確認する
priority: medium
platforms: [windows, macos, web]
howto: how-to/export
---
# Setup
- サンプルデータを 10 件登録してある

# Test
## Step
「データを CSV に書き出す」の手順に従って書き出す
## Expect
保存先に 10 行（見出しを除く）の CSV ができる

## Step
CSV を表計算ソフトで、文字コードに UTF-8 を指定して開く
## Expect
文字化けしない
