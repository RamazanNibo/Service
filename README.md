# Service Telegram Bot

**[English](#english) | [中文](#中文)**

---

## English

A Telegram bot for keeping a directory of places, services and specialists. Open a service in the catalog to see who offers it. The bot interface is in Russian. All users share one directory and can add entries.

### Installation and launch

Use Python 3.10 or newer. SQLite is included with Python.

1. Extract the archive and open a terminal in the `Service` folder, next to `bot.py`.
2. Install the dependencies.

   ```bash
   python -m pip install -r requirements.txt
   ```

3. Create a bot with [@BotFather](https://t.me/BotFather). Copy `.env.example` to `.env` and replace the placeholder with your token.

   ```dotenv
   BOT_TOKEN=your_telegram_bot_token
   ```

4. Start the bot, then send it `/start` in Telegram.

   ```bash
   python bot.py
   ```

### Commands

| Command | What it does |
|---|---|
| `/start` | Close the current dialog and show the command menu. |
| `/add_place` | Enter a name, phone number, address, description and opening hours. |
| `/places` | List saved places with their contact details and hours. |
| `/add_service` | Enter a name, description, duration in minutes and price in rubles. |
| `/add_worker` | Enter a specialist’s name, description and price coefficient. |
| `/link_service` | Choose a specialist and a service by their numbers to link them. |
| `/services` | Show services with duration and price. Tap one to see its specialists. |
| `/cancel` | Discard the current dialog. |

### First entry

1. Send `/add_service` and enter `Стрижка`, `Мужская стрижка`, `30` and `800` as four separate replies.
2. Send `/add_worker` and enter `Анна`, `Парикмахер` and `1`.
3. Send `/link_service`. Enter Anna’s number from the first list, then the haircut’s number from the second list.
4. Open `/services` and tap **Стрижка — 30 мин, 800 руб.** The bot will list Анна.

### Project files

| File | Purpose |
|---|---|
| `bot.py` | Commands, step-by-step dialogs and SQLite queries. |
| `requirements.txt` | Python dependencies. |
| `.env.example` | Template for the local bot token. |
| `.gitignore` | Excludes the token, local database and Python cache from Git. |

At startup, the bot creates `service.db` in the working directory. The `place`, `service` and `workers` tables hold the directory entries. The `workers_service` table stores each specialist–service pair. Run the bot from the same folder each time to keep using the same directory.

---

## 中文

这是一个用来管理场所、服务和服务人员的 Telegram 机器人。在服务目录中点选一项服务，即可查看提供该服务的人员。机器人界面使用俄语。所有用户共用一个目录，都可以添加记录。

### 安装与运行

使用 Python 3.10 或更高版本。Python 已内置 SQLite。

1. 解压文件，在包含 `bot.py` 的 `Service` 文件夹中打开终端。
2. 安装依赖。

   ```bash
   python -m pip install -r requirements.txt
   ```

3. 通过 [@BotFather](https://t.me/BotFather) 创建机器人。将 `.env.example` 复制为 `.env`，把示例值换成自己的令牌。

   ```dotenv
   BOT_TOKEN=your_telegram_bot_token
   ```

4. 启动机器人，然后在 Telegram 中向它发送 `/start`。

   ```bash
   python bot.py
   ```

### 命令

| 命令 | 功能 |
|---|---|
| `/start` | 结束当前对话并显示命令菜单。 |
| `/add_place` | 输入场所名称、电话、地址、简介和营业时间。 |
| `/places` | 查看已保存的场所、联系方式和营业时间。 |
| `/add_service` | 输入服务名称、简介、时长（分钟）和价格（卢布）。 |
| `/add_worker` | 输入服务人员的姓名、简介和价格系数。 |
| `/link_service` | 依次输入人员编号和服务编号，给该人员分配服务。 |
| `/services` | 查看服务时长和价格，点选一项服务可查看相应人员。 |
| `/cancel` | 取消当前输入。 |

### 首次添加记录

1. 发送 `/add_service`，分四条消息依次输入 `Стрижка`（理发）、`Мужская стрижка`（男士理发）、`30` 和 `800`。
2. 发送 `/add_worker`，依次输入 `Анна`（安娜）、`Парикмахер`（理发师）和 `1`。
3. 发送 `/link_service`，先输入第一个列表中安娜的编号，再输入第二个列表中理发服务的编号。
4. 打开 `/services`，点选 **Стрижка — 30 мин, 800 руб.**，即可看到安娜的名字。

### 项目文件

| 文件 | 用途 |
|---|---|
| `bot.py` | 命令、分步对话和 SQLite 查询。 |
| `requirements.txt` | Python 依赖列表。 |
| `.env.example` | 本地机器人令牌的配置模板。 |
| `.gitignore` | 让 Git 忽略令牌、本地数据库和 Python 缓存。 |

启动时，机器人会在当前工作目录创建 `service.db`。`place`、`service` 和 `workers` 分别保存场所、服务和人员记录，`workers_service` 保存人员与服务的对应关系。每次从同一目录启动，即可继续使用原有数据。
