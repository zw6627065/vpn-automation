# VPN 自动化 (macOS)

这是一个在 macOS 上使用语音触发，通过 Clash(Clash Verge) 本地 API 切换代理并打开浏览器搜索的自动化示例工程。

功能简述：
- 通过麦克风语音识别（在线 Google 音频识别）识别命令
- 对 nodes 列表里的候选节点做延迟测试，选取最小延迟节点
- 调用 Clash 本地 API 切换指定代理组到选中的节点
- 支持语音触发“搜索 <关键词>”，在默认浏览器中打开搜索结果

安全说明：
- 请勿将明文凭据（如 API token）提交到公开仓库。建议把敏感配置写入本地不被跟踪的文件（scripts/nodes.json 及 scripts/config.json 会在 .gitignore 中被忽略）。

目录结构：
- scripts/voice_vpn_search.py    主脚本
- scripts/config.example.json   Clash API 配置示例（请复制并修改为 scripts/config.json）
- scripts/nodes.example.json    节点示例（请复制并修改为 scripts/nodes.json）
- launchd/com.zw6627065.voicevpn.plist  launchd 示例
- requirements.txt
- .gitignore

快速安装（示例）
1. 安装 Homebrew（若尚未安装）：
   /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

2. 安装 PortAudio（用于 pyaudio）与 Python3 环境：
   brew install portaudio python

3. 克隆仓库并进入目录（或直接用该仓库）：
   git clone https://github.com/zw6627065/vpn-automation.git
   cd vpn-automation

4. 安装 Python 依赖：
   python3 -m pip install -r requirements.txt

5. 准备配置：
   cp scripts/config.example.json scripts/config.json
   cp scripts/nodes.example.json scripts/nodes.json
   编辑 scripts/config.json 填写 Clash 本地 API 地址、group 名称和（可选）token；编辑 scripts/nodes.json 填入代理在 Clash 中的名称以及用于测速的 host

6. 赋予麦克风权限：
   首次运行脚本时，macOS 会弹出麦克风权限请求，请允许。

7. 手动运行脚本测试：
   python3 scripts/voice_vpn_search.py

8. 可选：启用 launchd（设置完 plist 中脚本路径后）
   cp launchd/com.zw6627065.voicevpn.plist ~/Library/LaunchAgents/
   launchctl load ~/Library/LaunchAgents/com.zw6627065.voicevpn.plist

如果需要免密码调用特定系统命令，请使用 visudo 添加限定规则。谨慎操作，避免过度授权。

更多细节和配置请参见下方文件说明与示例。
