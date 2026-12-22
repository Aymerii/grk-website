import flask
import hashlib
import sqlite3
import secrets

app = flask.Flask(__name__)

def joueur_connecte():
    code = flask.request.cookies.get("session")
    con= sqlite3.connect("grk.sqlite3")
    cur= con.cursor()
    cur.execute("""SELECT "pseudo","email","solde","admin","id" FROM "utilisateurs" WHERE "cookie"=?;""",(code,))
    joueur = cur.fetchall()
    con.close()
    return joueur

def achats_joueur(id_joueur):
    con= sqlite3.connect("grk.sqlite3")
    cur= con.cursor()
    cur.execute("""SELECT "date","nom","prix" FROM "achats" WHERE "id_utilisateur"=? ORDER BY "id" DESC;""",(id_joueur,))
    achats = cur.fetchall()
    con.close()
    return achats

def liste_message():
    con= sqlite3.connect("grk.sqlite3")
    cur= con.cursor()
    cur.execute("""SELECT time("messages"."heure"),"utilisateurs"."pseudo","messages"."texte" FROM "messages","utilisateurs" WHERE "messages"."id_utilisateur"="utilisateurs"."id" ORDER BY "messages"."id";""")
    messages = cur.fetchall()
    con.close()
    return messages

    
@app.route("/")
def accueil():
    return flask.render_template("index.html")

@app.route("/bestiaire")
def bestiaire():
    return flask.render_template("bestiaire.html")

@app.route("/boutique")
def boutique():
    joueur = joueur_connecte()
    categorie = flask.request.args.get("categorie")
    con= sqlite3.connect("grk.sqlite3")
    cur= con.cursor()
    if categorie == None:
        cur.execute("""SELECT "id","nom","categorie","description","prix","stock","image" FROM "articles";""")
    else:
        cur.execute("""SELECT "id","nom","categorie","description","prix","stock","image" FROM "articles" WHERE "categorie"=?;""",(categorie,))
    articles = cur.fetchall()
    con.close()
    if joueur == []:
        return flask.render_template("boutique.html",liste_articles=articles, categorie=categorie)
    else:
        fond =joueur[0][2]/100
        return flask.render_template("boutique.html", liste_articles=articles, solde = fond, categorie=categorie)

@app.route("/tchat")
def tchat():
    con= sqlite3.connect("grk.sqlite3")
    cur= con.cursor()
    cur.execute("""DELETE FROM "messages" WHERE date("heure")!=date('now','localtime');""")
    con.commit()
    con.close()
    return flask.render_template("tchat.html")

@app.route("/messages")
def messages():
    return flask.render_template("messages.html",messages=liste_message())

@app.route("/compte")
def compte():
    joueur = joueur_connecte()
    if joueur == []:
        return flask.redirect("/connexion")
    else:
        fond =joueur[0][2]/100
        return flask.render_template("compte.html", pseudo= joueur[0][0], email= joueur[0][1], solde = fond ,admin=joueur[0][3],achats=achats_joueur(joueur[0][4]))

@app.route("/connexion", methods=["GET","POST"])
def connexion():
    if flask.request.method == "GET":
        joueur = joueur_connecte()
        if joueur != []:
            return flask.redirect("/compte")
        else:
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
            con.close()
            return flask.render_template("connexion.html", message_connexion="Pseudo ou mot de passe incorrect", couleur="rouge")
        else:
            id_utilisateur = compte[0][0]
            code =secrets.token_hex(16)
            cur.execute("""UPDATE"utilisateurs" SET"cookie"=? WHERE "id"= ?;""",(code,id_utilisateur))
            con.commit()
            con.close()
            resp= flask.redirect("/compte")
            resp.set_cookie("session",code,max_age= 86400)
            return resp


@app.route("/inscription", methods=["POST"])
def inscription():
    pseudo = flask.request.form["pseudo"]
    email = flask.request.form["email"]
    mdp = flask.request.form["mdp"]
    mdp = hashlib.sha256(mdp.encode()).hexdigest()
    question = flask.request.form["question"]
    reponse= flask.request.form["reponse"]
    reponse = hashlib.sha256(reponse.encode()).hexdigest()

    con= sqlite3.connect("grk.sqlite3")
    cur= con.cursor()
    cur.execute("""SELECT "id" FROM "utilisateurs" WHERE "pseudo"=? OR "email"=?;""",(pseudo,email))
    deja =cur.fetchall()
    if deja != []:
        con.close()
        return flask.render_template("connexion.html", message_inscription="Pseudo ou e-mail déjà utilisé", couleur="rouge")
    else:
        cur.execute("""INSERT INTO "utilisateurs"("pseudo","email","mot_de_passe","question","reponse") VALUES (?,?,?,?,?);""",(pseudo,email,mdp,question,reponse))
        con.commit()
        con.close()
        return flask.render_template("connexion.html", message_inscription="Compte crée, tu peux maintenant te connecter", couleur="vert")

@app.route("/deconnexion", methods=["GET"])
def deconnexion():
    code = flask.request.cookies.get("session")
    con= sqlite3.connect("grk.sqlite3")
    cur= con.cursor()
    cur.execute("""UPDATE"utilisateurs" SET"cookie"=NULL WHERE "cookie"=?;""",(code,))
    con.commit()
    con.close()
    resp = flask.redirect("/connexion")
    resp.delete_cookie("session")
    return resp

@app.route("/mot_de_passe", methods=["POST"])
def mot_de_passe():
    joueur = joueur_connecte()
    if joueur == []:
        return flask.redirect("/connexion")
    fond =joueur[0][2]/100

    code = flask.request.cookies.get("session")
    ancien = flask.request.form["ancien_mdp"]
    ancien = hashlib.sha256(ancien.encode()).hexdigest()
    nouveau = flask.request.form["nouveau_mdp"]
    nouveau = hashlib.sha256(nouveau.encode()).hexdigest()
    con = sqlite3.connect("grk.sqlite3")
    cur= con.cursor()
    cur.execute("""SELECT "id" FROM "utilisateurs" WHERE "cookie"=? AND "mot_de_passe"=?;""",(code,ancien))
    compte = cur.fetchall()
    if compte == []:
        con.close()
        return flask.render_template("compte.html", pseudo= joueur[0][0], email= joueur[0][1], solde = fond,admin=joueur[0][3],achats=achats_joueur(joueur[0][4]), message_chg_mdp="Ancien mot de passe incorrect", couleur="rouge")
    else:
        cur.execute("""UPDATE"utilisateurs" SET"mot_de_passe"=? WHERE "id"= ?;""",(nouveau,compte[0][0]))
        con.commit()
        con.close()
        return flask.render_template("compte.html", pseudo= joueur[0][0], email= joueur[0][1], solde = fond,admin=joueur[0][3] ,achats=achats_joueur(joueur[0][4]),message_chg_mdp="Mot de passe changé", couleur="vert")

@app.route("/oubli", methods=["GET","POST"])
def oubli():
    if flask.request.method == "GET":
            return flask.render_template("oubli.html")
    if flask.request.method == "POST":
            pseudo = flask.request.form["pseudo"]
            question = flask.request.form["question"]
            reponse = flask.request.form["reponse"]
            reponse = hashlib.sha256(reponse.encode()).hexdigest()
            nouveau_mdp = flask.request.form["nouveau_mdp"]
            nouveau_mdp = hashlib.sha256(nouveau_mdp.encode()).hexdigest()

            con = sqlite3.connect("grk.sqlite3")
            cur= con.cursor()
            cur.execute("""SELECT "id" FROM "utilisateurs" WHERE "pseudo"=? AND "question"=? AND "reponse"=?;""",(pseudo,question,reponse))
            compte = cur.fetchall()
            if compte == []:
                con.close()
                return flask.render_template("oubli.html", message_oubli="Pseudo, question ou réponse incorrect", couleur="rouge")
            else:
                cur.execute("""UPDATE"utilisateurs" SET"mot_de_passe"=? WHERE "id"= ?;""",(nouveau_mdp,compte[0][0]))
                con.commit()
                con.close()
                return flask.render_template("connexion.html", message_connexion="Mot de passe changé, tu peux te connecter", couleur="vert")

@app.route("/crediter",methods=["POST"])
def crediter():
    joueur = joueur_connecte()
    if joueur == []:
        return flask.redirect("/connexion")
    if joueur[0][3] != 1:
        return flask.redirect("/compte")
    fond =joueur[0][2]/100
    pseudo = flask.request.form["pseudo"]
    montant = flask.request.form["montant"]
    montant =round(float(montant)*100)
    con = sqlite3.connect("grk.sqlite3")
    cur= con.cursor()
    cur.execute("""SELECT "id" FROM "utilisateurs" WHERE "pseudo"=?;""",(pseudo,))
    compte = cur.fetchall()
    if compte == []:
        con.close()
        return flask.render_template("compte.html", pseudo= joueur[0][0], email= joueur[0][1], solde = fond,admin=joueur[0][3] ,achats=achats_joueur(joueur[0][4]),message_credit="Joueur introuvable", couleur="rouge")
    else:
        cur.execute("""UPDATE"utilisateurs" SET"solde"="solde"+? WHERE "id"= ?;""",(montant,compte[0][0]))
        con.commit()
        con.close()
        joueur = joueur_connecte()
        fond =joueur[0][2]/100
        return flask.render_template("compte.html", pseudo= joueur[0][0], email= joueur[0][1], solde = fond,admin=joueur[0][3] ,achats=achats_joueur(joueur[0][4]),message_credit="Compte crédité", couleur="vert")

@app.route("/acheter",methods=["POST"])
def acheter():
    joueur = joueur_connecte()
    if joueur == []:
        return flask.redirect("/connexion")
    id_article = flask.request.form["id_article"]
    con= sqlite3.connect("grk.sqlite3")
    cur= con.cursor()
    cur.execute("""SELECT "prix","stock","nom" FROM "articles" WHERE "id"=?;""",(id_article,))
    article = cur.fetchall()
    if article == []:
        con.close()
        return flask.redirect("/boutique")
    prix = article[0][0]
    stock = article[0][1]
    solde = joueur[0][2]
    if stock < 1:
            message = "Plus de stock"
            couleur = "rouge"
    elif solde < prix:
            message = "Solde insuffisant"
            couleur = "rouge"
    else:
        cur.execute("""UPDATE"utilisateurs" SET"solde"="solde"-? WHERE "id"= ?;""",(prix,joueur[0][4]))
        cur.execute("""UPDATE"articles" SET"stock"="stock"-1 WHERE "id"= ?;""",(id_article,))
        cur.execute("""INSERT INTO "achats"("id_utilisateur","id_articles","nom","prix","date") VALUES (?,?,?,?,datetime('now','localtime'));""",(joueur[0][4],id_article,article[0][2],prix))
        con.commit()
        message = "Achat effectué"
        couleur = "vert"

    cur.execute("""SELECT "id","nom","categorie","description","prix","stock","image" FROM "articles";""")
    articles = cur.fetchall()
    con.close()
    joueur = joueur_connecte()
    fond =joueur[0][2]/100
    return flask.render_template("boutique.html", liste_articles=articles, solde = fond, message_achat=message, categorie=None, couleur=couleur)

@app.route("/ajouter_article",methods=["POST"])
def ajouter_article():
    joueur = joueur_connecte()
    if joueur == []:
        return flask.redirect("/connexion")
    if joueur[0][3] != 1:
        return flask.redirect("/compte")
        
    fond =joueur[0][2]/100
    nom= flask.request.form["nom"]
    categorie = flask.request.form["categorie"]
    description = flask.request.form["description"]
    prix = flask.request.form["prix"]
    prix = round(float(prix)*100)
    stock = flask.request.form["stock"]
    stock = int(stock)
    image = flask.request.form["image"]

    con = sqlite3.connect("grk.sqlite3")
    cur= con.cursor()
    cur.execute("""INSERT INTO "articles"("nom","categorie","description","prix","stock","image") VALUES (?,?,?,?,?,?);""",(nom,categorie,description,prix,stock,image))
    con.commit()
    con.close()
    return flask.render_template("compte.html", pseudo= joueur[0][0], email= joueur[0][1], solde = fond,admin=joueur[0][3] ,achats=achats_joueur(joueur[0][4]),message_article="Article ajouté", couleur="vert")


@app.route("/modifier_stock",methods=["POST"])
def modifier_stock():
    joueur = joueur_connecte()
    if joueur == []:
        return flask.redirect("/connexion")
    if joueur[0][3] != 1:
        return flask.redirect("/compte")
    fond =joueur[0][2]/100

    nom_article = flask.request.form["nom_article"]
    nouveau_stock = flask.request.form["nouveau_stock"]
    nouveau_stock = int(nouveau_stock)
    
    con = sqlite3.connect("grk.sqlite3")
    cur= con.cursor()
    cur.execute("""SELECT "id" FROM "articles" WHERE "nom"=?;""",(nom_article,))
    article = cur.fetchall()
    if article == []:
        con.close()
        return flask.render_template("compte.html", pseudo= joueur[0][0], email= joueur[0][1], solde = fond,admin=joueur[0][3] ,achats=achats_joueur(joueur[0][4]),message_stock="Article introuvable", couleur="rouge")
    else:
        cur.execute("""UPDATE"articles" SET"stock"=? WHERE "id"= ?;""",(nouveau_stock,article[0][0]))
        con.commit()
        con.close()
        return flask.render_template("compte.html", pseudo= joueur[0][0], email= joueur[0][1], solde = fond,admin=joueur[0][3] ,achats=achats_joueur(joueur[0][4]),message_stock="Stock modifié", couleur="vert")

@app.route("/supprimer_article",methods=["POST"])
def supprimer_article():
    joueur = joueur_connecte()
    if joueur == []:
        return flask.redirect("/connexion")
    if joueur[0][3] != 1:
        return flask.redirect("/compte")
    fond =joueur[0][2]/100

    nom_supprime = flask.request.form["nom_supprime"]
    
    con = sqlite3.connect("grk.sqlite3")
    cur= con.cursor()
    cur.execute("""SELECT "id" FROM "articles" WHERE "nom"=?;""",(nom_supprime,))
    article = cur.fetchall()
    if article == []:
        con.close()
        return flask.render_template("compte.html", pseudo= joueur[0][0], email= joueur[0][1], solde = fond,admin=joueur[0][3] ,achats=achats_joueur(joueur[0][4]),message_stock="Article introuvable", couleur="rouge")
    else:
        cur.execute("""DELETE FROM "articles" WHERE "id"= ?;""",(article[0][0],))
        con.commit()
        con.close()
        return flask.render_template("compte.html", pseudo= joueur[0][0], email= joueur[0][1], solde = fond,admin=joueur[0][3] ,achats=achats_joueur(joueur[0][4]),message_stock="Article supprimé", couleur="vert")

@app.route("/envoyer", methods=["POST"])
def envoyer():
    joueur = joueur_connecte()
    if joueur == []:
        return flask.redirect("/connexion")
    texte = flask.request.form["message"]
    con = sqlite3.connect("grk.sqlite3")
    cur= con.cursor()
    cur.execute("""INSERT INTO "messages"("id_utilisateur","texte","heure") VALUES (?,?,datetime('now','localtime'));""",(joueur[0][4],texte))
    con.commit()
    con.close()
    return flask.redirect("/tchat")

if __name__ == "__main__":
    app.run(debug=True)
