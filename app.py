# -*- coding: utf-8 -*-
from flask import Flask, render_template, request, redirect, url_for, session, send_file
import pandas as pd
import os

app = Flask(__name__)
app.secret_key = "mot_de_passe_secret_grimoire"
EXCEL_FILE = "reponses_hotels.xlsx"
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "admin123")

QUESTIONS = [
    ("Quel est le nom de l'hôtel ?", "text"),
    ("Est-ce qu'une société est à valoriser ou il existe une OpCo et une PropCo ?",
     ["Une seule société à valoriser", "OpCo", "PropCo", "Les deux (OpCo & PropCo)"]),
    ("Si OpCo et PropCo, quelle société souhaitez-vous valoriser ?", "text"),
    ("Quel est le classement de l'hôtel (nombre d'étoiles) ?", ["1", "2", "3", "4", "5"]),
    ("Quelle est la forme de la société à valoriser ?", ["SARL", "SAS", "SA", "EURL", "SNC", "Autre"]),
    ("Quel est le numéro SIREN de la société à valoriser ?", "text"),
    ("Quel est son code postal ?", "text"),
    ("De combien de chambres dispose l'hôtel ?", "number"),
    ("Dans quelle zone se situe l'hôtel ?", ["Paris/Ile de France", "Métropole", "Alpin", "Balnéaire", "Ville secondaire", "Autre"]),
    ("Quelle est la catégorie de l'hôtel ?", ["Économique", "Milieu de Gamme", "Haut de Gamme", "Luxe"]),
    ("L'hôtel est-il sous contrat de franchise, gestion ou affiliation ?", ["Aucun", "Franchise", "Gestion", "Affiliation"]),
    ("Si oui, avec quelle marque/groupe ?", "text"),
    ("Si oui, la cession du contrat nécessite un agrément ? Si vous ne savez pas nous étudierons cela pour vous", ["Oui", "Non"]),
    ("Quel est le capital de la société à valoriser ?", "text"),
    ("De combien de droits sociaux est composé ce capital ?", "number"),
    ("Combien de droits sociaux sont à céder ?", "number"),
    ("L'hôtel possède-t-il un restaurant exploité à l'intérieur ?", ["Oui", "Non"]),
    ("Quelle est l'année de la dernière rénovation ?", "number"),
    ("Quel est le budget d'investissement des années à venir ?", "number"),
    ("Quel est votre Revenu Moyen par Chambre (RMC) en euros ?", "number"),
    ("Quel est votre taux d'occupation (TO) en % ?", "number"),
    ("L'hôtel est-il ouvert de manière saisonnière ?", ["Oui", "Non"]),
    ("L'hôtel dispose-t-il d'un espace permettant d'organiser des MICE ?", ["Oui", "Non"]),
    ("L'hôtel dispose-t-il d'un SPA ?", ["Oui", "Non"]),
    ("L'hôtel dispose-t-il d'un parking privé ?", ["Oui", "Non"]),
    ("L'hôtel dispose-t-il d'une boutique particulière ?", ["Oui", "Non"]),
    ("Merci de nous décrire le Room-mix de votre établissement ?", "text")
]

def save_to_excel(data: dict):
    df_new = pd.DataFrame([data])
    if os.path.exists(EXCEL_FILE):
        df_existing = pd.read_excel(EXCEL_FILE)
        df_all = pd.concat([df_existing, df_new], ignore_index=True)
    else:
        df_all = df_new
    df_all.to_excel(EXCEL_FILE, index=False)

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/questionnaire", methods=["GET", "POST"])
def questionnaire():
    if request.method == "POST":
        responses = {QUESTIONS[i][0]: request.form.get(str(i)) for i in range(len(QUESTIONS))}
        save_to_excel(responses)
        return render_template("questionnaire.html", questions=QUESTIONS, success=True)
    return render_template("questionnaire.html", questions=QUESTIONS, success=False)

@app.route("/admin", methods=["GET", "POST"])
def admin():
    if request.method == "POST":
        if request.form.get("password") == ADMIN_PASSWORD:
            session["admin"] = True
            return redirect(url_for("download"))
        return render_template("admin.html", error=True)
    return render_template("admin.html", error=False)

@app.route("/download")
def download():
    if not session.get("admin"):
        return redirect("/admin")
    if os.path.exists(EXCEL_FILE):
        return send_file(EXCEL_FILE, as_attachment=True)
    return "<h3>Aucune donnée disponible</h3>"

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
