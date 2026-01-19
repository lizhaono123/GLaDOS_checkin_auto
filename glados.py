import requests
import json
import os
import sys

# -------------------------------------------------------------------------------------------
# github workflows
# -------------------------------------------------------------------------------------------
if __name__ == '__main__':
    # pushplus秘钥 申请地址 http://www.pushplus.plus
    sckey = os.environ.get("PUSHPLUS_TOKEN", "")
    # 推送内容
    sendContent = ''
    
    # 1. 获取 Cookie
    # 注意：新的 curl 命令中不再需要 authorization 字段，只依赖 cookie
    cookies = os.environ.get("GLADOS_COOKIE", []).split("&")
    
    if not cookies or cookies[0] == "":
        print('未获取到 GLADOS_COOKIE 变量')
        sys.exit(1)

    # 2. 定义新的域名和接口
    # 域名从 rocks 变更为 cloud
    base_url = "https://glados.cloud"
    url = f"{base_url}/api/user/checkin"
    url2 = f"{base_url}/api/user/status"
    referer = f"{base_url}/console/checkin"
    origin = base_url
    
    # 3. 更新 User-Agent 和 Payload
    useragent = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Safari/537.36"
    # payload 中的 token 也发生了变化
    payload = {'token': 'glados.cloud'}

    # 标记整体状态，默认为成功
    all_success = True

    for index, cookie in enumerate(cookies):
        headers = {
            'cookie': cookie,
            'referer': referer,
            'origin': origin,
            'user-agent': useragent,
            'content-type': 'application/json;charset=UTF-8',
            # 新的 curl 中去掉了 authorization 字段，这里不再添加
        }

        try:
            # 执行签到
            checkin = requests.post(url, headers=headers, data=json.dumps(payload))
            # 获取状态
            state = requests.get(url2, headers=headers)
            
            res = state.json()
            checkin_res = checkin.json()

            if res.get('code') == 0:
                # 成功获取数据
                time_str = str(res['data']['leftDays']).split('.')[0]
                email = res['data']['email']
                mess = checkin_res.get('message', '无返回消息')
                
                log_info = f"{email} ---- 结果: {mess} ---- 剩余({time_str})天"
                print(log_info)
                sendContent += log_info + '\n'
            else:
                # 业务逻辑失败（如 Cookie 过期）
                error_msg = res.get('message', '未知错误')
                print(f"账号{index+1} 失败 (Code: {res.get('code')}): {error_msg}")
                sendContent += f"账号{index+1}: 签到失败! ({error_msg})\n"
                all_success = False
        
        except Exception as e:
            # 脚本运行异常
            print(f"账号{index+1} 脚本异常: {e}")
            sendContent += f"账号{index+1} 异常: {e}\n"
            all_success = False

    # 推送通知
    if sckey != "" and sendContent:
        try:
            requests.get('http://www.pushplus.plus/send?token=' + sckey + '&title=GLaDOS签到结果&content=' + sendContent)
        except Exception as e:
            print(f"推送失败: {e}")

    # 如果有任何失败，强制退出并报错，使 Action 变红
    if not all_success:
        print("检测到签到失败，标记 Action 为 Failed。")
        sys.exit(1)
