from flask import Flask, request, jsonify
from flask_cors import CORS
import requests
import base64
import json
import os

app = Flask(__name__)
CORS(app)

ZHIPU_API_KEY = os.environ.get("ZHIPU_API_KEY", "")

@app.route('/identify', methods=['POST'])
def identify():
    data = request.get_json()
    image_data_url = data['image']
    
    # 提取 base64 数据（去掉 data:image/...;base64, 前缀）
    if ',' in image_data_url:
        image_data_url = image_data_url.split(',', 1)[1]
    
    # 智谱 AI 的视觉模型 API 地址
    url = "https://open.bigmodel.cn/api/paas/v4/chat/completions"
    
    headers = {
        "Authorization": f"Bearer {ZHIPU_API_KEY}",
        "Content-Type": "application/json"
    }
    
    # GLM-4V 的请求体
    payload = {
        "model": "glm-4v",
        "messages": [
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": "这张图片里是什么植物或动物？请用一句儿童化的语言介绍它，30字以内。"
                    },
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:image/jpeg;base64,{image_data_url}"
                        }
                    }
                ]
            }
        ],
        "max_tokens": 150
    }
    
    try:
        response = requests.post(url, headers=headers, json=payload)
        response.raise_for_status()
        result = response.json()
        answer = result["choices"][0]["message"]["content"]
        return jsonify({"success": True, "result": answer})
    except Exception as e:
        print("错误：", e)
        return jsonify({"success": False, "error": str(e)}), 500