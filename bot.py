#!/usr/init/env python3
# -*- coding: utf-8 -*-

import os
import telebot
from telebot import types
from instagrapi import Client
from instagrapi.exceptions import ChallengeRequired

# ======================== CONFIG ========================
BOT_TOKEN = os.environ.get("BOT_TOKEN") or "8414369934:AAEsl9sJVMNxThhwf4I1VcLim_ExisphdAQ"
ADMIN_ID = 6837248644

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
        user_data[chat_id]["client"] = cl
        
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
                    "⚠️ <b>NOTICE</b>\n"
                    "└─────────────────────────┘\n\n"
                    "Login successful, but sessionid could not be fetched."
                )
            bot.clear_step_handler_by_chat_id(chat_id)
            markup_back = types.InlineKeyboardMarkup()
            markup_back.add(types.InlineKeyboardButton("🔙 Main Menu", callback_data="btn_back"))
            bot.edit_message_text(result, chat_id, msg_id, reply_markup=markup_back, parse_mode="HTML")

        except ChallengeRequired:
            user_data[chat_id]["step"] = "sess_otp"
            text = (
                "┌─────────────────────────┐\n"
                "🔒 <b>OTP VERIFICATION REQUIRED</b>\n"
                "└─────────────────────────┘\n\n"
                "Instagram ne email/phone par OTP bheja hoga.\n"
                "👉 <b>Enter the OTP Code below:</b>"
            )
            bot.edit_message_text(text, chat_id, msg_id, reply_markup=markup, parse_mode="HTML")
            bot.register_next_step_handler_by_chat_id(chat_id, process_session_flow)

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

    elif step == "sess_otp":
        otp_code = message.text.strip()
        cl = user_data.get(chat_id, {}).get("client")
        
        loading_text = (
            "┌─────────────────────────┐\n"
            "⏳ <b>VERIFYING OTP...</b>\n"
            "└─────────────────────────┘\n\n"
            "Checking security code with Instagram..."
        )
        bot.edit_message_text(loading_text, chat_id, msg_id, parse_mode="HTML")
        
        try:
            cl.challenge_resolve(otp_code)
            cookies = cl.get_settings().get("cookies", {})
            sessionid = cookies.get("sessionid")
            
            if sessionid:
                result = (
                    "┌─────────────────────────┐\n"
                    "✅ <b>VERIFIED & GENERATED</b>\n"
                    "└─────────────────────────┘\n\n"
                    f"<b>Session ID:</b>\n<code>{sessionid}</code>"
                )
            else:
                result = (
                    "┌─────────────────────────┐\n"
                    "⚠️ <b>NOTICE</b>\n"
                    "└─────────────────────────┘\n\n"
                    "OTP verified, but sessionid could not be fetched."
                )
        except Exception as e:
            print(f"[ERROR - OTP VERIFY]: {str(e)}")
            result = (
                "┌─────────────────────────┐\n"
                "❌ <b>OTP FAILED</b>\n"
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
            "👉 Now, send the Instagram <b>Thread ID directly</b> (or inbox chat ID):"
        )
        bot.edit_message_text(text, chat_id, msg_id, reply_markup=markup, parse_mode="HTML")
        bot.register_next_step_handler_by_chat_id(chat_id, process_thread_flow)

    elif step == "thread_url":
        session_id = user_data[chat_id].get("session_id")
        thread_input = message.text.strip()
        
        loading_text = (
            "┌─────────────────────────┐\n"
            "⏳ <b>FETCHING DATA...</b>\n"
            "└─────────────────────────┘\n\n"
            "Connecting with session to fetch direct threads..."
        )
        bot.edit_message_text(loading_text, chat_id, msg_id, parse_mode="HTML")
        
        cl = Client()
        try:
            cl.login_by_sessionid(session_id)
            # Fetch last direct threads to display/verify connection
            threads = cl.direct_threads(amount=10)
            thread_found = None
            
            for t in threads:
                if thread_input in str(t.id) or thread_input in str(t.title):
                    thread_found = t.id
                    break
            
            if thread_found:
                result = (
                    "┌─────────────────────────┐\n"
                    "✅ <b>THREAD FOUND</b>\n"
                    "└─────────────────────────┘\n\n"
                    f"<b>Thread ID:</b>\n<code>{thread_found}</code>"
                )
            else:
                # Agar direct match na ho toh recent threads ki list dikha do taki user select kar sake
                t_list = "\n".join([f"• <b>{t.title or 'Chat'}</b>: <code>{t.id}</code>" for t in threads[:5]])
                result = (
                    "┌─────────────────────────┐\n"
                    "📋 <b>RECENT THREADS</b>\n"
                    "└─────────────────────────┘\n\n"
                    f"{t_list if t_list else 'No recent threads found.'}"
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
    print("🤖 Professional Telegram Utility Bot with OTP Support is starting...")
    bot.infinity_polling()
        
