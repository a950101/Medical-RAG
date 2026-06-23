
import os
from flask import Flask, request, abort
from linebot import LineBotApi, WebhookHandler
from linebot.exceptions import InvalidSignatureError
from linebot.models import MessageEvent, TextMessage, TextSendMessage

# 匯入剛剛寫的 RAG 引擎
from rag_engine import MedicalRAGEngine

app = Flask(__name__)

# 初始化 LINE Bot 配置
line_bot_api = LineBotApi(os.getenv('LINE_CHANNEL_ACCESS_TOKEN'))
handler = WebhookHandler(os.getenv('LINE_CHANNEL_SECRET'))
rag_engine = MedicalRAGEngine()

@app.route("/callback", methods=['POST'])
def callback():
    # 獲取 LINE 伺服器傳來的 X-Line-Signature 驗證標頭
    signature = request.headers['X-Line-Signature']
    body = request.get_data(as_text=True)

    try:
        handler.handle(body, signature)
    except InvalidSignatureError:
        abort(400)
    return 'OK'

# 處理文字訊息的邏輯
@handler.add(MessageEvent, message=TextMessage)
def handle_message(event):
    user_text = event.message.text
    
    # 呼叫 RAG 系統取得結合醫療知識庫的回答
    ai_response = rag_engine.query(user_text)
    
    # 將結果回傳給 LINE 使用者
    line_bot_api.reply_message(
        event.reply_token,
        TextSendMessage(text=ai_response)
    )

if __name__ == "__main__":
    app.run(port=5000)
