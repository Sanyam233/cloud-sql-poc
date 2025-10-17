-- Create a new rating for a user and item
-- Returns: Complete rating record with generated ID and timestamp

INSERT INTO ratings (
    name,
    origin, 
    rating
) VALUES (
    :name,
    :origin,
    :rating
)
RETURNING 
    id,
    name,
    origin,
    rating;