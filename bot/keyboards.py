from __future__ import annotations

from aiogram.types import (
    InlineKeyboardButton, InlineKeyboardMarkup,
    KeyboardButton, ReplyKeyboardMarkup, ReplyKeyboardRemove,
)

from bot.pricing import (
    EXPLANATION_PRICE_STARS,
    FULL_TEST_PRICE_STARS,
    TEST_PRICE_STARS,
    TEST_QUESTIONS,
)
from bot.lyceums import LYCEUMS, get_lyceum_title

remove_keyboard = ReplyKeyboardRemove()

OPTION_LETTERS = ["A", "B", "C", "D", "E", "F"]

# Color per answer option (cyclic)
OPTION_COLORS = ["🔴", "🔵", "🟢", "🟡", "🟣", "🟠"]

# Color per subject slug
SUBJECT_COLORS = {
    "mathematics": "🔴",
    "physics":     "🔵",
    "english":     "🟢",
    "russian":     "🟡",
    "iq":          "🟣",
    "ogp":         "🟠",
}

DIFF_LABELS = {"easy": "🟢 Лёгкая", "medium": "🟡 Средняя", "hard": "🔴 Сложная"}


# ─── User: main reply keyboard ────────────────────────────────────────────────

def main_menu(lang: str = "ru") -> ReplyKeyboardMarkup:
    labels = {
        "ru": [
            "🔥 Начать тест",   "📊 Статистика",
            "🌐 Язык",          "🌟 Поддержать",
            "💡 Помощь",        "💳 Платежи",
        ],
        "uz": [
            "🔥 Testni boshlash", "📊 Statistika",
            "🌐 Til",             "🌟 Qo'llab-quvvatlash",
            "💡 Yordam",          "💳 To'lovlar",
        ],
        "en": [
            "🔥 Start test",  "📊 Statistics",
            "🌐 Language",    "🌟 Support",
            "💡 Help",        "💳 Payments",
        ],
    }
    placeholders = {
        "ru": "Выберите действие…",
        "uz": "Harakatni tanlang…",
        "en": "Choose an action…",
    }
    b = labels.get(lang, labels["ru"])
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=b[0]), KeyboardButton(text=b[1])],
            [KeyboardButton(text=b[2]), KeyboardButton(text=b[3])],
            [KeyboardButton(text=b[4]), KeyboardButton(text=b[5])],
        ],
        resize_keyboard=True,
        is_persistent=True,
        input_field_placeholder=placeholders.get(lang, "Choose an action…"),
    )


def user_main_menu(lang: str = "ru") -> ReplyKeyboardMarkup:
    labels = {
        "ru": ["👤 Профиль", "🎯 Начать тест", "💎 Премиум", "🕘 История", "✨ Ещё"],
        "uz": ["👤 Profil", "🎯 Test boshlash", "💎 Premium", "🕘 Tarix", "✨ Boshqa"],
        "en": ["👤 Profile", "🎯 Start test", "💎 Premium", "🕘 History", "✨ More"],
    }
    buttons = labels.get(lang, labels["ru"])
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=buttons[0]), KeyboardButton(text=buttons[1])],
            [KeyboardButton(text=buttons[2]), KeyboardButton(text=buttons[3])],
            [KeyboardButton(text=buttons[4])],
        ],
        resize_keyboard=True,
        is_persistent=True,
        input_field_placeholder={"ru": "Выберите действие", "uz": "Harakatni tanlang", "en": "Choose an action"}.get(lang, "Choose an action"),
    )


def profile_keyboard(lang: str = "ru") -> InlineKeyboardMarkup:
    labels = {
        "ru": ("🎓 Изменить лицей", "🌐 Изменить язык", "🔙 Назад"),
        "uz": ("🎓 Litseyni o'zgartirish", "🌐 Tilni o'zgartirish", "🔙 Orqaga"),
        "en": ("🎓 Change lyceum", "🌐 Change language", "🔙 Back"),
    }
    lyceum_label, language_label, back_label = labels.get(lang, labels["ru"])
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=lyceum_label, callback_data="user:lyceum")],
        [InlineKeyboardButton(text=language_label, callback_data="user:language")],
        [InlineKeyboardButton(text=back_label, callback_data="user:main")],
    ])


def lyceum_keyboard(lang: str = "ru", selected: str | None = None) -> InlineKeyboardMarkup:
    buttons = []
    for key in LYCEUMS:
        title = get_lyceum_title(key, lang)
        if key == selected:
            title = f"✅ {title}"
        buttons.append(InlineKeyboardButton(text=title, callback_data=f"lyceum:{key}"))
    rows = [buttons[index:index + 2] for index in range(0, len(buttons), 2)]
    return InlineKeyboardMarkup(inline_keyboard=rows)


def result_questions_keyboard(
    result_id: int,
    total: int,
    unlock_price: int = EXPLANATION_PRICE_STARS,
    lang: str = "ru",
    unlock_subjects: list[tuple[str, str]] | None = None,
    session_id: int | None = None,
    session_status: str | None = None,
    can_retake: bool = False,
) -> InlineKeyboardMarkup:
    buttons = [
        InlineKeyboardButton(text=str(index + 1), callback_data=f"review:{result_id}:{index}")
        for index in range(total)
    ]
    rows = [buttons[index:index + 5] for index in range(0, len(buttons), 5)]
    labels = {
        "ru": "🔓 Разбор {subject} — {price} ⭐",
        "en": "🔓 {subject} explanations — {price} ⭐",
        "uz": "🔓 {subject} tahlili — {price} ⭐",
    }
    for subject, title in unlock_subjects or []:
        rows.append([InlineKeyboardButton(
            text=labels.get(lang, labels["ru"]).format(subject=title, price=unlock_price)[:64],
            callback_data=f"unlock:{result_id}:{subject}:{unlock_price}",
        )])
    if session_id is not None:
        action_labels = {
            "ru": ("▶️ Продолжить сессию", "🔄 Пересдать этот набор"),
            "uz": ("▶️ Seansni davom ettirish", "🔄 Shu testni qayta topshirish"),
            "en": ("▶️ Resume session", "🔄 Retake this set"),
        }
        resume_label, retake_label = action_labels.get(lang, action_labels["ru"])
        if session_status == "in_progress":
            rows.append([InlineKeyboardButton(
                text=resume_label,
                callback_data=f"history:resume:{session_id}",
            )])
        if can_retake:
            rows.append([InlineKeyboardButton(
                text=retake_label,
                callback_data=f"history:retake:{session_id}",
            )])
    nav_labels = {
        "ru": ("💎 Premium", "🎯 Новый тест"),
        "uz": ("💎 Premium", "🎯 Yangi test"),
        "en": ("💎 Premium", "🎯 New test"),
    }
    premium_label, new_test_label = nav_labels.get(lang, nav_labels["ru"])
    rows.append([
        InlineKeyboardButton(text=premium_label, callback_data="user:premium"),
        InlineKeyboardButton(text=new_test_label, callback_data="goto:test"),
    ])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def premium_keyboard(lang: str = "ru", prices: dict[str, int] | None = None) -> InlineKeyboardMarkup:
    labels = {
        "ru": ("🟢 1 неделя", "🟡 1 месяц", "🔥 3 месяца · выгодно", "🔙 Назад"),
        "uz": ("🟢 1 hafta", "🟡 1 oy", "🔥 3 oy · foydali", "🔙 Orqaga"),
        "en": ("🟢 1 week", "🟡 1 month", "🔥 3 months · best value", "🔙 Back"),
    }
    week, month, quarter, back = labels.get(lang, labels["ru"])
    prices = prices or {"week": 200, "month": 700, "quarter": 2000}
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=f"{week} — {prices['week']} ⭐", callback_data="sub:week")],
        [InlineKeyboardButton(text=f"{month} — {prices['month']} ⭐", callback_data="sub:month")],
        [InlineKeyboardButton(text=f"{quarter} — {prices['quarter']} ⭐", callback_data="sub:quarter")],
        [InlineKeyboardButton(text=back, callback_data="user:main")],
    ])


def more_keyboard(free_full_mock_credits: int = 0, lang: str = "ru") -> InlineKeyboardMarkup:
    labels = {
        "ru": ("🏷 Активировать промокод", "📜 История промокодов", "🎁 Бесплатные моки · полный мок ×{credits}", "🔙 В меню"),
        "uz": ("🏷 Promokodni faollashtirish", "📜 Promokodlar tarixi", "🎁 Bepul mocklar · to'liq mock ×{credits}", "🔙 Menyu"),
        "en": ("🏷 Activate promo code", "📜 Promo code history", "🎁 Free mocks · full mock ×{credits}", "🔙 Menu"),
    }
    activate_label, history_label, mocks_label, back_label = labels.get(lang, labels["ru"])
    rows = [
        [InlineKeyboardButton(text=activate_label, callback_data="gift:promo")],
        [InlineKeyboardButton(text=history_label, callback_data="user:promo_history")],
    ]
    if free_full_mock_credits:
        rows.append([InlineKeyboardButton(
            text=mocks_label.format(credits=free_full_mock_credits)[:64],
            callback_data="user:free_mocks",
        )])
    rows.append([InlineKeyboardButton(text=back_label, callback_data="user:main")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def free_full_mock_keyboard(lang: str = "ru") -> InlineKeyboardMarkup:
    labels = {
        "ru": ("🎯 Начать бесплатный полный мок · 60 вопросов", "⬅️ Назад"),
        "uz": ("🎯 Bepul to'liq mockni boshlash · 60 savol", "⬅️ Orqaga"),
        "en": ("🎯 Start free full mock · 60 questions", "⬅️ Back"),
    }
    start_label, back_label = labels.get(lang, labels["ru"])
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=start_label[:64], callback_data="mock:full")],
        [InlineKeyboardButton(text=back_label, callback_data="user:more")],
    ])


def test_size_keyboard(
    subject: str,
    amount: int,
    full_mock_price: int,
    lang: str = "ru",
) -> InlineKeyboardMarkup:
    labels = {
        "ru": ("📝 Тест по предмету ({amount} вопросов) — {price} ⭐", "🎯 Полный мок · 60 вопросов — {price} ⭐", "⬅️ К предметам"),
        "uz": ("📝 Fan bo'yicha test ({amount} savol) — {price} ⭐", "🎯 To'liq mock · 60 savol — {price} ⭐", "⬅️ Fanlarga"),
        "en": ("📝 Subject test ({amount} questions) — {price} ⭐", "🎯 Full mock · 60 questions — {price} ⭐", "⬅️ Subjects"),
    }
    regular_label, full_label, back_label = labels.get(lang, labels["ru"])
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(
            text=regular_label.format(amount=amount, price=TEST_PRICE_STARS)[:64],
            callback_data=f"testsize:{subject}:regular",
        )],
        [InlineKeyboardButton(
            text=full_label.format(price=full_mock_price)[:64],
            callback_data="testsize:all:full",
        )],
        [InlineKeyboardButton(text=back_label, callback_data="goto:test")],
    ])


def promo_back_keyboard(lang: str = "ru") -> InlineKeyboardMarkup:
    labels = {"ru": "🔙 В раздел «Ещё»", "uz": "🔙 «Yana» bo'limiga", "en": "🔙 More"}
    return InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text=labels.get(lang, labels["ru"]), callback_data="user:more"),
    ]])


def paid_test_keyboard(lang: str = "ru") -> InlineKeyboardMarkup:
    labels = {"ru": "🎯 Выбрать предмет", "uz": "🎯 Fanni tanlash", "en": "🎯 Choose a subject"}
    return InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text=labels.get(lang, labels["ru"]), callback_data="goto:test"),
    ]])


def paid_full_test_keyboard(lang: str = "ru") -> InlineKeyboardMarkup:
    labels = {
        "ru": "🎯 Начать полный мок (60 вопросов)",
        "uz": "🎯 To'liq mockni boshlash (60 savol)",
        "en": "🎯 Start full mock (60 questions)",
    }
    return InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text=labels.get(lang, labels["ru"]), callback_data="testsize:all:full"),
    ]])


def language_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text="🇷🇺 Русский · native", callback_data="lang:ru"),
        InlineKeyboardButton(text="🇺🇿 O'zbek · navi", callback_data="lang:uz"),
    ]])


def subject_keyboard(subjects: list[dict]) -> InlineKeyboardMarkup:
    """Subjects with colored emoji per slug."""
    rows = []
    for i in range(0, len(subjects), 2):
        s = subjects[i]
        clr = SUBJECT_COLORS.get(s["slug"], "⚪")
        label1 = f"{clr} {s['title']}"
        btn1 = InlineKeyboardButton(
            text=label1,
            callback_data=f"subject:{s['slug']}",
        )
        row = [btn1]
        if i + 1 < len(subjects):
            s2 = subjects[i + 1]
            clr2 = SUBJECT_COLORS.get(s2["slug"], "⚪")
            label2 = f"{clr2} {s2['title']}"
            btn2 = InlineKeyboardButton(
                text=label2,
                callback_data=f"subject:{s2['slug']}",
            )
            row.append(btn2)
        rows.append(row)
    return InlineKeyboardMarkup(inline_keyboard=rows)


def test_choice_keyboard(
    lang: str = "ru",
    resume_session_id: int | None = None,
    active_slugs: set[str] | None = None,
) -> InlineKeyboardMarkup:
    rows = []
    localized_labels = {
        "ru": ("Математика", "Английский", "IQ", "ОГП", "Полный мок"),
        "en": ("Mathematics", "English", "IQ", "Law (ОГП)", "Full mock"),
        "uz": ("Matematika", "Ingliz tili", "IQ", "Davlat va huquq asoslari", "To'liq mock"),
    }
    labels = localized_labels.get(lang, localized_labels["ru"])
    resume_labels = {
        "ru": "▶️ Продолжить незавершённый тест",
        "en": "▶️ Resume unfinished test",
        "uz": "▶️ Tugallanmagan testni davom ettirish",
    }
    if resume_session_id is not None:
        rows.append([InlineKeyboardButton(
            text=resume_labels.get(lang, resume_labels["ru"]),
            callback_data=f"history:resume:{resume_session_id}",
        )])
    question_word = {"ru": "вопросов", "en": "questions", "uz": "savol"}.get(lang, "questions")
    subject_slugs = ("mathematics", "english", "iq", "ogp")
    for slug, title in zip(subject_slugs, labels):
        if active_slugs is not None and slug not in active_slugs:
            continue
        color = SUBJECT_COLORS.get(slug, "⚪")
        rows.append([InlineKeyboardButton(
            text=f"{color} {title} · {TEST_QUESTIONS} {question_word} — {TEST_PRICE_STARS} ⭐",
            callback_data=f"testsize:{slug}:regular",
        )])
    rows.append([InlineKeyboardButton(
        text=f"🎯 {labels[4]} · 60 {question_word} — {FULL_TEST_PRICE_STARS} ⭐",
        callback_data="testsize:all:full",
    )])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def result_history_keyboard(results: list[dict], lang: str = "ru") -> InlineKeyboardMarkup:
    rows = []
    for result in results:
        date = str(result.get("started_at") or result.get("finished_at", ""))[:10]
        answered = len(result.get("answers", []))
        if result.get("status") == "in_progress":
            label = f"⏸ {date} · {answered}/{result['total']}"
        else:
            label = f"{date} · {result['score']}/{result['total']}"
        rows.append([InlineKeyboardButton(text=label, callback_data=f"history:{result['id']}")])
    back_labels = {"ru": "🔙 В меню", "uz": "🔙 Menyu", "en": "🔙 Menu"}
    rows.append([InlineKeyboardButton(text=back_labels.get(lang, back_labels["ru"]), callback_data="user:main")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def answer_keyboard(question_id: int, options: list[str]) -> InlineKeyboardMarkup:
    rows = []
    for i, opt in enumerate(options):
        letter = OPTION_LETTERS[i] if i < len(OPTION_LETTERS) else str(i + 1)
        color  = OPTION_COLORS[i]  if i < len(OPTION_COLORS)  else "⚪"
        rows.append([InlineKeyboardButton(
            text=f"{color} {letter}) {opt}",
            callback_data=f"ans:{question_id}:{i}",
        )])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def result_keyboard(lang: str) -> InlineKeyboardMarkup:
    labels = {"ru": "🔄 Новый тест", "uz": "🔄 Yangi test", "en": "🔄 New test"}
    return InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text=labels.get(lang, "🔄 Новый тест"), callback_data="goto:test"),
        InlineKeyboardButton(text="📊 Статистика", callback_data="goto:stats"),
    ]])


def donation_confirm_keyboard(lang: str, amount: int) -> InlineKeyboardMarkup:
    labels = {
        "ru": f"🌟 Отправить {amount} Stars",
        "uz": f"🌟 {amount} Stars yuborish",
        "en": f"🌟 Send {amount} Stars",
    }
    cancel = {"ru": "❌ Отмена", "uz": "❌ Bekor qilish", "en": "❌ Cancel"}
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=labels.get(lang, f"🌟 {amount} Stars"), callback_data=f"donate_confirm:{amount}")],
        [InlineKeyboardButton(text=cancel.get(lang, "❌ Cancel"), callback_data="donate_cancel")],
    ])


def cancel_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="❌ Отмена")]],
        resize_keyboard=True,
        is_persistent=True,
        input_field_placeholder="Нажмите для отмены",
    )


# ─── Admin panel keyboards ─────────────────────────────────────────────────────

def admin_main_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📝 Вопросы",       callback_data="adm:q"),
         InlineKeyboardButton(text="📚 Предметы",      callback_data="adm:subj")],
        [InlineKeyboardButton(text="👥 Пользователи",  callback_data="adm:users"),
         InlineKeyboardButton(text="📊 Статистика",    callback_data="adm:stats")],
        [InlineKeyboardButton(text="💳 Платежи",       callback_data="adm:pay"),
         InlineKeyboardButton(text="⭐ Донаты",         callback_data="adm:don")],
        [InlineKeyboardButton(text="📥 Загрузить",     callback_data="adm:import"),
         InlineKeyboardButton(text="📦 Шаблон",        callback_data="adm:template")],
        [InlineKeyboardButton(text="📣 Рассылка",      callback_data="adm:broadcast")],
        [InlineKeyboardButton(text="🏷 Промокоды",     callback_data="adm:promos")],
        [InlineKeyboardButton(text="⚙️ Настройки",     callback_data="adm:settings")],
    ])


def admin_broadcast_confirm_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text="✅ Отправить всем", callback_data="adm:broadcast_send"),
        InlineKeyboardButton(text="❌ Отмена", callback_data="adm:broadcast_cancel"),
    ]])


def admin_promos_keyboard(
    promos: list[dict] | None = None,
    page: int = 0,
    total_pages: int = 1,
) -> InlineKeyboardMarkup:
    rows = []
    for promo in promos or []:
        rows.append([
            InlineKeyboardButton(
                text=f"📊 {promo['code']}",
                callback_data=f"adm:promo:{promo['code']}:0:{page}",
            ),
            InlineKeyboardButton(
                text="🔴 Выкл." if promo["is_active"] else "🟢 Вкл.",
                callback_data=f"adm:promo_toggle:{promo['code']}:{page}",
            ),
        ])
    if total_pages > 1:
        navigation = []
        if page > 0:
            navigation.append(InlineKeyboardButton(
                text="⬅️",
                callback_data=f"adm:promos:{page - 1}",
            ))
        navigation.append(InlineKeyboardButton(text=f"{page + 1}/{total_pages}", callback_data="adm:noop"))
        if page + 1 < total_pages:
            navigation.append(InlineKeyboardButton(
                text="➡️",
                callback_data=f"adm:promos:{page + 1}",
            ))
        rows.append(navigation)
    rows.extend([
        [InlineKeyboardButton(text="➕ Создать промокод", callback_data="adm:promo_add")],
        [InlineKeyboardButton(text="🔙 Назад", callback_data="adm:main")],
    ])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def admin_promo_stats_keyboard(
    code: str,
    page: int,
    total_pages: int,
    promo_list_page: int = 0,
) -> InlineKeyboardMarkup:
    navigation = []
    if page > 0:
        navigation.append(InlineKeyboardButton(
            text="⬅️",
            callback_data=f"adm:promo:{code}:{page - 1}",
        ))
    navigation.append(InlineKeyboardButton(text=f"{page + 1}/{total_pages}", callback_data="adm:noop"))
    if page + 1 < total_pages:
        navigation.append(InlineKeyboardButton(
            text="➡️",
            callback_data=f"adm:promo:{code}:{page + 1}",
        ))
    return InlineKeyboardMarkup(inline_keyboard=[
        navigation,
        [InlineKeyboardButton(
            text="🔙 К промокодам",
            callback_data=f"adm:promos:{promo_list_page}" if promo_list_page else "adm:promos",
        )],
    ])


def admin_questions_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="➕ Добавить",   callback_data="adm:q_add"),
         InlineKeyboardButton(text="✏️ Изменить",  callback_data="adm:q_edit_start")],
        [InlineKeyboardButton(text="🗑 Удалить",   callback_data="adm:q_del_start"),
         InlineKeyboardButton(text="🔎 Поиск",     callback_data="adm:q_search")],
        [InlineKeyboardButton(text="📋 Список",    callback_data="adm:q_list:0"),
         InlineKeyboardButton(text="📥 Импорт",   callback_data="adm:import")],
        [InlineKeyboardButton(text="📦 Шаблон",    callback_data="adm:template"),
         InlineKeyboardButton(text="🔙 Назад",     callback_data="adm:main")],
    ])


def admin_q_list_keyboard(page: int, total_pages: int) -> InlineKeyboardMarkup:
    nav = []
    if page > 0:
        nav.append(InlineKeyboardButton(text="⬅️", callback_data=f"adm:q_list:{page - 1}"))
    nav.append(InlineKeyboardButton(text=f"{page + 1}/{total_pages}", callback_data="adm:noop"))
    if page < total_pages - 1:
        nav.append(InlineKeyboardButton(text="➡️", callback_data=f"adm:q_list:{page + 1}"))
    return InlineKeyboardMarkup(inline_keyboard=[
        nav,
        [InlineKeyboardButton(text="🔎 Поиск", callback_data="adm:q_search"),
         InlineKeyboardButton(text="🔙 Назад", callback_data="adm:q")],
    ])


def admin_q_view_keyboard(question_id: int) -> InlineKeyboardMarkup:
    qid = question_id
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✏️ Текст",     callback_data=f"adm:qf:{qid}:question"),
         InlineKeyboardButton(text="🔤 Варианты",  callback_data=f"adm:qf:{qid}:options")],
        [InlineKeyboardButton(text="✅ Ответ",     callback_data=f"adm:qf:{qid}:correct"),
         InlineKeyboardButton(text="💡 Объяснение", callback_data=f"adm:qf:{qid}:explanation")],
        [InlineKeyboardButton(text="📚 Предмет",   callback_data=f"adm:qf:{qid}:subject"),
         InlineKeyboardButton(text="🎯 Сложность", callback_data=f"adm:qf:{qid}:difficulty")],
        [InlineKeyboardButton(text="🗑 Удалить",   callback_data=f"adm:q_del_confirm:{qid}"),
         InlineKeyboardButton(text="🔙 Назад",     callback_data="adm:q_list:0")],
    ])


def admin_q_delete_confirm_keyboard(question_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text="🗑 Да, удалить", callback_data=f"adm:q_del:{question_id}"),
        InlineKeyboardButton(text="❌ Отмена",      callback_data=f"adm:q_view:{question_id}"),
    ]])


def admin_subjects_keyboard(subjects: list[dict]) -> InlineKeyboardMarkup:
    rows = []
    for s in subjects:
        clr = SUBJECT_COLORS.get(s["slug"], "⚪")
        status = "✅" if s["is_active"] else "❌"
        rows.append([
            InlineKeyboardButton(text=f"{status} {clr} {s['title']}", callback_data=f"adm:stog:{s['id']}"),
            InlineKeyboardButton(text="✏️", callback_data=f"adm:sedit:{s['id']}"),
            InlineKeyboardButton(text="🗑",  callback_data=f"adm:sdel_c:{s['id']}"),
        ])
    rows.append([InlineKeyboardButton(text="➕ Добавить предмет", callback_data="adm:subj_add")])
    rows.append([InlineKeyboardButton(text="🔙 Назад", callback_data="adm:main")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def admin_users_list_keyboard(page: int, total_pages: int) -> InlineKeyboardMarkup:
    nav = []
    if page > 0:
        nav.append(InlineKeyboardButton(text="⬅️", callback_data=f"adm:u_list:{page - 1}"))
    nav.append(InlineKeyboardButton(text=f"{page + 1}/{total_pages}", callback_data="adm:noop"))
    if page < total_pages - 1:
        nav.append(InlineKeyboardButton(text="➡️", callback_data=f"adm:u_list:{page + 1}"))
    return InlineKeyboardMarkup(inline_keyboard=[
        nav,
        [InlineKeyboardButton(text="🔎 Найти по ID", callback_data="adm:u_search"),
         InlineKeyboardButton(text="🔙 Назад",       callback_data="adm:users")],
    ])


def admin_stats_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="🟢 Сегодня",   callback_data="adm:stats:1"),
            InlineKeyboardButton(text="🟡 7 дней",    callback_data="adm:stats:7"),
            InlineKeyboardButton(text="🟠 30 дней",   callback_data="adm:stats:30"),
            InlineKeyboardButton(text="🔵 Всё время", callback_data="adm:stats:0"),
        ],
        [InlineKeyboardButton(text="🔙 Назад", callback_data="adm:main")],
    ])


def admin_payments_keyboard(filter_type: str, page: int, total_pages: int) -> InlineKeyboardMarkup:
    filters = [("all", "🔵 Все"), ("paid", "🟢 Оплачен."), ("unlock", "🟡 Разблок.")]
    filter_row = [
        InlineKeyboardButton(
            text=("▶ " if f == filter_type else "") + label,
            callback_data=f"adm:pay:{f}:0",
        )
        for f, label in filters
    ]
    nav = []
    if page > 0:
        nav.append(InlineKeyboardButton(text="⬅️", callback_data=f"adm:pay:{filter_type}:{page - 1}"))
    nav.append(InlineKeyboardButton(text=f"{page + 1}/{max(total_pages, 1)}", callback_data="adm:noop"))
    if page < total_pages - 1:
        nav.append(InlineKeyboardButton(text="➡️", callback_data=f"adm:pay:{filter_type}:{page + 1}"))
    rows = [filter_row]
    if nav:
        rows.append(nav)
    rows.append([InlineKeyboardButton(text="🔙 Назад", callback_data="adm:main")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def admin_donations_keyboard(page: int, total_pages: int) -> InlineKeyboardMarkup:
    nav = []
    if page > 0:
        nav.append(InlineKeyboardButton(text="⬅️", callback_data=f"adm:don:{page - 1}"))
    if total_pages > 1:
        nav.append(InlineKeyboardButton(text=f"{page + 1}/{total_pages}", callback_data="adm:noop"))
    if page < total_pages - 1:
        nav.append(InlineKeyboardButton(text="➡️", callback_data=f"adm:don:{page + 1}"))
    rows = []
    if nav:
        rows.append(nav)
    rows.append([InlineKeyboardButton(text="🔙 Назад", callback_data="adm:main")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def admin_settings_keyboard(current: dict, defaults: dict) -> InlineKeyboardMarkup:
    keys = [
        ("donation_min_stars",  "🟢 Мин. донат Stars"),
        ("donation_max_stars",  "🔴 Макс. донат Stars"),
        ("premium_week_stars", "💎 Premium: неделя ⭐"),
        ("premium_month_stars", "💎 Premium: месяц ⭐"),
        ("premium_quarter_stars", "💎 Premium: 3 месяца ⭐"),
        ("premium_discount_percent", "🏷️ Скидка Premium %"),
    ]
    rows = []
    for key, label in keys:
        val = current.get(key, str(defaults.get(key, "—")))
        rows.append([InlineKeyboardButton(text=f"{label}: {val}", callback_data=f"adm:set:{key}")])
    rows.append([InlineKeyboardButton(text="🔙 Назад", callback_data="adm:main")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def admin_import_confirm_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text="✅ Импортировать", callback_data="adm:import_ok"),
        InlineKeyboardButton(text="❌ Отмена",        callback_data="adm:import_cancel"),
    ]])


# ─── Admin: add question FSM keyboards ────────────────────────────────────────

def admin_aq_lang_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="🇷🇺 RU", callback_data="aq:lang:ru"),
            InlineKeyboardButton(text="🇺🇿 UZ", callback_data="aq:lang:uz"),
            InlineKeyboardButton(text="🇬🇧 EN", callback_data="aq:lang:en"),
        ],
        [InlineKeyboardButton(text="❌ Отмена", callback_data="adm:main")],
    ])


def admin_aq_subject_keyboard(subjects: list[dict]) -> InlineKeyboardMarkup:
    rows = []
    for i in range(0, len(subjects), 2):
        s = subjects[i]
        clr = SUBJECT_COLORS.get(s["slug"], "⚪")
        row = [InlineKeyboardButton(text=f"{clr} {s['title']}", callback_data=f"aq:subj:{s['slug']}")]
        if i + 1 < len(subjects):
            s2 = subjects[i + 1]
            clr2 = SUBJECT_COLORS.get(s2["slug"], "⚪")
            row.append(InlineKeyboardButton(text=f"{clr2} {s2['title']}", callback_data=f"aq:subj:{s2['slug']}"))
        rows.append(row)
    rows.append([InlineKeyboardButton(text="❌ Отмена", callback_data="adm:main")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def admin_aq_correct_keyboard(options: list[str]) -> InlineKeyboardMarkup:
    rows = []
    for i, opt in enumerate(options):
        letter = OPTION_LETTERS[i] if i < len(OPTION_LETTERS) else str(i + 1)
        color  = OPTION_COLORS[i]  if i < len(OPTION_COLORS)  else "⚪"
        rows.append([InlineKeyboardButton(
            text=f"{color} {letter}) {opt[:40]}",
            callback_data=f"aq:ans:{i}",
        )])
    rows.append([InlineKeyboardButton(text="❌ Отмена", callback_data="adm:main")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def admin_aq_difficulty_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="🟢 Лёгкая",  callback_data="aq:diff:easy"),
            InlineKeyboardButton(text="🟡 Средняя", callback_data="aq:diff:medium"),
            InlineKeyboardButton(text="🔴 Сложная", callback_data="aq:diff:hard"),
        ],
        [InlineKeyboardButton(text="❌ Отмена", callback_data="adm:main")],
    ])


def admin_aq_save_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text="✅ Сохранить", callback_data="aq:save"),
        InlineKeyboardButton(text="❌ Отмена",    callback_data="adm:main"),
    ]])
