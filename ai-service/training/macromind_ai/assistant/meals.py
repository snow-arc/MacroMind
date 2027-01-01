from macromind_ai.assistant.arabic import forms

MEAL = {
    "breakfast": ("فطور فطوري فطورنا افطر افطرت فطرت فطرنا بفطر نفطر "
                  "ترويقه الصبح صباحا breakfast"),
    "lunch": ("غدا غداي غدانا غداء اتغدي نتغدي بتغدي تغديت تغدينا الظهر "
              "lunch"),
    "dinner": ("عشا عشاي عشانا عشاء اتعشي نتعشي بتعشي تعشيت تعشينا بالليل "
               "المسا العشا dinner"),
    "snack": "سناك تسليه نقرشه العصر سحور السحور snack"}
WORDS = {w: meal for meal, words in MEAL.items() for w in words.split()}


def read_meals(items):
    found = []
    for place, word in enumerate(items):
        meal = next((WORDS[f] for f in forms(word) if f in WORDS), None)
        if items[place:place + 2] == ["وجبه", "خفيفه"]:
            meal = "snack"
        if meal:
            found.append({"meal": meal, "place": place})
    return found
