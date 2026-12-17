import flask
import hashlib
import sqlite3
import secrets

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

@app.route("/connexion", methods=["GET","POST"])
def connexion():
    if flask.request.method == "GET":
        return flask.render_template("connexion.html")
    if flask.request.method == "POST":
        pseudo = flask.request.form["pseudo"]
        mdp = flask.request.form["mdp"]
        mdp = hashlib.sha256(mdp.encode()).hexdigest()
        con= sqlite3.connect("grk.sqlite3")
        cur= con.cursor()
        cur.execute("""SELECT "id" FROM "utilisateurs" WHERE "pseudo"= ? AND "mot_de_passe"= ?;""",(pseudo,mdp))
        compte = cur.fetchall()

        if compte == []:
            return "pseudo ou mot de passe incorrect"
            con.close()
        else:
            id_utilisateur = compte[0][0]
            code =secrets.token_hex(16)
            cur.execute("""UPDATE"utilisateurs" SET"cookie"=? WHERE "id"= ?;""",(code,id_utilisateur))
            con.commit()
            con.close()
            resp= flask.make_response("connecté",200)
            resp.set_cookie("session",code,max_age= 86400)
            return resp


@app.route("/inscription", methods=["POST"])
def inscription():
    pseudo = flask.request.form["pseudo"]
    email = flask.request.form["email"]
    mdp = flask.request.form["mdp"]
    mdp = hashlib.sha256(mdp.encode()).hexdigest()

    con= sqlite3.connect("grk.sqlite3")
    cur= con.cursor()
    cur.execute("""SELECT "id" FROM "utilisateurs" WHERE "pseudo"=? OR "email"=?;""",(pseudo,email))
    deja =cur.fetchall()
    if deja != []:
        con.close()
        return "pseudo ou e-mail déjà utilisé"
    else:
        cur.execute("""INSERT INTO "utilisateurs"("pseudo","email","mot_de_passe") VALUES (?,?,?);""",(pseudo,email,mdp))
    con.commit()
    con.close()
    return "compte crée"

if __name__ == "__main__":
    app.run(debug=True)
