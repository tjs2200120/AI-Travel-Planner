import dashscope
from dashscope import Generation

def verify_qwen_api(api_key: str) -> None:
    """
    验证通义千问 API 调用是否正常
    :param api_key: 你的通义千问 API Key
    """
    # 配置 API Key
    dashscope.api_key = api_key

    # 测试用的对话请求（简单提问，避免大量 Token 消耗）
    messages = [
        {'role': 'user', 'content': '请给出一个行程规划，去南京游玩5天，包括具体的线路'}
    ]

    try:
        print("正在调用通义千问 API...")
        # 调用通义千问 3.5 模型（免费配额支持，消耗少）
        response = Generation.call(
            model='qwen-turbo',  # 模型名称（qwen-turbo=通义千问3.5，免费配额可用）
            messages=messages,
            result_format='message',  # 响应格式为消息类型
            stream=False,  # 非流式输出（同步返回结果）
            temperature=0.0,  # 温度为0，确保回复稳定
        )

        # 解析响应结果
        if response.status_code == 200 and response.output.choices:
            reply = response.output.choices[0].message.content
            print(f"\n✅ API 调用成功！")
            print(f"模型回复：{reply}")
        else:
            print(f"\n❌ API 调用失败，响应信息：{response}")

    except Exception as e:
        # 捕获常见错误并提示解决方案
        error_msg = str(e)
        print(f"\n❌ API 调用异常：{error_msg}")
        
        # 常见错误排查指引
        if "InvalidApiKey" in error_msg:
            print("👉 原因：API Key 无效或格式错误，请检查密钥是否正确复制（不含空格/特殊字符）")
        elif "QuotaExhausted" in error_msg:
            print("👉 原因：免费配额已用尽或资源包过期，请前往阿里云控制台购买资源包")
        elif "AccessDenied" in error_msg:
            print("👉 原因：API Key 无调用权限，请检查账号是否开通通义千问服务")
        elif "ConnectionError" in error_msg:
            print("👉 原因：网络连接失败，请检查网络是否通畅，或配置代理（参考之前的 GitHub 代理配置）")
        elif "ModelNotFound" in error_msg:
            print("👉 原因：模型名称错误，推荐使用 'qwen-turbo'（通义千问3.5）")

if __name__ == "__main__":
    # 替换为你的通义千问 API Key（从阿里云百炼控制台获取）
    YOUR_API_KEY = "sk-39d5411189d0478bb591a3658437c95d"  # 这里替换成你的 API Key
    verify_qwen_api(YOUR_API_KEY)