import random
import uuid
from pathlib import Path
from flask import (
    Flask,
    render_template,
    session,
    redirect,
    url_for,
    request,
    abort,
    send_from_directory,
)


# --- ELO
def elo_rating(rating_a, rating_b, score_a):
    """
    Calculates the new ELO ratings for two players.
    :param rating_a: The ELO rating of player A.
    :param rating_b: The ELO rating of player B.
    :param score_a: The score of player A. 1 for a win, 0.5 for a draw, 0 for a loss.
    :return: A tuple with the new ratings for player A and player B.
    """
    k_factor = 32
    expected_score_a = 1 / (1 + 10 ** ((rating_b - rating_a) / 400))
    new_rating_a = rating_a + k_factor * (score_a - expected_score_a)
    new_rating_b = rating_b + k_factor * ((1 - score_a) - (1 - expected_score_a))
    return round(new_rating_a), round(new_rating_b)


# --- Picture
class Picture:
    def __init__(self, path, elo=1500):
        self.path = path
        self.elo = elo
        self.id = str(uuid.uuid4())

    def __repr__(self):
        return f"<Picture {self.path} ({self.elo})>"

    def to_dict(self):
        return {
            "path": self.path,
            "elo": self.elo,
            "id": self.id,
        }

    @classmethod
    def from_dict(cls, data):
        return cls(data["path"], data["elo"])


# --- Flask
def create_app(pictures):
    app = Flask(__name__)
    app.secret_key = os.urandom(24)

    @app.route("/")
    def index():
        # --- Choose two random pictures
        picture1_id, picture2_id = random.sample(list(pictures.keys()), 2)
        picture1, picture2 = pictures[picture1_id], pictures[picture2_id]

        # --- Render
        return render_template(
            "index.html",
            picture1=picture1,
            picture2=picture2,
            pictures=sorted(pictures.values(), key=lambda p: p.elo, reverse=True),
        )

    @app.route("/vote/<winner_id>/<loser_id>")
    def vote(winner_id, loser_id):
        # --- Get pictures
        winner = pictures[winner_id]
        loser = pictures[loser_id]

        # --- Update ELO
        winner.elo, loser.elo = elo_rating(winner.elo, loser.elo, 1)

        # --- Store in session
        if "matches" not in session:
            session["matches"] = []
        session["matches"].append((winner.id, loser.id))

        # --- Update pictures in memory
        pictures[winner_id] = winner
        pictures[loser_id] = loser

        # --- Redirect
        return redirect(url_for("index"))

    @app.route("/rename", methods=["POST"])
    def rename():
        for picture in pictures.values():
            p = picture.path
            new_name = f"{picture.elo:04d}_{picture.id}"
            new_path = p.with_stem(new_name)
            p.rename(new_path)
            picture.path = new_path
        return redirect(url_for("index"))

    @app.route("/img/<picture_id>")
    def serve_picture(picture_id):
        picture = pictures.get(picture_id)
        if not picture:
            abort(404)
        return send_from_directory(picture.path.parent, picture.path.name)

    return app


if __name__ == "__main__":
    import argparse
    import os

    parser = argparse.ArgumentParser(description="Rank pictures with ELO rating.")
    parser.add_argument("picture_paths", nargs="+", help="Paths to the pictures.")
    args = parser.parse_args()

    # --- Load pictures
    pictures = {}
    for path in args.picture_paths:
        p = Path(path).resolve()
        picture = Picture(p)
        pictures[picture.id] = picture

    # --- Run app
    app = create_app(pictures)
    app.run(debug=True)
