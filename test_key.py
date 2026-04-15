import google.generativeai as genai

# Replace with your key
genai.configure(api_key="AIzaSyBvLY0kXVEVKFBs0PVJQDUYVdphfj2956A")

try:
    model = genai.GenerativeModel('gemini-1.5-flash')
    response = model.generate_content("Hello, are you working?")
    print("SUCCESS! AI Response:", response.text)
except Exception as e:
    print("FAILED! Error details:", e)
    
    
    