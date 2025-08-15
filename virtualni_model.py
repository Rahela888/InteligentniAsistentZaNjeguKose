from flask import Flask, render_template, request, session, redirect, url_for, abort
from openai import OpenAI
import firebase_admin
from firebase_admin import credentials, auth

app = Flask(__name__)
app.secret_key = "tajni_tajni_ključ"

cred = credentials.Certificate("ai-za-njegu-kose-firebase-adminsdk-fbsvc-0ec04f573a.json")
firebase_admin.initialize_app(cred)

client = OpenAI(api_key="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")  

def inteligentni_frizer(user_prompt):
    system_prompt = (
        "Ti si stručni edukator za frizere/ke. "
        "Odgovaraj stručno, jasno i detaljno ISKLJUČIVO na jeziku kojem ti je postavljeno pitanje "
        "odgovaraj na sva pitanja o šišanju, bojanju, stiliziranju i njezi kose! "
        "Odgovori moraju biti korisni, točni, detaljni i informativni. "
        "Ako ne znaš odgovor, reci da ne znaš."
    )
    response = client.chat.completions.create(
        model="gpt-4o-mini",  
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        max_tokens=350,
        temperature=1
    )
    return response.choices[0].message.content.strip()

@app.route("/set_username", methods=["POST"])
def set_username():
    username = request.json.get("username")
    if not username:
        return {"error": "Username not provided"}, 400
    session["username"] = username
    return {"message": "Username set successfully."}, 200

@app.route("/registracija")
def registracija():
    return render_template("registracija.html")

@app.route("/login")
def login():
    return render_template("login.html")

@app.route("/chat", methods=["GET", "POST"])
def chatbot():
    uid = None
    email = None
    username = session.get("username")
    current_user = username or email or uid or "default"

    if "user_histories" not in session:
        session["user_histories"] = {}
    if current_user not in session["user_histories"]:
        session["user_histories"][current_user] = []

    if request.method == "POST":
        pitanje = request.form.get("pitanje", "").strip()
        if pitanje:
            odgovor = inteligentni_frizer(pitanje)
            session["user_histories"][current_user].append({"pitanje": pitanje, "odgovor": odgovor})
            session.modified = True

    history = session["user_histories"][current_user]
    return render_template("front.html", history=history)

@app.route("/pozdrav")
def pozdrav():
    username = session.get("username")
    if not username:
        return redirect(url_for("chatbot"))
    return render_template("pozdrav.html", username=username)

@app.route("/")
def home():
    return redirect(url_for("registracija"))

if __name__ == "__main__":
    app.run(debug=True)
