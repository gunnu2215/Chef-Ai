import re
from flask import Flask, render_template, request
from transformers import pipeline

app = Flask(__name__)

# Use recipe generation model
generator = pipeline("text2text-generation", model="flax-community/t5-recipe-generation")

@app.route("/", methods=["GET", "POST"])
def index():
    recipe_data = None
    if request.method == "POST":
        ingredients = request.form["ingredients"]
        prompt = f"ingredients: {ingredients} recipe:"
        output = generator(prompt, max_length=250, num_return_sequences=1)
        text = output[0]['generated_text']

        # ✅ Default structure
        recipe_data = {
            "title": "Generated Recipe",
            "ingredients": [],
            "method": []
        }

        # ✅ Split into ingredients & directions
        parts = re.split(r"directions?:", text, flags=re.IGNORECASE)
        if len(parts) == 2:
            ingredients_part, method_part = parts

            # ---- Extract ingredients (split by commas, newlines, or "1 cup"/"1 tbsp" patterns)
            recipe_data["ingredients"] = re.split(r",|\n|(?=\d)", ingredients_part)
            recipe_data["ingredients"] = [i.strip() for i in recipe_data["ingredients"] if i.strip()]

            # ---- Extract method (split by numbers like 1. 2. 3.)
            steps = re.split(r"\s*\d+\.\s*", method_part.strip())
            recipe_data["method"] = [s.strip() for s in steps if s]
        else:
            recipe_data["method"] = [text]  # fallback if no "directions"

    return render_template("index.html", recipe=recipe_data)


if __name__ == "__main__":
    app.run(debug=True)
