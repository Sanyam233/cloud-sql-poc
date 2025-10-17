gcloud sql import csv testdb \
    gs://test-gbq-exports/rating-export-000000000000.csv \
    --database=postgres \
    --table=ratings \
    --columns=id,name,rating,origin,created_at