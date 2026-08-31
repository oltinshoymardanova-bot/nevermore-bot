import os
import json
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

# Tokenni GitHub kodiga yozmang.
TOKEN = os.environ["BOT_TOKEN"]

# O'Z TELEGRAM ID INGIZNI YOZING
ADMIN_ID = 123456789

DATA_FILE = "students.json"

# Keyinchalik guruhlarni ochganingizda shu joyga linklarni qo'yasiz.
GROUP_LINKS = {
    "Sirens": "",
    "Vampires": "",
    "Werewolves": ""
}

FACULTIES = [
    ("👨🏻‍🎤", "Sirens"),
    ("🧛🏻", "Vampires"),
    ("👨🏻‍💼", "Werewolves")
]


def load_data():
    if not os.path.exists(DATA_FILE):
        return {"students": {}, "next_id": 1}

    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    data = load_data()
    user_id = str(user.id)

    # Eski o'quvchi
    if user_id in data["students"]:
        student = data["students"][user_id]
        faculty_name = student["faculty_name"]
        link = GROUP_LINKS.get(faculty_name, "")

        message = (
            f"🖤 Welcome back to Nevermore Academy!\n\n"
            f"👤 Student: {user.first_name}\n"
            f"🪪 Student ID: {student['id']}\n"
            f"🏛️ Faculty: {student['faculty']}\n"
        )

        if link:
            message += f"\n🔗 Your Faculty Group:\n{link}"
        else:
            message += "\n🔗 Faculty Group: Coming soon..."

        await update.message.reply_text(message)
        return

    # Yangi o'quvchi
    number = data["next_id"]
    student_id = f"NM-{number:03d}"

    emoji, faculty_name = FACULTIES[(number - 1) % len(FACULTIES)]

    data["students"][user_id] = {
        "id": student_id,
        "name": user.first_name,
        "username": user.username or "",
        "faculty": f"{emoji} {faculty_name}",
        "faculty_name": faculty_name
    }

    data["next_id"] += 1
    save_data(data)

    link = GROUP_LINKS.get(faculty_name, "")

    message = (
        f"🖤 WELCOME TO NEVERMORE ACADEMY!\n\n"
        f"👤 Student: {user.first_name}\n"
        f"🪪 Student ID: {student_id}\n"
        f"🏛️ Faculty: {emoji} {faculty_name}\n"
    )

    if link:
        message += f"\n🔗 Your Faculty Group:\n{link}"
    else:
        message += "\n🔗 Faculty Group: Coming soon..."

    message += "\n\nYour journey at Nevermore Academy begins now. 🖤"

    await update.message.reply_text(message)


async def students(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Faqat admin ko'radi
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text(
            "⛔ You don't have permission to use this command."
        )
        return

    data = load_data()

    if not data["students"]:
        await update.message.reply_text("📚 No students yet.")
        return

    text = "🏛️ NEVERMORE ACADEMY — STUDENTS\n\n"

    for student in data["students"].values():
        text += (
            f"🪪 {student['id']}\n"
            f"👤 {student['name']}\n"
            f"🏛️ {student['faculty']}\n"
            f"────────────────\n"
        )

    await update.message.reply_text(text)


def main():
    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("students", students))

    print("🖤 Nevermore Academy bot is running...")

    app.run_polling()


if __name__ == "__main__":
    main()
