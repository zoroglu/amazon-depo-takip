import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

import config
import database as db
from scheduler import scan_all_keywords, start_scheduler

logger = logging.getLogger(__name__)


async def cmd_start(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_html(
        "👋 <b>Amazon Depo Stok Takipçisi</b>\n\n"
        "Belirttiğin kategorilerde <b>Amazon'un kendi depo satıcısında</b> "
        "stok çıkınca sana otomatik haber veririm.\n\n"
        "📌 <b>Komutlar:</b>\n"
        "/liste — Takip edilen aramalar\n"
        "/ekle &lt;arama&gt; — Yeni arama ekle\n"
        "/sil &lt;id&gt; — Aramayı sil\n"
        "/tara — Şimdi hemen tara\n"
        "/bulunanlar &lt;id&gt; — Bu aramayla daha önce bulunanlar\n"
        "/yardim — Bu menü\n\n"
        "🔍 <b>Varsayılan aramalar zaten aktif:</b>\n"
        "mouse · DJI drone · laptop · Stanley termos · dalış maskesi"
    )


async def cmd_yardim(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    await cmd_start(update, ctx)


async def cmd_liste(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    keywords = db.get_keywords()
    if not keywords:
        await update.message.reply_text(
            "📭 Takip listesi boş.\n/ekle <arama> komutuyla ekleyebilirsin."
        )
        return

    lines = ["📋 <b>Takip Edilen Aramalar</b>\n"]
    for kw in keywords:
        lines.append(f"<b>{kw['id']}.</b> 🔍 {kw['keyword']}")
    lines.append("\n<i>/sil &lt;id&gt; ile silebilirsin</i>")
    await update.message.reply_html("\n".join(lines))


async def cmd_ekle(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    if not ctx.args:
        await update.message.reply_text(
            "❌ Arama terimi gerekli!\nÖrnek: /ekle gaming mouse"
        )
        return

    keyword = " ".join(ctx.args).strip()
    if len(keyword) < 2:
        await update.message.reply_text("❌ Arama terimi çok kısa.")
        return

    if db.add_keyword(keyword):
        await update.message.reply_html(
            f"✅ <b>'{keyword}'</b> takip listesine eklendi!\n"
            f"Bir sonraki taramada aranacak (her {config.CHECK_INTERVAL_MINUTES} dk).\n\n"
            f"Hemen taramak için /tara yazabilirsin."
        )
    else:
        await update.message.reply_text(f"ℹ️ '{keyword}' zaten takip listesinde.")


async def cmd_sil(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    if not ctx.args:
        keywords = db.get_keywords()
        if not keywords:
            await update.message.reply_text("📭 Takip listesi boş.")
            return
        lines = ["Hangi aramayı silmek istiyorsun?\n"]
        for kw in keywords:
            lines.append(f"<b>{kw['id']}.</b> {kw['keyword']}")
        lines.append("\n<i>/sil &lt;id&gt;</i>")
        await update.message.reply_html("\n".join(lines))
        return

    try:
        kid = int(ctx.args[0])
    except ValueError:
        await update.message.reply_text("❌ Geçerli bir ID gir. Örn: /sil 3")
        return

    if db.remove_keyword(kid):
        await update.message.reply_text(f"✅ #{kid} numaralı arama silindi.")
    else:
        await update.message.reply_text(f"❌ #{kid} numaralı arama bulunamadı.")


async def cmd_tara(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    keywords = db.get_keywords()
    if not keywords:
        await update.message.reply_text("📭 Takip listesi boş. /ekle ile arama ekle.")
        return

    msg = await update.message.reply_text(
        f"⏳ {len(keywords)} arama terimi için Amazon taranıyor...\n"
        "(Bu birkaç dakika sürebilir)"
    )
    await scan_all_keywords()
    await msg.edit_text("✅ Tarama tamamlandı! Yeni ürün varsa yukarıda bildirim geldi.")


async def cmd_bulunanlar(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    """Belirli bir arama için daha önce bildirilen ürünleri göster."""
    if not ctx.args:
        await update.message.reply_text("Kullanım: /bulunanlar <id>\nÖrn: /bulunanlar 2")
        return

    try:
        kid = int(ctx.args[0])
    except ValueError:
        await update.message.reply_text("❌ Geçerli bir ID gir.")
        return

    products = db.get_notified_for_keyword(kid, limit=10)
    if not products:
        await update.message.reply_text(
            f"📭 #{kid} için henüz bulunan ürün yok."
        )
        return

    lines = [f"📦 <b>#{kid} – Son bulunan ürünler:</b>\n"]
    for p in products:
        lines.append(
            f"• <a href=\"{p['url']}\">{p['title'][:55]}</a>\n"
            f"  💰 {p['price']} | {p['seen_at'][:10]}"
        )
    await update.message.reply_html("\n\n".join(lines))


def build_application() -> Application:
    app = Application.builder().token(config.TELEGRAM_BOT_TOKEN).build()
    app.add_handler(CommandHandler("start",      cmd_start))
    app.add_handler(CommandHandler("yardim",     cmd_yardim))
    app.add_handler(CommandHandler("liste",      cmd_liste))
    app.add_handler(CommandHandler("ekle",       cmd_ekle))
    app.add_handler(CommandHandler("sil",        cmd_sil))
    app.add_handler(CommandHandler("tara",       cmd_tara))
    app.add_handler(CommandHandler("bulunanlar", cmd_bulunanlar))
    return app
