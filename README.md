# ParlaMint 欧州の議会の発言

欧州の 29 の議会の発言 807 万件を収録した Queria のデータセット（`queria/parlamint`）です。[ParlaMint 5.0](http://hdl.handle.net/11356/2004) から作ります。

| テーブル | 内容 |
| --- | --- |
| `debates.speeches` | 発言。発言者・政党・話題と本文 |
| `debates.meetings` | 会議 |
| `debates.parliaments` | 収録した議会と期間 |

```sql
-- 2018〜2021 年の政策の話題のうち、防衛と保健が占める割合（語数）
SELECT country_code,
       round(100 * sum(word_count) FILTER (topic = 'Defense') / sum(word_count), 1) AS defense,
       round(100 * sum(word_count) FILTER (topic = 'Health') / sum(word_count), 1) AS health
FROM parlamint.debates.speeches
WHERE date BETWEEN '2018-01-01' AND '2021-12-31'
  AND parliament_code = country_code
  AND topic NOT IN ('Other', 'Mix')
GROUP BY 1
ORDER BY 2 DESC
```

## 読むときの注意

- 話題は、配布元が Comparative Agendas Project の分類で付けた機械の判定です。1 件ずつでは誤りがあるので、多くの発言をまとめた割合で使います
- 話題の割合を出すときは、`topic` の Other と Mix を分母に入れるかどうかを国どうしでそろえます
- 期間は議会ごとに違います。`debates.parliaments` で確かめます
- 本会議だけの議会と、委員会も含む議会があります（`chamber`）
- `party_orientation` は、配布元が Wikipedia の記述から付けた値です
- 発言者が不明の行の一部は、配布元のファイルで列の区切りが 1 つ抜けています。取り込むときに直しています

## 出典と利用条件

- Erjavec, Tomaž; et al. 2025. Multilingual comparable corpora of parliamentary debates ParlaMint 5.0. Slovenian language resource repository CLARIN.SI. http://hdl.handle.net/11356/2004
- ライセンスは [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) です。列の名前と型を変え、出典の URL と語数を追加しています

## ライセンス

このリポジトリのコードのライセンスは [MIT](LICENSE.md) です。データには適用されません。データの利用条件は、出典の説明を確認してください。
