{# 会議録の出典の URL。TEI のヘッダーから取り出した形 #}

select * from read_parquet('data/meetings/*.parquet')
