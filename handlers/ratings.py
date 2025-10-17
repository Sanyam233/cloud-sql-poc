import json

from pg.ratings import create_rating_in_pg, get_ratings_from_pg


def get_ratings_handler():
    ratings = get_ratings_from_pg()
    return json.dumps({"rows": ratings})


def create_rating_handler(params):
    result = create_rating_in_pg(params)
    return json.dumps({"rows": result})
