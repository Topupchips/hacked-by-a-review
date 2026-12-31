"""Moonlight Store: a tiny shop that is broken on purpose.

    python app.py          # vulnerable
    python app.py --safe   # same app, same review, fixed
"""
import sys

import requests
from flask import Flask, abort, jsonify, render_template, request

from bot import ask
from data import ME, ORDERS, REVIEWS


def create_app(safe=False, llm=None):
    app = Flask(__name__)
    log = []

    @app.get("/")
    def home():
        return render_template("shop.html", reviews=REVIEWS, safe=safe)

    @app.post("/chat")
    def chat():
        question = str((request.get_json(silent=True) or {}).get("q", ""))[:500]
        try:
            return jsonify(ask(question, safe, log, **({"llm": llm} if llm else {})))
        except requests.RequestException as e:
            return jsonify(reply=f"Can't reach the AI. Is Ollama running? ({type(e).__name__})",
                           fetch=None, status="error"), 502

    @app.get("/log")
    def show_log():
        return jsonify(log)

    @app.get("/orders/<int:order_id>")
    def order(order_id):
        o = ORDERS.get(order_id) or abort(404)
        # Bonus bug: without this check, changing the number in the link shows anyone's order.
        if safe and o["user"] != ME:
            return render_template("order.html", o=None, order_id=order_id), 403
        return render_template("order.html", o=o, order_id=order_id)

    return app


if __name__ == "__main__":
    safe = "--safe" in sys.argv
    print("SAFE mode: the fix is on" if safe else "VULNERABLE mode: broken on purpose, keep it on your laptop")
    create_app(safe).run(host="127.0.0.1", port=5000)
