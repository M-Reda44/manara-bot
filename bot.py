import os
TOKEN = os.environ.get(8694722987:AAFy1EEXc37JGo6Qbj_pCTxx67q6JAGUgyo)  # ← يقرأ التوكن من الإعدادات
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, ContextTypes, filters

# ========== الإعدادات ==========
TOKEN = 8694722987:AAFy1EEXc37JGo6Qbj_pCTxx67q6JAGUgyo # <-- استبدل هذا بالتوكن من BotFather
ADMIN_IDS = [123456789]  # <-- ضع ID المشرفين (أرسل /start لـ @userinfobot لتعرف IDك)

# تفعيل التسجيل
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

# ========== الأوامر الأساسية ==========

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """أمر البداية - يظهر للجميع"""
    user = update.effective_user
    welcome_text = f"""
👋 أهلاً بك *{user.first_name}* في بوت **المنارة الهندسي**!

🔧 نحن فريق متخصص في:
   • التصميم الصناعي (Vector)
   • التصنيع بالليزر
   • الهندسة الكهربائية
   • الاستشارات التقنية

📋 الأوامر المتاحة:
/start - عرض هذه الرسالة
/services - خدماتنا
/contact - التواصل مع الفريق
/request - طلب تصميم جديد
/status - متابعة طلبك
    """
    
    keyboard = [
        [InlineKeyboardButton("📋 خدماتنا", callback_data='services'),
         InlineKeyboardButton("📞 تواصل معنا", callback_data='contact')],
        [InlineKeyboardButton("📝 طلب تصميم جديد", callback_data='new_request'),
         InlineKeyboardButton("🔍 متابعة طلب", callback_data='check_status')]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(welcome_text, reply_markup=reply_markup, parse_mode='Markdown')

async def services(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """عرض الخدمات"""
    text = """
🔧 *خدمات المنارة الهندسية:*

1️⃣ *التصميم الصناعي*
   - تصاميم Vector احترافية
   - قياسات دقيقة للتصنيع
   - ملفات جاهزة لليزر

2️⃣ *التصنيع*
   - تقطيع بالليزر
   - بروتوتايب سريع
   - تعديلات ما بعد التصنيع

3️⃣ *الاستشارات*
   - دراسة جدوى المشاريع
   - اختيار المواد
   - تحسين التصاميم

💰 *الأسعار:* تبدأ من 7,000 دينار عراقي للتصميم البسيط
    """
    await update.message.reply_text(text, parse_mode='Markdown')

async def contact(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """معلومات التواصل"""
    text = """
📞 *التواصل مع فريق المنارة الهندسي:*

🕐 *أوقات العمل:*
   الأحد - الخميس: 9 صباحاً - 5 مساءً
   (3 أيام في الأسبوع بالمعمل)

📍 *الموقع:* كربلاء - العراق

📱 للطلبات العاجلة، أرسل رسالتك هنا وسنرد خلال 24 ساعة
    """
    await update.message.reply_text(text, parse_mode='Markdown')

# ========== نظام الطلبات ==========

user_requests = {}  # تخزين مؤقت للطلبات (استخدم قاعدة بيانات حقيقية للإنتاج)

async def new_request(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """بدء طلب تصميم جديد"""
    user_id = update.effective_user.id
    
    text = """
📝 *طلب تصميم جديد*

يرجى إرسال تفاصيل طلبك بالتنسيق التالي:

*1. نوع التصميم:* (لوجو، قطعة صناعية، ديكور...)
*2. المقاسات التقريبية:*
*3. نوع المادة:* (خشب، أكريليك، معدن...)
*4. الغرض من التصميم:*
*5. ملاحظات إضافية:*

✅ سيتم مراجعة طلبك والرد بعرض السعر خلال 24 ساعة
    """
    
    # تفعيل وضع استقبال الطلب
    context.user_data['awaiting_request'] = True
    
    await update.message.reply_text(text, parse_mode='Markdown')

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """معالجة الرسائل العامة والطلبات"""
    user = update.effective_user
    text = update.message.text
    
    # إذا كان المستخدم يرسل طلباً
    if context.user_data.get('awaiting_request'):
        request_id = f"REQ_{user.id}_{len(user_requests)}"
        
        user_requests[request_id] = {
            'user_id': user.id,
            'username': user.username or user.first_name,
            'details': text,
            'status': 'قيد المراجعة',
            'price': None
        }
        
        # إرسال إشعار للمشرفين
        admin_text = f"""
🆕 *طلب تصميم جديد!*

👤 العميل: @{user.username or user.first_name}
🆔 رقم الطلب: `{request_id}`

📋 التفاصيل:
{text}

✅ استخدم /admin للوحة التحكم
        """
        
        for admin_id in ADMIN_IDS:
            try:
                await context.bot.send_message(admin_id, admin_text, parse_mode='Markdown')
            except Exception as e:
                logging.error(f"فشل إرسال إشعار للمشرف: {e}")
        
        # تأكيد للعميل
        await update.message.reply_text(
            f"✅ تم استلام طلبك بنجاح!\n\n"
            f"🆔 رقم الطلب: `{request_id}`\n"
            f"⏳ حالة الطلب: قيد المراجعة\n\n"
            f"سنرد عليك بعرض السعر خلال 24 ساعة.",
            parse_mode='Markdown'
        )
        
        context.user_data['awaiting_request'] = False
        return
    
    # رد افتراضي
    await update.message.reply_text(
        "📩 تم استلام رسالتك! فريقنا سيراجعها ويرد عليك قريباً.\n\n"
        "للطلبات السريعة استخدم: /request"
    )

# ========== لوحة تحكم المشرف ==========

async def admin_panel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """لوحة تحكم المشرفين"""
    user_id = update.effective_user.id
    
    if user_id not in ADMIN_IDS:
        await update.message.reply_text("⛔ ليس لديك صلاحية الوصول.")
        return
    
    pending = sum(1 for req in user_requests.values() if req['status'] == 'قيد المراجعة')
    
    text = f"""
🔐 *لوحة تحكم المشرف*

📊 الإحصائيات:
• إجمالي الطلبات: {len(user_requests)}
• قيد المراجعة: {pending}
• تم الرد: {len(user_requests) - pending}

📝 آخر 5 طلبات:
    """
    
    # عرض الطلبات
    recent = list(user_requests.items())[-5:]
    for req_id, req in recent:
        text += f"\n`{req_id}` - {req['username']} - {req['status']}"
    
    keyboard = [
        [InlineKeyboardButton("📋 عرض جميع الطلبات", callback_data='all_requests')],
        [InlineKeyboardButton("💰 تحديث سعر طلب", callback_data='update_price')]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(text, reply_markup=reply_markup, parse_mode='Markdown')

async def check_status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """التحقق من حالة الطلب"""
    args = context.args
    
    if not args:
        # إذا كان للمستخدم طلبات سابقة
        user_reqs = {k: v for k, v in user_requests.items() if v['user_id'] == update.effective_user.id}
        
        if not user_reqs:
            await update.message.reply_text(
                "❌ ليس لديك طلبات حالية.\n\n"
                "📝 أرسل /request لطلب تصميم جديد"
            )
            return
        
        text = "📋 *طلباتك الحالية:*\n\n"
        for req_id, req in user_reqs.items():
            text += f"🆔 `{req_id}`\n"
            text += f"📊 الحالة: {req['status']}\n"
            text += f"💰 السعر: {req['price'] or 'لم يحدد بعد'}\n\n"
        
        await update.message.reply_text(text, parse_mode='Markdown')
        return
    
    req_id = args[0]
    if req_id in user_requests:
        req = user_requests[req_id]
        text = f"""
🆔 *رقم الطلب:* `{req_id}`
👤 *العميل:* {req['username']}
📊 *الحالة:* {req['status']}
💰 *السعر:* {req['price'] or 'لم يحدد بعد'}

📋 *التفاصيل:*
{req['details']}
        """
        await update.message.reply_text(text, parse_mode='Markdown')
    else:
        await update.message.reply_text("❌ لم يتم العثور على الطلب. تأكد من رقم الطلب.")

# ========== معالجة الأزرار ==========

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """معالجة ضغطات الأزرار"""
    query = update.callback_query
    await query.answer()
    
    if query.data == 'services':
        await services(update, context)
    elif query.data == 'contact':
        await contact(update, context)
    elif query.data == 'new_request':
        await new_request(update, context)
    elif query.data == 'check_status':
        await check_status(update, context)

# ========== تشغيل البوت ==========

def main():
    """تشغيل البوت"""
    application = Application.builder().token(TOKEN).build()
    
    # الأوامر
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("services", services))
    application.add_handler(CommandHandler("contact", contact))
    application.add_handler(CommandHandler("request", new_request))
    application.add_handler(CommandHandler("status", check_status))
    application.add_handler(CommandHandler("admin", admin_panel))
    
    # الأزرار
    application.add_handler(CallbackQueryHandler(button_handler))
    
    # الرسائل النصية
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    print("🤖 البوت يعمل الآن...")
    application.run_polling()

if __name__ == '__main__':
    main()