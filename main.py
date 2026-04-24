from fastapi import FastAPI, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
import pandas as pd
from rapidfuzz import process
from datetime import date

app = FastAPI()

# allow frontend connection
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# load dataset
df = pd.read_csv("nutrition.csv")

# streak storage (temporary demo memory)
user_data = {
    "daily_goal": 2000,
    "today_calories": 0,
    "last_logged_date": None,
    "streak": 0
}


def find_food(food_name):

    food_name = food_name.lower().strip()

    df["final_food_name"] = df["final_food_name"].astype(str).str.lower()

    match, score, _ = process.extractOne(
        food_name,
        df["final_food_name"]
    )

    if score < 50:
        raise Exception(f"No match found for {food_name}")

    return df[df["final_food_name"] == match].iloc[0]


@app.get("/")
def home():
    return {"message": "EatByCalorie backend working"}


@app.post("/analyze-meal")
async def analyze_meal(
    food: str = Form(...),
    file: UploadFile = File(None)
):

    predicted_food = food.lower()

    row = find_food(predicted_food)

    calories = float(row["Calories (kcal)"])

    today = str(date.today())

    if user_data["last_logged_date"] != today:
        user_data["streak"] += 1
        user_data["today_calories"] = 0

    user_data["last_logged_date"] = today
    user_data["today_calories"] += calories

    return {
        "food": predicted_food,
        "calories": calories,
        "protein": row["Protein (g)"],
        "carbs": row["Carbohydrates (g)"],
        "fat": row["Fats (g)"],
        "streak": user_data["streak"],
        "goal": user_data["daily_goal"],
        "today_total": user_data["today_calories"]
    }


@app.post("/set-goal/{goal}")
def set_goal(goal: int):
    user_data["daily_goal"] = goal
    return {"message": "Goal updated"}

handler = app