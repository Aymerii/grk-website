import flask

app = flask.Flask(__name__)

@app.route("/")
def accueil():
    return flask.render_template("index.html")

@app.route("/bestiaire")
def bestiaire():
    return flask.render_template("bestiaire.html")

@app.route("/boutique")
def boutique():
    return flask.render_template("boutique.html")

@app.route("/tchat")
def tchat():
    return flask.render_template("tchat.html")

@app.route("/compte")
def compte():
    return flask.render_template("compte.html")

@app.route("/connexion")
def connexion():
    return flask.render_template("connexion.html")


if __name__ == "__main__":
    app.run(debug=True)
