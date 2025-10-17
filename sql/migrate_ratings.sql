EXPORT DATA OPTIONS(
  uri='gs://test-gbq-exports/rating-export-*.csv',
  format='CSV',
  overwrite=true,
  header=false
) AS
SELECT 
  ROW_NUMBER() OVER (ORDER BY name) as id,
  name,
  rating,
  origin
   FROM `direct-archery-468422-s3.Test.Ratings`;