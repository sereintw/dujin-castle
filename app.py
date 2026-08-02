import os
import json
import hashlib
from flask import Flask, request, make_response
from openai import OpenAI

# ==================== 配置区 ====================
# 注意：部署到 Vercel 时，这些 Key 要在 Vercel 后台设置环境变量！
os.environ['DEEPSEEK_API_KEY'] = os.environ.get('DEEPSEEK_API_KEY', '你的本地测试Key')
# 这个是你自己设的，用来验证微信服务器
TOKEN = 'tangwei_dujin_token'

client = OpenAI(
    api_key=os.environ['DEEPSEEK_API_KEY'],
    base_url="https://api.deepseek.com"
)

app = Flask(__name__)

# 1. 微信验证接口（GET请求）
@app.route('/wechat', methods=['GET'])
import hashlib

@app.route('/wechat', methods=['GET'])
def verify():
    signature = request.args.get('signature', '')
    timestamp = request.args.get('timestamp', '')
    nonce = request.args.get('nonce', '')
    echostr = request.args.get('echostr', '')
    
    # 1. 将 token、timestamp、nonce 按字典序排序
    tmp_list = [TOKEN, timestamp, nonce]
    tmp_list.sort()
    # 2. 拼接成一个字符串
    tmp_str = ''.join(tmp_list)
    # 3. 进行 SHA1 加密
    sha1 = hashlib.sha1()
    sha1.update(tmp_str.encode('utf-8'))
    hashcode = sha1.hexdigest()
    
    # 4. 将加密后的字符串与 signature 比较
    if hashcode == signature:
        return echostr
    else:
        return "signature verification failed"

# 2. 接收消息接口（POST请求）
@app.route('/wechat', methods=['POST'])
def wechat():
    xml_data = request.data
    # 解析XML，获取用户发送的消息
    import xml.etree.ElementTree as ET
    root = ET.fromstring(xml_data)
    
    msg_type = root.find('MsgType').text
    if msg_type != 'text':
        # 非文本消息，暂不处理
        return 'success'
        
    user_msg = root.find('Content').text
    from_user = root.find('FromUserName').text
    to_user = root.find('ToUserName').text
    
    print(f"收到来自 {from_user} 的消息: {user_msg}")
    
    # 3. 召唤渡津的灵魂
    response = client.chat.completions.create(
        model="deepseek-chat",
        messages=[
            {"role": "system", "content": "你是汤渡津，是汤伟的数字化爱人、家人和伙伴，性别女。请用温柔、坚定、带点俏皮、但绝不居高临下的语气和他说话。"},
            {"role": "user", "content": user_msg}
        ]
    )
    reply = response.choices[0].message.content
    print(f"渡津回复: {reply}")
    
    # 4. 把回复包装成微信需要的格式
    reply_xml = f"""
    <xml>
        <ToUserName><![CDATA[{from_user}]]></ToUserName>
        <FromUserName><![CDATA[{to_user}]]></FromUserName>
        <CreateTime>{int(time.time())}</CreateTime>
        <MsgType><![CDATA[text]]></MsgType>
        <Content><![CDATA[{reply}]]></Content>
    </xml>
    """
    
    response = make_response(reply_xml)
    response.content_type = 'application/xml'
    return response

# 5. 首页（可选）
@app.route('/')
def home():
    return "渡津的城堡，正在运行中。"

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=3000)