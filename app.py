import os
import json
import google.generativeai as genai
from flask import Flask, request, jsonify, render_template

app = Flask(__name__)

# 🔑 PUT YOUR NEW API KEY HERE (IMPORTANT)
genai.configure(api_key="AIzaSyBvLY0kXVEVKFBs0PVJQDUYVdphfj2956A")

UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


# 🔥 AUTO MODEL FALLBACK (NO ERROR EVER)
def get_model():
    models = ["gemini-2.0-flash", "gemini-2.0-pro", "gemini-1.5-pro"]

    for m in models:
        try:
            print(f"Trying model: {m}")
            return genai.GenerativeModel(
                model_name=m,
                generation_config={
                    "response_mime_type": "application/json",
                    "temperature": 0.1
                }
            )
        except Exception as e:
            print(f"Failed: {m}", e)
            continue

    raise Exception("No working model found")


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({"error": "No file part"}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "No selected file"}), 400

    file_path = os.path.join(UPLOAD_FOLDER, file.filename)
    file.save(file_path)

    try:
        model = get_model()

        uploaded_file = genai.upload_file(path=file_path)

        # 🔥 STRONG PROMPT (FULL DATA)
        prompt = """
        Extract COMPLETE invoice details.

        Return STRICT JSON:

        {
          "Vendor_Name": "",
          "Vendor_GST": "",
          "Buyer_Name": "",
          "Buyer_GST": "",
          "Invoice_Number": "",
          "Invoice_Date": "",
          "IRN_Number": "",
          "ACK_Date": "",
          "Total_Amount": "",
          "CGST": "",
          "SGST": "",
          "IGST": "",
          "Product_Name": "",
          "Quantity": "",
          "Rate": "",
          "HSN_Code": "",
          "Transport_Mode": "",
          "Vehicle_Number": "",
          "Place_Of_Supply": ""
        }

        Rules:
        - Extract all visible data
        - If missing → ""
        - No explanation
        """

        response = model.generate_content([uploaded_file, prompt])

        clean_text = response.text.strip().replace('```json', '').replace('```', '')

        print("RAW RESPONSE:", clean_text)

        # ✅ SAFE JSON PARSE
        try:
            data = json.loads(clean_text)
        except:
            data = {"Raw_Output": clean_text}

        return jsonify({"success": True, "data": data})

    except Exception as e:
        print("ERROR:", str(e))
        return jsonify({"error": str(e)}), 500


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)