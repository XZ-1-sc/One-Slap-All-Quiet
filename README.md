# 一鞋定音 · One Slap, All Quiet

宿舍的闹钟会逃跑。它可能从床底、书桌下或纸箱旁探出头，留给你挥拖鞋的时间一天比一天短。赶在室友醒来前拍停 11 只闹钟，守住周一到周五的五个清晨。

## 桌面版

安装带 Tkinter 的 Python 3。项目在 Windows 上用 Python 3.10 和 Tk 8.6 验证过，无需安装第三方 Python 包。背景音乐和音效支持 Windows，其他系统可以静音游玩。

```sh
git clone https://github.com/XZ-1-sc/One-Slap-All-Quiet.git
cd One-Slap-All-Quiet
python game.py
```

## 网页版

在项目根目录运行以下命令，然后用浏览器打开 `http://localhost:8000/`。点击「开始挑战」后播放音乐。手机上可以直接点画面里的藏身处，或点下方的三个按钮。

```sh
python -m http.server 8000 --bind 127.0.0.1 --directory docs
```

### 发布到 GitHub Pages

1. 将包含 `docs/` 的提交推送到 `main`。
2. 在 GitHub 仓库进入 **Settings → Pages**。将 **Source** 设为 **Deploy from a branch**，选择 **main** 和 **/docs**，点击 **Save**。
3. 部署完成后，在同一页点击 **Visit site**，把打开的网址发给其他玩家。

## 玩法

1. 留意三个藏身处的动静。等闹钟露出金色表盘，再拍对应位置。看到袜子就继续等。
2. 拍空增加 24 点惊醒值，漏拍增加 17 点。每天过关时惊醒值降低 8 点，达到 100 点则整局失败。
3. 周一到周五分别需要拍停 1、2、2、3、3 只闹钟。出手越快，单次命中的分数越高。

| 操作 | 按键或鼠标 |
| --- | --- |
| 拍指定位置 | 点击藏身处，或按 `1`、`2`、`3` |
| 先选位置再拍击 | 用 `←`、`→` 选位置，然后按空格 |
| 开始、继续或重玩 | 按 `Enter`，或点击界面按钮 |
| 暂停或恢复 | 按 `Esc` |
| 静音或开启声音 | 按 `M` |

## 项目文件

| 文件 | 用途 |
| --- | --- |
| [game.py](game.py) | 游戏入口、界面与键鼠输入 |
| [dorm_rules.py](dorm_rules.py) | 五日进度、计时、得分与胜负判定 |
| [dorm_art.py](dorm_art.py) | 像素宿舍、闹钟和动画绘制 |
| [dorm_audio.py](dorm_audio.py) | 背景音乐与音效的合成和播放 |
| [docs/index.html](docs/index.html) | 网页游戏入口 |
| [docs/game.js](docs/game.js) | 网页界面、键鼠和触控操作 |
| [docs/rules.js](docs/rules.js) | 网页版的游戏规则 |
| [docs/assets](docs/assets) | 从 Python 原版导出的像素画面和音频 |

仓库还包含个人版和小组版课程设计报告。
