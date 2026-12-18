CREATE TABLE "utilisateurs" (
    "id" INTEGER PRIMARY KEY AUTOINCREMENT,
    "pseudo" TEXT NOT NULL UNIQUE,
    "email" TEXT NOT NULL UNIQUE,
    "mot_de_passe" TEXT NOT NULL,
    "question" TEXT NOT NULL,
    "reponse" TEXT NOT NULL,
    "solde" INTEGER DEFAULT 0,
    "admin" INTEGER DEFAULT 0,
    "cookie" TEXT UNIQUE
);

CREATE TABLE "articles" (
    "id" INTEGER PRIMARY KEY AUTOINCREMENT,
    "nom" TEXT NOT NULL,
    "categorie" TEXT NOT NULL,
    "description" TEXT NOT NULL,
    "prix" INTEGER NOT NULL,
    "stock" INTEGER DEFAULT 0,
    "image" TEXT NOT NULL
);

CREATE TABLE "achats" (
    "id" INTEGER PRIMARY KEY AUTOINCREMENT,
    "id_utilisateur" INTEGER NOT NULL,
    "id_articles" INTEGER NOT NULL,
    "date" TEXT NOT NULL
);

CREATE TABLE "messages" (
    "id" INTEGER PRIMARY KEY AUTOINCREMENT,
    "id_utilisateur" INTEGER NOT NULL,
    "texte" TEXT NOT NULL,
    "heure" TEXT NOT NULL
);

INSERT INTO "articles"("nom","categorie","description","prix","stock","image")
VALUES ('Christmas Gun','Skin','Pour cette fin d''année',399,5,'arme_provisoire.png'),
    ('Gold Shotgun','Skin','Ce fusil à pompe vaut de l''or !',299,4,'arme_provisoire.png'),
    ('T-Shirt Ratman','Goodies','T-shirt 100% coton taille S',1999,2,'arme_provisoire.png'),
    ('Nightmare City','DLC','Zone bonus avec 4 niveaux',999,4,'arme_provisoire.png');
