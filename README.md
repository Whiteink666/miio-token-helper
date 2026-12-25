# MiIO Token Helper

获取米家（Xiaomi / Mi Home）设备本地 Token、IP、MAC、DID 等信息的轻量工具，并可直接配合 [python-miio](https://github.com/rytilahti/python-miio) 的 `miiocli` 做局域网控制。

## 背景

`python-miio` 的 `miiocli cloud` 依赖 [micloud 0.6](https://github.com/squachen/micloud) 做纯密码登录。小米自 2025 年 6 月起对 `pass/serviceLoginAuth2` 密码流加入了图形验证码（CAPTCHA）与邮箱/短信二次验证，导致即使密码正确也会报 `Login failed` / `Access denied`。

本仓库提供两条路径：

| 入口 | 认证方式 | 说明 |
| --- | --- | --- |
| `get_miio_tokens_qr.bat`（推荐） | 米家 App 扫码 / 密码 + CAPTCHA + 2FA | 首次运行自动安装依赖并下载上游 [Xiaomi-cloud-tokens-extractor](https://github.com/PiotrMachowski/Xiaomi-cloud-tokens-extractor)（MIT）官方发布包，导出 JSON / CSV |
| `get_miio_tokens.bat` | `python-miio` 的 `CloudInterface` | 保留官方库方案，供未触发风控的账号使用 |

## 快速开始（Windows）

1. 确保已安装 Python 3.9+（安装时勾选 `Add Python to PATH`）
2. 双击 `get_miio_tokens_qr.bat`
3. 登录方式选择：
   - `q` — 米家 App 扫码（推荐）。若二维码提示过期，先在 PC 浏览器登录 `https://account.xiaomi.com/`，再打开终端打印的 `Alternatively you can visit the following URL:` 长链接并确认登录
   - `p` — 账号密码，按提示输入图形验证码及 2FA 邮件验证码
4. 服务器区域输入 `cn`（中国大陆），或留空遍历 `cn / de / us / ru / tw / sg / in / i2`
5. 完成后自动生成：
   - `miio_devices.json` — 完整字段（含云端原始数据、BLE Key）
   - `miio_tokens.csv` — Excel 可直接打开的精简表

也可通过环境变量 `MIIO_PYTHON` 指定要使用的 Python 解释器：

```bat
set MIIO_PYTHON=C:\path\to\python.exe
get_miio_tokens_qr.bat
```

## 使用 Token 控制设备

拿到 Token 后即可用 `python-miio` 本地直连（无需云端）：

```bash
miiocli device --ip <DEVICE_IP> --token <TOKEN> info
```

若使用 PyPI 的 `python-miio 0.5.12` 在 Windows 上因 `netifaces` 编译失败，可安装主干版本（该依赖已改为可选）：

```bash
pip install "git+https://github.com/rytilahti/python-miio.git"
```

## 文件说明

| 文件 | 作用 |
| --- | --- |
| `run.py` | 一键入口：自动安装依赖、下载上游 extractor、执行提取并转换结果 |
| `convert_extractor_output.py` | 将上游输出整理为统一的 JSON / CSV |
| `get_miio_tokens_qr.bat` | Windows 双击入口（扫码 / 验证码） |
| `get_miio_tokens.py` | 基于 `python-miio` `CloudInterface` 的备选实现 |
| `get_miio_tokens.bat` | Windows 双击入口（`python-miio` 方案） |
| `requirements.txt` | 轻量运行依赖 |

`vendor/` 与所有 `miio_*.json` / `miio_tokens.csv` 均已被 `.gitignore` 忽略，不会提交任何账号凭据或设备数据。

## 常见问题

- **二维码过期 / `70036`**：先在浏览器登录 `account.xiaomi.com` 再打开工具给出的登录 URL；若仍失败，可能是 IP 风控，换网络或代理重试。
- **2FA 邮件收不到**：检查垃圾箱；不同区域每天约有 3–5 次验证请求上限。
- **密码登录仍失败**：改用扫码 `q`。
- **找不到设备**：确认设备和米家 App 选择的服务器区域一致（国内通常为 `cn`）。

## 安全与免责声明

- 上游工具与本项目仅连接小米官方域名（`account.xiaomi.com` 与 `{region}.api.io.mi.com`），不经过第三方代理；密码经 MD5 哈希后通过 TLS 提交。
- **Token 等同于设备钥匙**，请勿公开分享、不要提交到 Git 仓库或发到群聊；本项目不保存账号密码。
- 本工具仅用于读取你自己合法拥有的设备信息，请遵守当地法律法规与厂商服务条款。

## 致谢

- [rytilahti/python-miio](https://github.com/rytilahti/python-miio) — miIO / MIoT 协议库
- [PiotrMachowski/Xiaomi-cloud-tokens-extractor](https://github.com/PiotrMachowski/Xiaomi-cloud-tokens-extractor) — 支持 CAPTCHA / 2FA / QR 的云端 token 提取（MIT）
