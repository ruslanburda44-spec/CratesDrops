import os
import requests
from flask import Flask, request, jsonify

app = Flask(__name__)
BOT_TOKEN = os.environ.get("BOT_TOKEN")


@app.route("/")
def home():
    return "CratesDrops server is running!"


@app.route("/create-invoice", methods=["POST"])
def create_invoice():
    data = request.get_json(silent=True) or {}
    user_id = data.get("user_id")
    stars = int(data.get("stars", 10))

    if not BOT_TOKEN:
        return jsonify({"error": "BOT_TOKEN is missing"}), 500
    if stars < 1:
        return jsonify({"error": "Invalid stars amount"}), 400

    url = f"https://api.telegram.org/bot{BOT_TOKEN}/createInvoiceLink"
    payload = {
        "title": "Монеты в CratesDrops",
        "description": "Покупка монет для открытия кейсов",
        "payload": f"stars:{user_id}:{stars}",
        "provider_token": "",
        "currency": "XTR",
        "prices": [{"label": "Coins", "amount": stars}],
    }

    resp = requests.post(url, json=payload, timeout=15).json()
    if resp.get("ok"):
        return jsonify({"invoice_link": resp["result"]})
    return jsonify({"error": resp.get("description", "Telegram API error")}), 400


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
