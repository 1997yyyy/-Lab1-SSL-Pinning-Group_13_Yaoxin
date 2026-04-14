import requests
import tkinter as tk
from tkinter import ttk, messagebox
import json
import matplotlib
matplotlib.use("TkAgg")
import matplotlib.pyplot as plt
from PIL import Image, ImageTk
# 🔽 client.py 顶部必须是这样：
import os
BASE_DIR_CLIENT = os.path.dirname(os.path.abspath(__file__))
TRUSTED_CERT = os.path.join(BASE_DIR_CLIENT, "certs", "cert_A.pem")
API_URL = "https://127.0.0.1:8443/stocks-data.json"  # ⚠️ 必须是 /stocks-data.json，不是 / 或 /data

class SSLPinningApp:
    def __init__(self, root):
        self.root = root
        self.root.title("SSL Pinning 客户端演示")
        self.root.geometry("600x500")

        self.status_lbl = ttk.Label(root, text="状态: 就绪", font=("Arial", 12), foreground="blue")
        self.status_lbl.pack(pady=10)

        self.fetch_btn = ttk.Button(root, text="📥 请求数据 (含SSL验证)", command=self.fetch_data)
        self.fetch_btn.pack(pady=5)

        self.text_area = tk.Text(root, height=10, wrap=tk.WORD, font=("Consolas", 10))
        self.text_area.pack(padx=10, pady=5, fill=tk.BOTH, expand=True)

        self.chart_btn = ttk.Button(root, text="📊 显示可视化图表", state=tk.DISABLED, command=self.show_chart)
        self.chart_btn.pack(pady=5)
        self.chart_lbl = ttk.Label(root, text="")
        self.chart_lbl.pack(pady=5)
        self.current_data = None

    def fetch_data(self):
        self.status_lbl.config(text="状态: 正在验证证书并连接...", foreground="orange")
        self.root.update()
        try:
            res = requests.get(API_URL, verify=TRUSTED_CERT, timeout=5)
            res.raise_for_status()
            self.current_data = res.json()
            
            self.text_area.delete(1.0, tk.END)
            self.text_area.insert(tk.END, json.dumps(self.current_data, indent=2, ensure_ascii=False))
            self.status_lbl.config(text="✅ 证书验证通过，数据已加载", foreground="green")
            self.chart_btn.config(state=tk.NORMAL)
            
        except requests.exceptions.SSLError as e:
            error_msg = "🛑 SSL Pinning 验证失败！\n服务器证书与内置证书不匹配，连接已主动终止。"
            self.status_lbl.config(text="⛔ 证书验证失败", foreground="red")
            self.text_area.delete(1.0, tk.END)
            self.text_area.insert(tk.END, f"❌ 安全拦截已生效\n\n技术详情:\n{str(e)}")
            self.chart_btn.config(state=tk.DISABLED)
            messagebox.showerror("安全拦截", error_msg)
            
        except Exception as e:
            self.status_lbl.config(text="❌ 网络或服务器错误", foreground="red")
            self.text_area.delete(1.0, tk.END)
            self.text_area.insert(tk.END, f"其他异常: {e}")

    def show_chart(self):
        if not self.current_data or "rates" not in self.current_data:
            return
        rates = self.current_data["rates"]
        currencies, values = zip(*rates.items())
        
        fig, ax = plt.subplots(figsize=(5, 3))
        ax.bar(currencies, values, color=["#4CAF50", "#2196F3", "#FF9800", "#F44336", "#9C27B0"])
        ax.set_title("1 USD = ? (Real-time)")
        ax.set_ylabel("汇率")
        plt.tight_layout()
        
        img_path = "temp_chart.png"
        fig.savefig(img_path, dpi=100)
        plt.close()
        
        img = Image.open(img_path)
        img = img.resize((400, 240), Image.Resampling.LANCZOS)
        tk_img = ImageTk.PhotoImage(img)
        self.chart_lbl.config(image=tk_img)
        self.chart_lbl.image = tk_img

if __name__ == "__main__":
    root = tk.Tk()
    app = SSLPinningApp(root)
    root.mainloop()