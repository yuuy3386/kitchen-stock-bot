from datetime import datetime
import re

from fastapi import FastAPI, Request
from linebot import LineBotApi, WebhookHandler
from linebot.models import MessageEvent, TextMessage, TextSendMessage
import gspread
from oauth2client.service_account import ServiceAccountCredentials

# LINE設定
LINE_CHANNEL_ACCESS_TOKEN = "sYkeMzauQN6Umm7slRNqLqY3VBHFPcLRgGIom0ITCwPqIAWEshzGG9CKEF7H8eQ3CCbZH7SyDeHOrqb3qRzIIXkUa3EBwL86qvoUTsHVfXH4RJFH95ZWBrek4MPaY6qIQfVhj069+IregGcbXzM4TQdB04t89/1O/w1cDnyilFU="
LINE_CHANNEL_SECRET = "ac68f17676aa4aae2da3e68880b29ede"

line_bot_api = LineBotApi(LINE_CHANNEL_ACCESS_TOKEN)
handler = WebhookHandler(LINE_CHANNEL_SECRET)

# Sheets設定
scope = [
    "https://spreadsheets.google.com/feeds",
    "https://www.googleapis.com/auth/drive",
]

creds = ServiceAccountCredentials.from_json_keyfile_name(
    "kitchen-stock-tool-fa463b869719.json", scope
)
client = gspread.authorize(creds)
sheet = client.open("ストックフロー").sheet1

app = FastAPI()


@app.get("/")
async def health_check():
    return {"status": "ok"}


@app.post("/callback")
async def callback(request: Request):
    body = await request.body()
    signature = request.headers["X-Line-Signature"]
    handler.handle(body.decode("utf-8"), signature)
    return "OK"


@handler.add(MessageEvent, message=TextMessage)
def handle_message(event):
    text = event.message.text.strip()

    try:
        text = text.replace("　", " ")
        match = re.match(r"(.+?)\s*(\d+)$", text)
        if not match:
            raise ValueError("フォーマット不一致")

        item = match.group(1).strip()
        amount = int(match.group(2))
        today = datetime.now().strftime("%Y/%m/%d")
        sheet.append_row([today, "売上", item, amount])
        msg = f"{item} {amount}円 記録しました"
    except Exception as e:
        print("エラー内容:", e)
        msg = "例：ビーフ100 または ビーフ 100"

    line_bot_api.reply_message(
        event.reply_token,
        TextSendMessage(text=msg),
    )