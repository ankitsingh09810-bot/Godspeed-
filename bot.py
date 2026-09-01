#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import telebot
from telebot import types
from instagrapi import Client

# ======================== CONFIG ========================
# GitHub secret ya direct token yahan handle ho jayega
BOT_TOKEN = os.environ.get("BOT_TOKEN") or "8414369934:AAEsl9sJVMNxThhwf4I1VcLim_ExisphdAQ"
ADMIN_ID = 8547639145

bot = telebot.TeleBot(BOT_TOKEN, parse_mode="HTML")
user_data = {}

def is_authorized(user_id):
    return user_id == ADMIN_ID

def send_main_menu(chat_id, msg_id=None):
    markup = types.InlineKeyboardMarkup(row_width=1)
    markup.add(
        types.InlineKeyboardButton("🔑 Get Session ID (User & Pass)", callback_data="btn_get_session"),
        types.InlineKeyboardButton("🔗 Get Thread ID (GC Link)", callback_data="btn_get_thread")
    )
    
    # Telegram Pro / Premium Theme UI
    text = (
        "┌─────────────────────────┐\n"
        "✨ <b>INSTAGRAM UTILITY HUB</b> ✨\n"
        "└─────────────────────────┘\n\n"
        "⚡ <i>Select an action from the options below:</i>"
    )
    
    if msg_id:
        try:
            bot.edit_message_text(text, chat_id, msg_id, reply_markup=markup, parse_mode="HTML")
        except:
            bot.send_message(chat_id, text, reply_markup=markup, parse_mode="HTML")
    else:
        msg = bot.send_message(chat_id, text, reply_markup=markup, parse_mode="HTML")
        user_data[chat_id] = {"menu_id": msg.message_id}

@bot.message_handler(commands=["start", "menu"])
def cmd_start(message):
    if not is_authorized(message.from_user.id):
        return bot.send_message(
            message.chat.id, 
            "┌─────────────────────────┐\n"
            "⛔ <b>ACCESS DENIED</b>\n"
            "└─────────────────────────┘\n\n"
            "You are not authorized to use this tool."
        )
    try:
        bot.delete_message(message.chat.id, message.message_id)
    except:
        pass
    send_main_menu(message.chat.id)

@bot.callback_query_handler(func=lambda call: True)
def callback_handler(call):
    chat_id = call.message.chat.id
    if not is_authorized(call.from_user.id):
        return bot.answer_callback_query(call.id, "⛔ Access Denied!", show_alert=True)
        
    msg_id = call.message.message_id
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("🔙 Back to Main Menu", callback_data="btn_back"))

    if call.data == "btn_get_session":
        user_data[chat_id] = {"menu_id": msg_id, "step": "sess_user"}
        text = (
            "┌─────────────────────────┐\n"
            "🔑 <b>SESSION ID GENERATOR</b>\n"
            "└─────────────────────────┘\n\n"
            "👉 Please enter your Instagram <b>Username</b>:"
        )
        bot.edit_message_text(text, chat_id, msg_id, reply_markup=markup, parse_mode="HTML")
        bot.register_next_step_handler_by_chat_id(chat_id, process_session_flow)

    elif call.data == "btn_get_thread":
        user_data[chat_id] = {"menu_id": msg_id, "step": "thread_sess"}
        text = (
            "┌─────────────────────────┐\n"
            "🔗 <b>THREAD ID EXTRACTOR</b>\n"
            "└─────────────────────────┘\n\n"
            "👉 Please enter your <b>Session ID</b> cookie:"
        )
        bot.edit_message_text(text, chat_id, msg_id, reply_markup=markup, parse_mode="HTML")
        bot.register_next_step_handler_by_chat_id(chat_id, process_thread_flow)

    elif call.data == "btn_back":
        bot.clear_step_handler_by_chat_id(chat_id)
        send_main_menu(chat_id, msg_id)

def process_session_flow(message):
    chat_id = message.chat.id
    try:
        bot.delete_message(chat_id, message.message_id)
    except:
        pass
        
    if chat_id not in user_data:
        return
        
    step = user_data[chat_id].get("step")
    msg_id = user_data[chat_id].get("menu_id")
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("🔙 Back to Main Menu", callback_data="btn_back"))

    if message.text.startswith("/"):
        bot.clear_step_handler_by_chat_id(chat_id)
        send_main_menu(chat_id, msg_id)
        return

    if step == "sess_user":
        user_data[chat_id]["username"] = message.text.strip()
        user_data[chat_id]["step"] = "sess_pass"
        text = (
            "┌─────────────────────────┐\n"
            "🔑 <b>SESSION ID GENERATOR</b>\n"
            "└─────────────────────────┘\n\n"
            "👉 Now, enter your Instagram <b>Password</b>:"
        )
        bot.edit_message_text(text, chat_id, msg_id, reply_markup=markup, parse_mode="HTML")
        bot.register_next_step_handler_by_chat_id(chat_id, process_session_flow)

    elif step == "sess_pass":
        username = user_data[chat_id].get("username")
        password = message.text.strip()
        
        loading_text = (
            "┌─────────────────────────┐\n"
            "⏳ <b>PROCESSING...</b>\n"
            "└─────────────────────────┘\n\n"
            "Authenticating with Instagram, please wait..."
        )
        bot.edit_message_text(loading_text, chat_id, msg_id, parse_mode="HTML")
        
        cl = Client()
        try:
            cl.login(username, password)
            cookies = cl.get_settings().get("cookies", {})
            sessionid = cookies.get("sessionid")
            
            if sessionid:
                result = (
                    "┌─────────────────────────┐\n"
                    "✅ <b>SUCCESSFULLY GENERATED</b>\n"
                    "└─────────────────────────┘\n\n"
                    f"<b>Session ID:</b>\n<code>{sessionid}</code>"
                )
            else:
                result = (
                    "┌─────────────────────────┐\n"
                    "⚠️ <b>WARNING / NOTICE</b>\n"
                    "└─────────────────────────┘\n\n"
                    "Login successful, but <code>sessionid</code> could not be fetched. Checkpoint or 2FA required."
                )
        except Exception as e:
            print(f"[ERROR - SESSION ID]: {str(e)}")
            result = (
                "┌─────────────────────────┐\n"
                "❌ <b>OPERATION FAILED</b>\n"
                "└─────────────────────────┘\n\n"
                f"<b>Error Details:</b>\n<code>{str(e)}</code>"
            )

        bot.clear_step_handler_by_chat_id(chat_id)
        markup_back = types.InlineKeyboardMarkup()
        markup_back.add(types.InlineKeyboardButton("🔙 Main Menu", callback_data="btn_back"))
        bot.edit_message_text(result, chat_id, msg_id, reply_markup=markup_back, parse_mode="HTML")

def process_thread_flow(message):
    chat_id = message.chat.id
    try:
        bot.delete_message(chat_id, message.message_id)
    except:
        pass
        
    if chat_id not in user_data:
        return
        
    step = user_data[chat_id].get("step")
    msg_id = user_data[chat_id].get("menu_id")
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("🔙 Back to Main Menu", callback_data="btn_back"))

    if message.text.startswith("/"):
        bot.clear_step_handler_by_chat_id(chat_id)
        send_main_menu(chat_id, msg_id)
        return

    if step == "thread_sess":
        user_data[chat_id]["session_id"] = message.text.strip()
        user_data[chat_id]["step"] = "thread_url"
        text = (
            "┌─────────────────────────┐\n"
            "🔗 <b>THREAD ID EXTRACTOR</b>\n"
            "└─────────────────────────┘\n\n"
            "👉 Now, send the Instagram <b>Group Chat / Direct Link</b>:"
        )
        bot.edit_message_text(text, chat_id, msg_id, reply_markup=markup, parse_mode="HTML")
        bot.register_next_step_handler_by_chat_id(chat_id, process_thread_flow)

    elif step == "thread_url":
        session_id = user_data[chat_id].get("session_id")
        group_link = message.text.strip()
        
        loading_text = (
            "┌─────────────────────────┐\n"
            "⏳ <b>FETCHING DATA...</b>\n"
            "└─────────────────────────┘\n\n"
            "Connecting with session to extract Thread ID..."
        )
        bot.edit_message_text(loading_text, chat_id, msg_id, parse_mode="HTML")
        
        cl = Client()
        try:
            cl.login_by_sessionid(session_id)
            thread = cl.direct_thread_by_url(group_link)
            result = (
                "┌─────────────────────────┐\n"
                "✅ <b>THREAD ID FOUND</b>\n"
                "└─────────────────────────┘\n\n"
                f"<b>Thread ID:</b>\n<code>{thread.id}</code>"
            )
        except Exception as e:
            print(f"[ERROR - THREAD ID]: {str(e)}")
            result = (
                "┌─────────────────────────┐\n"
                "❌ <b>OPERATION FAILED</b>\n"
                "└─────────────────────────┘\n\n"
                f"<b>Error Details:</b>\n<code>{str(e)}</code>"
            )

        bot.clear_step_handler_by_chat_id(chat_id)
        markup_back = types.InlineKeyboardMarkup()
        markup_back.add(types.InlineKeyboardButton("🔙 Main Menu", callback_data="btn_back"))
        bot.edit_message_text(result, chat_id, msg_id, reply_markup=markup_back, parse_mode="HTML")

if __name__ == "__main__":
    print("🤖 Professional Telegram Utility Bot is starting...")
    bot.infinity_polling()
