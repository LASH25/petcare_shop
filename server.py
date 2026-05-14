from flask import Flask, request, jsonify
from flask_cors import CORS
import requests

app = Flask(__name__)
CORS(app)

API_KEY = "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"

@app.route('/api/chat', methods=['POST'])
def chat():
    user_message = request.json['message']

    response = requests.post(
        "https://api.openai.com/v1/responses",
        headers={
            "Authorization": f"Bearer {API_KEY}",
            "Content-Type": "application/json"
        },
        json={
            "model": "gpt-4.1-mini",
            "input": user_message
        }
    )

    data = response.json()

    # 🔍 DEBUG (muy importante)
    print(data)

    # ✅ Manejo de errores
    if "error" in data:
        return jsonify({"response": "⚠️ Error: " + data["error"]["message"]})

    try:
        reply = data["output"][0]["content"][0]["text"]
    except:
        return jsonify({"response": "⚠️ No se pudo obtener respuesta de la IA."})

    return jsonify({"response": reply})

if __name__ == "__main__":
    app.run(port=8000)
