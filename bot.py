import asyncio
import os
import sqlite3

from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup, State
from aiogram.fsm.storage.memory import SimpleEventIsolation
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from dotenv import load_dotenv


class AddPlace(StatesGroup):
    name = State()
    phone = State()
    spot = State()
    desc = State()
    start_wd = State()
    end_wd = State()


class AddService(StatesGroup):
    name = State()
    desc = State()
    time = State()
    price = State()


class AddWorker(StatesGroup):
    name = State()
    desc = State()
    coef = State()


class LinkService(StatesGroup):
    worker = State()
    service = State()


load_dotenv()
TOKEN = os.getenv("BOT_TOKEN")
dp = Dispatcher(events_isolation=SimpleEventIsolation())
data = sqlite3.connect("service.db")


@dp.message(Command("start"))
async def cmd_start(message: Message, state: FSMContext):
    await state.clear()
    await message.answer(
        "/add_place — добавить место\n"
        "/add_service — добавить услугу\n"
        "/add_worker — добавить мастера\n"
        "/link_service — назначить услугу мастеру\n"
        "/places — посмотреть места\n"
        "/services — посмотреть услуги и мастеров\n"
        "/cancel — отменить ввод"
    )


@dp.message(Command("cancel"))
async def cmd_cancel(message: Message, state: FSMContext):
    await state.clear()
    await message.answer("Ввод отменён")


@dp.message(Command("add_place"))
async def cmd_add_place(message: Message, state: FSMContext):
    await state.clear()
    await message.answer("Введите название места")
    await state.set_state(AddPlace.name)


@dp.message(Command("add_service"))
async def cmd_add_service(message: Message, state: FSMContext):
    await state.clear()
    await message.answer("Введите название услуги")
    await state.set_state(AddService.name)


@dp.message(Command("add_worker"))
async def cmd_add_worker(message: Message, state: FSMContext):
    await state.clear()
    await message.answer("Введите имя мастера")
    await state.set_state(AddWorker.name)


@dp.message(Command("link_service"))
async def cmd_link_service(message: Message, state: FSMContext):
    await state.clear()
    workers = data.execute("select id, name from workers order by id").fetchall()
    if not workers:
        await message.answer("Сначала добавьте мастера через /add_worker")
        return
    if not data.execute("select id from service limit 1").fetchone():
        await message.answer("Сначала добавьте услугу через /add_service")
        return

    text = "Введите номер мастера:\n"
    for worker_id, name in workers:
        text += f"{worker_id}. {name}\n"
        if len(text) > 3000:
            await message.answer(text)
            text = ""
    if text:
        await message.answer(text)
    await state.set_state(LinkService.worker)


@dp.message(Command("places"))
async def cmd_places(message: Message):
    places = data.execute(
        "select name, phone, spot, desc, start_wd, end_wd from place order by id"
    ).fetchall()
    if not places:
        await message.answer("Мест пока нет")
        return

    for name, phone, spot, desc, start, end in places:
        await message.answer(
            f"{name}\nТелефон: {phone}\nАдрес: {spot}\nОписание: {desc}\n"
            f"Часы работы: {start}:00–{end}:00"
        )


@dp.message(Command("services"))
async def cmd_services(message: Message):
    services = data.execute("select id, name, time, price from service order by id").fetchall()
    if not services:
        await message.answer("Услуг пока нет")
        return

    for start in range(0, len(services), 20):
        buttons = []
        for service_id, name, time, price in services[start:start + 20]:
            button = InlineKeyboardButton(
                text=f"{name} — {time} мин, {price} руб.",
                callback_data=f"service_{service_id}"
            )
            buttons.append([button])
        await message.answer(
            "Выберите услугу",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=buttons)
        )


@dp.callback_query(F.data.startswith("service_"))
async def show_service_workers(callback: CallbackQuery):
    await callback.answer()
    service_id = int(callback.data.split("_")[1])
    workers = data.execute("""
        select workers.name from workers
        join workers_service on workers.id = workers_service.id_worker
        where workers_service.id_service = ?
        order by workers.name
    """, (service_id,)).fetchall()

    if not workers:
        await callback.message.answer("Эту услугу пока не назначили ни одному мастеру")
        return

    text = "Эту услугу оказывают:\n"
    for worker in workers:
        text += f"{worker[0]}\n"
        if len(text) > 3000:
            await callback.message.answer(text)
            text = ""
    if text:
        await callback.message.answer(text)


@dp.message(F.text.startswith("/"))
async def unknown_command(message: Message):
    await message.answer("Неизвестная команда. Список команд: /start")


@dp.message(~F.text)
async def need_text(message: Message):
    await message.answer("Отправьте ответ текстом")


@dp.message(F.text.len() > 500)
async def long_text(message: Message):
    await message.answer("Введите до 500 символов")


@dp.message(AddPlace.name)
async def place_name(message: Message, state: FSMContext):
    await state.update_data(name=message.text)
    await message.answer("Введите номер телефона")
    await state.set_state(AddPlace.phone)


@dp.message(AddPlace.phone)
async def place_phone(message: Message, state: FSMContext):
    phone = message.text.strip()
    if not phone.isascii() or not phone.isdigit():
        await message.answer("Телефон должен состоять только из цифр")
        return
    if int(phone) == 0:
        await message.answer("Телефон должен быть больше нуля")
        return
    await state.update_data(phone=phone)
    await message.answer("Введите адрес места")
    await state.set_state(AddPlace.spot)


@dp.message(AddPlace.spot)
async def place_spot(message: Message, state: FSMContext):
    await state.update_data(spot=message.text)
    await message.answer("Введите описание места")
    await state.set_state(AddPlace.desc)


@dp.message(AddPlace.desc)
async def place_desc(message: Message, state: FSMContext):
    await state.update_data(desc=message.text)
    await message.answer("Введите час начала рабочего дня (от 0 до 23)")
    await state.set_state(AddPlace.start_wd)


@dp.message(AddPlace.start_wd)
async def place_start(message: Message, state: FSMContext):
    try:
        start = int(message.text)
    except ValueError:
        await message.answer("Час должен быть числом")
        return
    if start < 0 or start > 23:
        await message.answer("Час начала должен быть от 0 до 23")
        return
    await state.update_data(start_wd=start)
    await message.answer("Введите час окончания рабочего дня (от 1 до 24)")
    await state.set_state(AddPlace.end_wd)


@dp.message(AddPlace.end_wd)
async def place_end(message: Message, state: FSMContext):
    try:
        end = int(message.text)
    except ValueError:
        await message.answer("Час должен быть числом")
        return
    place = await state.get_data()
    if end > 24 or end <= place["start_wd"]:
        await message.answer(f"Введите час от {place['start_wd'] + 1} до 24")
        return

    data.execute(
        "insert into place (name, phone, spot, desc, start_wd, end_wd) values (?, ?, ?, ?, ?, ?)",
        (place["name"], place["phone"], place["spot"], place["desc"], place["start_wd"], end)
    )
    data.commit()
    await state.clear()
    await message.answer(
        f"Место добавлено:\nНазвание: {place['name']}\nТелефон: {place['phone']}\n"
        f"Адрес: {place['spot']}\nОписание: {place['desc']}\n"
        f"Часы работы: {place['start_wd']}:00–{end}:00"
    )


@dp.message(AddService.name)
async def service_name(message: Message, state: FSMContext):
    await state.update_data(name=message.text)
    await message.answer("Введите описание услуги")
    await state.set_state(AddService.desc)


@dp.message(AddService.desc)
async def service_desc(message: Message, state: FSMContext):
    await state.update_data(desc=message.text)
    await message.answer("Введите длительность услуги в минутах")
    await state.set_state(AddService.time)


@dp.message(AddService.time)
async def service_time(message: Message, state: FSMContext):
    try:
        time = int(message.text)
    except ValueError:
        await message.answer("Длительность должна быть числом")
        return
    if time <= 0 or time > 1440:
        await message.answer("Длительность должна быть от 1 до 1440 минут")
        return
    await state.update_data(time=time)
    await message.answer("Введите цену услуги в рублях")
    await state.set_state(AddService.price)


@dp.message(AddService.price)
async def service_price(message: Message, state: FSMContext):
    try:
        price = int(message.text)
    except ValueError:
        await message.answer("Цена должна быть числом")
        return
    if price <= 0:
        await message.answer("Цена должна быть больше нуля")
        return
    if price > 2**63 - 1:
        await message.answer("Слишком большая цена. Введите сумму в рублях ещё раз")
        return

    service = await state.get_data()
    data.execute(
        "insert into service (name, desc, time, price) values (?, ?, ?, ?)",
        (service["name"], service["desc"], service["time"], price)
    )
    data.commit()
    await state.clear()
    await message.answer(
        f"Услуга добавлена:\nНазвание: {service['name']}\nОписание: {service['desc']}\n"
        f"Длительность: {service['time']} мин\nЦена: {price} руб."
    )


@dp.message(AddWorker.name)
async def worker_name(message: Message, state: FSMContext):
    await state.update_data(name=message.text)
    await message.answer("Введите описание мастера")
    await state.set_state(AddWorker.desc)


@dp.message(AddWorker.desc)
async def worker_desc(message: Message, state: FSMContext):
    await state.update_data(desc=message.text)
    await message.answer("Введите коэффициент цены мастера (например 1 или 1.5)")
    await state.set_state(AddWorker.coef)


@dp.message(AddWorker.coef)
async def worker_coef(message: Message, state: FSMContext):
    try:
        coef = float(message.text.replace(",", "."))
    except ValueError:
        await message.answer("Коэффициент должен быть числом, например 1.5")
        return
    if not 0 < coef <= 10:
        await message.answer("Коэффициент должен быть больше 0 и не больше 10")
        return

    worker = await state.get_data()
    data.execute(
        "insert into workers (name, desc, coef) values (?, ?, ?)",
        (worker["name"], worker["desc"], coef)
    )
    data.commit()
    await state.clear()
    await message.answer(
        f"Мастер добавлен:\nИмя: {worker['name']}\nОписание: {worker['desc']}\n"
        f"Коэффициент: {coef}"
    )


@dp.message(LinkService.worker)
async def link_worker(message: Message, state: FSMContext):
    worker = data.execute(
        "select id, name from workers where id = ?", (message.text.strip(),)
    ).fetchone()
    if not worker:
        await message.answer("Такого мастера нет. Введите номер из списка")
        return

    await state.update_data(id_worker=worker[0], worker_name=worker[1])
    services = data.execute("select id, name from service order by id").fetchall()
    text = "Введите номер услуги:\n"
    for service_id, name in services:
        text += f"{service_id}. {name}\n"
        if len(text) > 3000:
            await message.answer(text)
            text = ""
    if text:
        await message.answer(text)
    await state.set_state(LinkService.service)


@dp.message(LinkService.service)
async def link_service(message: Message, state: FSMContext):
    service = data.execute(
        "select id, name from service where id = ?", (message.text.strip(),)
    ).fetchone()
    if not service:
        await message.answer("Такой услуги нет. Введите номер из списка")
        return

    worker = await state.get_data()
    link = data.execute(
        "select id from workers_service where id_worker = ? and id_service = ?",
        (worker["id_worker"], service[0])
    ).fetchone()
    if link:
        await message.answer("У мастера уже есть эта услуга. Введите другой номер или /cancel")
        return

    data.execute(
        "insert into workers_service (id_worker, id_service) values (?, ?)",
        (worker["id_worker"], service[0])
    )
    data.commit()
    await state.clear()
    await message.answer(f"Мастеру {worker['worker_name']} добавлена услуга «{service[1]}»")


async def main():
    if not TOKEN:
        raise SystemExit("Укажите BOT_TOKEN в файле .env")

    data.execute("""create table if not exists place (
        id integer primary key autoincrement, name text, phone text,
        spot text, desc text, start_wd integer, end_wd integer
    )""")
    data.execute("""create table if not exists service (
        id integer primary key autoincrement, name text, desc text,
        time integer, price integer
    )""")
    data.execute("""create table if not exists workers (
        id integer primary key autoincrement, name text, desc text, coef real
    )""")
    data.execute("""create table if not exists workers_service (
        id integer primary key autoincrement, id_worker integer, id_service integer,
        unique (id_worker, id_service)
    )""")
    data.commit()

    bot = Bot(token=TOKEN)
    print("Бот работает!")
    try:
        await dp.start_polling(bot)
    finally:
        data.close()


if __name__ == "__main__":
    asyncio.run(main())
