# server.py
import sys
import uvicorn
from fastapi import FastAPI
from fastapi.responses import JSONResponse
import requests
import datetime

app = FastAPI()

#  加分项：获取真实汇率数据（无需API Key）
def fetch_real_data():
    try:
        # 免费公开API，返回主流货币兑USD汇率
        res = requests.get("https://api.exchangerate-api.com/v4/latest/USD", timeout=5)
        res.raise_for_status()
        data = res.json()
        # 只保留5个常用货币，方便展示
        return {
            "timestamp": datetime.datetime.now().isoformat(),
            "rates": {k: data["rates"][k] for k in ["EUR", "GBP", "JPY", "CNY", "KRW"]}
        }
    except Exception:
        return {"timestamp": "error", "rates": {"EUR": 0, "GBP": 0, "JPY": 0, "CNY": 0, "KRW": 0}}

@app.get("/stocks-data.json")
def get_data():
    return JSONResponse(content=fetch_real_data())

if __name__ == "__main__":
    import os, sys
    
    cert_type = sys.argv[1] if len(sys.argv) > 1 else "A"
    if cert_type not in ["A", "B"]:
        print("❌ 参数错误，请使用: python server.py A 或 python server.py B")
        sys.exit(1)

    # 🌟 自动定位到 server.py 所在目录，无论你在哪运行都不会报路径错
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    ssl_config = {
        "A": (os.path.join(BASE_DIR, "certs", "cert_A.pem"), os.path.join(BASE_DIR, "certs", "key_A.pem")),
        "B": (os.path.join(BASE_DIR, "certs", "cert_B.pem"), os.path.join(BASE_DIR, "certs", "key_B.pem"))
    }
    
    crt, key = ssl_config[cert_type]
    print(f"🚀 服务端启动中... 使用证书: {cert_type}")
    # 🔽 替换 server.py 底部的 uvicorn.run 参数
uvicorn.run(app, host="127.0.0.1", port=8443, ssl_keyfile=key, ssl_certfile=crt)