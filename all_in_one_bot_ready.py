import asyncio
import json
import os
import sqlite3
import uuid
from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import (
    Message,
    CallbackQuery,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
    WebAppInfo,
)

# === НАСТРОЙКИ ===
BOT_TOKEN = "9186384096:AAGAS_8hSZtIxTi2vp1n2Lolia1QmQqG4ZA"
ADMIN_ID = 9284253720
WEBAPP_URL = "https://boisterous-brioche-ffa798.netlify.app"  # Вставь сюда свою ссылку с Netlify
SBP_PHONE = "79243429699"
SBP_BANK = "ЮMoney"
INITIAL_TICKETS = 3

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

conn = sqlite3.connect("roulette_bot.db")
cur = conn.cursor()
cur.execute("""
CREATE TABLE IF NOT EXISTS orders (
    order_id TEXT PRIMARY KEY,
    user_id INTEGER NOT NULL,
    username TEXT NOT NULL,
    tickets INTEGER NOT NULL,
    price INTEGER NOT NULL,
    status TEXT NOT NULL
)
""")
conn.commit()

INDEX_HTML = r"""<!DOCTYPE html>
<html lang="ru" class="dark">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no" />
  <title>MILONS UC Roulette • Telegram Mini App</title>
  <script src="https://telegram.org/js/telegram-web-app.js"></script>
  <script src="https://cdn.tailwindcss.com"></script>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=swap" rel="stylesheet" />

  <script>
    tailwind.config = {
      darkMode: 'class',
      theme: {
        extend: {
          fontFamily: {
            sans: ['Inter', 'system-ui', 'sans-serif'],
          },
          colors: {
            pubg: {
              bg: '#080a0f',
              surface: '#111520',
              card: '#171d2b',
              border: '#262f42',
              gold: '#f59e0b',
              goldLight: '#fbbf24',
              amberDark: '#b45309',
              cyan: '#22d3ee',
            }
          },
          boxShadow: {
            gold: '0 0 24px rgba(245, 158, 11, 0.35), 0 0 48px rgba(245, 158, 11, 0.12)',
            card: '0 8px 24px rgba(0, 0, 0, 0.45)',
          }
        }
      }
    };
  </script>

  <style>
    * {
      box-sizing: border-box;
      -webkit-tap-highlight-color: transparent;
      user-select: none;
    }

    input, textarea {
      user-select: text;
    }

    html, body {
      margin: 0;
      padding: 0;
      min-height: 100vh;
      background-color: #080a0f;
      color: #f8fafc;
      font-family: 'Inter', system-ui, sans-serif;
      overflow-x: hidden;
    }

    body {
      background-image:
        radial-gradient(circle at 50% -10%, rgba(245, 158, 11, 0.16), transparent 55%),
        radial-gradient(circle at 90% 35%, rgba(34, 211, 238, 0.08), transparent 45%),
        repeating-linear-gradient(90deg, rgba(255, 255, 255, 0.015) 0px, rgba(255, 255, 255, 0.015) 1px, transparent 1px, transparent 36px),
        repeating-linear-gradient(0deg, rgba(255, 255, 255, 0.015) 0px, rgba(255, 255, 255, 0.015) 1px, transparent 1px, transparent 36px);
    }

    .wheel-pointer {
      transform-origin: 50% 10px;
      transition: transform 0.07s cubic-bezier(0.22, 1, 0.36, 1);
      filter: drop-shadow(0 5px 10px rgba(0, 0, 0, 0.8)) drop-shadow(0 0 8px rgba(251, 191, 36, 0.65));
    }

    .wheel-pointer.kick {
      transform: rotate(-24deg) !important;
    }

    @keyframes btnPulse {
      0%, 100% {
        box-shadow: 0 0 18px rgba(245, 158, 11, 0.45), 0 6px 18px rgba(0, 0, 0, 0.5);
      }
      50% {
        box-shadow: 0 0 32px rgba(251, 191, 36, 0.75), 0 8px 22px rgba(0, 0, 0, 0.6);
      }
    }

    .btn-spin-glow:not(:disabled) {
      animation: btnPulse 2.2s infinite ease-in-out;
    }

    @keyframes popIn {
      0% {
        opacity: 0;
        transform: scale(0.88) translateY(16px);
      }
      100% {
        opacity: 1;
        transform: scale(1) translateY(0);
      }
    }

    .modal-pop {
      animation: popIn 0.28s cubic-bezier(0.16, 1, 0.3, 1) forwards;
    }

    input[type="range"].pubg-range {
      -webkit-appearance: none;
      appearance: none;
      height: 6px;
      border-radius: 9999px;
      background: #1e2638;
      outline: none;
    }
    input[type="range"].pubg-range::-webkit-slider-thumb {
      -webkit-appearance: none;
      appearance: none;
      width: 18px;
      height: 18px;
      border-radius: 50%;
      background: #f59e0b;
      border: 2px solid #fef3c7;
      cursor: pointer;
      box-shadow: 0 0 8px rgba(245, 158, 11, 0.65);
    }

    .no-scrollbar::-webkit-scrollbar {
      display: none;
    }
    .no-scrollbar {
      -ms-overflow-style: none;
      scrollbar-width: none;
    }
  </style>
</head>
<body class="flex justify-center">
  <canvas id="confettiCanvas" class="fixed inset-0 pointer-events-none z-50 w-full h-full"></canvas>

  <div class="w-full max-w-[480px] min-h-screen flex flex-col px-3.5 pt-3 pb-7 relative">
    <header class="flex items-center justify-between gap-2.5 px-3 py-2.5 rounded-2xl bg-pubg-surface/90 border border-pubg-border/90 backdrop-blur-md shadow-card mb-3">
      <div class="flex items-center gap-2.5 min-w-0">
        <div id="userAvatarBox" class="w-10 h-10 rounded-xl bg-gradient-to-br from-amber-400 via-amber-500 to-orange-600 text-slate-950 font-black text-sm flex items-center justify-center shrink-0 overflow-hidden border border-amber-300/60 shadow-md">
          <span id="userInitials">IM</span>
          <img id="userAvatarImg" src="" alt="Avatar" class="w-full h-full object-cover hidden" onerror="this.classList.add('hidden'); document.getElementById('userInitials').classList.remove('hidden');" />
        </div>
        <div class="min-w-0">
          <div class="flex items-center gap-1.5">
            <span id="userName" class="text-sm font-extrabold text-white truncate">Игрок MILONS</span>
            <span id="tgStatusBadge" class="px-1.5 py-0.5 rounded text-[9px] font-bold uppercase tracking-wider bg-amber-500/15 text-amber-300 border border-amber-500/30 shrink-0">
              TMA
            </span>
          </div>
          <div class="text-[11px] text-slate-400 flex items-center gap-2">
            <span>Выиграно: <strong id="totalWonHeader" class="text-amber-300 font-bold">0 UC</strong></span>
            <span>•</span>
            <span>1 спин = <strong class="text-emerald-400 font-bold">100 ₽</strong></span>
          </div>
        </div>
      </div>

      <div class="flex items-center gap-1.5 shrink-0">
        <button id="soundToggleBtn" type="button" aria-label="Звук" class="w-9 h-9 rounded-xl bg-pubg-card hover:bg-slate-800 border border-pubg-border flex items-center justify-center text-slate-200 active:scale-95 transition">
          <svg id="iconSoundOn" class="w-4 h-4 text-emerald-400" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" d="M15.536 8.464a5 5 0 010 7.072m2.828-9.9a9 9 0 010 12.728M5.586 15H4a1 1 0 01-1-1v-4a1 1 0 011-1h1.586l4.707-4.707C10.923 3.663 12 4.109 12 5v14c0 .891-1.077 1.337-1.707.707L5.586 15z" />
          </svg>
          <svg id="iconSoundOff" class="w-4 h-4 text-rose-400 hidden" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" d="M5.586 15H4a1 1 0 01-1-1v-4a1 1 0 011-1h1.586l4.707-4.707C10.923 3.663 12 4.109 12 5v14c0 .891-1.077 1.337-1.707.707L5.586 15zM17 14l2-2m0 0l2-2m-2 2l-2-2m2 2l2 2" />
          </svg>
        </button>

        <button id="openAdminBtn" type="button" aria-label="Настройки шансов" class="w-9 h-9 rounded-xl bg-pubg-card hover:bg-slate-800 border border-pubg-border flex items-center justify-center text-amber-400 active:scale-95 transition">
          <svg class="w-4 h-4" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" d="M10.325 4.317c.426-1.756 2.924-1.756 3.35 0a1.724 1.724 0 002.573 1.066c1.543-.94 3.31.826 2.37 2.37a1.724 1.724 0 001.065 2.572c1.756.426 1.756 2.924 0 3.35a1.724 1.724 0 00-1.066 2.573c.94 1.543-.826 3.31-2.37 2.37a1.724 1.724 0 00-2.572 1.065c-.426 1.756-2.924 1.756-3.35 0a1.724 1.724 0 00-2.573-1.066c-1.543.94-3.31-.826-2.37-2.37a1.724 1.724 0 00-1.065-2.572c-1.756-.426-1.756-2.924 0-3.35a1.724 1.724 0 001.066-2.573c-.94-1.543.826-3.31 2.37-2.37.996.608 2.296.07 2.572-1.065z" />
            <path stroke-linecap="round" stroke-linejoin="round" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
          </svg>
        </button>
      </div>
    </header>

    <section class="grid grid-cols-2 gap-2.5 mb-2.5">
      <div class="px-3.5 py-2.5 rounded-2xl bg-pubg-surface/90 border border-pubg-border flex items-center justify-between">
        <div>
          <div class="text-[10px] font-bold uppercase tracking-wider text-slate-400">Билеты спинов</div>
          <div class="text-lg font-black text-white flex items-center gap-1.5 leading-tight mt-0.5">
            <span id="ticketsCount" class="text-amber-400">3</span>
            <span class="text-xs font-semibold text-slate-400">шт.</span>
          </div>
        </div>
        <div class="w-9 h-9 rounded-xl bg-amber-500/15 border border-amber-500/30 flex items-center justify-center text-amber-400">
          <svg class="w-5 h-5" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" d="M15 5v2m0 4v2m0 4v2M5 5a2 2 0 00-2 2v3a2 2 0 110 4v3a2 2 0 002 2h14a2 2 0 002-2v-3a2 2 0 110-4V7a2 2 0 00-2-2H5z" />
          </svg>
        </div>
      </div>

      <button id="openPromoBtn" type="button" class="px-3.5 py-2.5 rounded-2xl bg-gradient-to-br from-pubg-card to-pubg-surface hover:border-amber-400/50 border border-pubg-border flex items-center justify-between text-left active:scale-[0.98] transition">
        <div>
          <div class="text-[10px] font-bold uppercase tracking-wider text-cyan-300">+ Код пополнения</div>
          <div class="text-xs sm:text-sm font-extrabold text-white mt-0.5">Ввести код</div>
        </div>
        <div class="w-9 h-9 rounded-xl bg-cyan-500/15 border border-cyan-400/30 flex items-center justify-center text-cyan-300 font-black text-base">
          +
        </div>
      </button>
    </section>

    <section class="mb-3 rounded-2xl bg-pubg-surface/90 border border-pubg-border p-3 shadow-card">
      <div class="flex items-center justify-between mb-2">
        <span class="text-[10px] font-extrabold uppercase tracking-wider text-amber-300">Прайс на билеты • Оплата СБП (ЮMoney)</span>
        <span class="text-[10px] font-semibold text-slate-400">1 билет = 100 ₽</span>
      </div>

      <div class="grid grid-cols-4 gap-1.5">
        <button type="button" data-pack-tickets="1" data-pack-price="100" class="buy-pack-btn py-2 px-1.5 rounded-xl bg-pubg-card hover:border-amber-400/60 border border-pubg-border flex flex-col items-center text-center active:scale-95 transition">
          <span class="text-xs font-black text-white">1 шт.</span>
          <span class="text-[11px] font-extrabold text-amber-300 mt-0.5">100 ₽</span>
          <span class="text-[9px] text-slate-400">100 ₽/шт</span>
        </button>

        <button type="button" data-pack-tickets="3" data-pack-price="270" class="buy-pack-btn py-2 px-1.5 rounded-xl bg-pubg-card hover:border-amber-400/60 border border-pubg-border flex flex-col items-center text-center active:scale-95 transition">
          <span class="text-xs font-black text-white">3 шт.</span>
          <span class="text-[11px] font-extrabold text-amber-300 mt-0.5">270 ₽</span>
          <span class="text-[9px] text-emerald-400 font-bold">90 ₽ • -10%</span>
        </button>

        <button type="button" data-pack-tickets="5" data-pack-price="425" class="buy-pack-btn py-2 px-1.5 rounded-xl bg-pubg-card hover:border-amber-400/60 border border-pubg-border flex flex-col items-center text-center active:scale-95 transition">
          <span class="text-xs font-black text-white">5 шт.</span>
          <span class="text-[11px] font-extrabold text-amber-300 mt-0.5">425 ₽</span>
          <span class="text-[9px] text-emerald-400 font-bold">85 ₽ • -15%</span>
        </button>

        <button type="button" data-pack-tickets="10" data-pack-price="800" class="buy-pack-btn py-2 px-1.5 rounded-xl bg-gradient-to-b from-amber-500/15 to-pubg-card hover:border-amber-400 border border-amber-500/40 flex flex-col items-center text-center active:scale-95 transition">
          <span class="text-xs font-black text-white">10 шт.</span>
          <span class="text-[11px] font-extrabold text-amber-300 mt-0.5">800 ₽</span>
          <span class="text-[9px] text-emerald-400 font-bold">80 ₽ • -20%</span>
        </button>
      </div>
    </section>

    <div id="riggedBanner" class="hidden mb-2.5 px-3 py-1.5 rounded-xl bg-amber-500/15 border border-amber-400/40 text-center text-[11px] font-bold text-amber-300">
      Режим записи: следующий дроп зафиксирован (<span id="riggedPrizeLabel">2000 UC</span>)
    </div>

    <main class="flex-1 flex flex-col items-center justify-center my-1">
      <div class="relative w-full max-w-[360px] aspect-square flex items-center justify-center">
        <div class="absolute inset-3 rounded-full bg-gradient-to-tr from-amber-500/20 via-transparent to-cyan-400/15 blur-xl pointer-events-none"></div>

        <div class="absolute -top-3 left-1/2 -translate-x-1/2 z-20 pointer-events-none">
          <svg id="wheelPointer" class="wheel-pointer w-10 h-11" viewBox="0 0 48 56" fill="none">
            <defs>
              <linearGradient id="tmaPinGrad" x1="24" y1="0" x2="24" y2="54" gradientUnits="userSpaceOnUse">
                <stop offset="0%" stop-color="#fef08a" />
                <stop offset="50%" stop-color="#f59e0b" />
                <stop offset="100%" stop-color="#92400e" />
              </linearGradient>
            </defs>
            <circle cx="24" cy="14" r="10.5" fill="#0b0f19" stroke="url(#tmaPinGrad)" stroke-width="3.5" />
            <circle cx="24" cy="14" r="3.8" fill="#fbbf24" />
            <path d="M13.5 21L24 51L34.5 21H13.5Z" fill="url(#tmaPinGrad)" stroke="#78350f" stroke-width="1.5" stroke-linejoin="round" />
          </svg>
        </div>

        <div class="relative w-full h-full rounded-full p-2 bg-gradient-to-b from-amber-400/45 via-slate-800 to-amber-600/35 shadow-gold">
          <canvas id="rouletteCanvas" class="w-full h-full rounded-full block"></canvas>

          <button id="centerWheelBtn" type="button" aria-label="Крутить рулетку" class="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[76px] h-[76px] rounded-full bg-gradient-to-br from-slate-900 via-pubg-card to-slate-950 border-[3.5px] border-amber-400 shadow-[0_0_20px_rgba(0,0,0,0.9)] flex flex-col items-center justify-center active:scale-95 transition z-10">
            <span class="text-[9px] font-extrabold tracking-widest text-amber-300 uppercase">PUBG</span>
            <span class="text-xs font-black tracking-wide text-white leading-tight">SPIN</span>
          </button>
        </div>
      </div>

      <div class="w-full mt-4 space-y-2">
        <button id="mainSpinBtn" type="button" class="btn-spin-glow w-full py-3.5 px-5 rounded-2xl bg-gradient-to-r from-amber-400 via-amber-500 to-orange-500 hover:from-amber-300 hover:to-orange-400 disabled:opacity-50 disabled:cursor-not-allowed text-slate-950 font-black text-base uppercase tracking-wider active:scale-[0.98] transition flex items-center justify-center gap-2">
          <svg class="w-5 h-5" fill="none" stroke="currentColor" stroke-width="2.5" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
          </svg>
          <span id="mainSpinBtnText">Крутить за 1 билет (100 ₽)</span>
        </button>

        <div id="noTicketsHint" class="hidden text-center text-xs text-slate-400">
          Билеты закончились! Выбери пакет выше (оплата СБП • ЮMoney) или введи код пополнения <button type="button" data-quick-code="MILONS" class="text-amber-300 font-bold underline">MILONS</button>
        </div>
      </div>
    </main>

    <section class="mt-4 rounded-2xl bg-pubg-surface/90 border border-pubg-border p-3.5 shadow-card">
      <div class="flex items-center justify-between mb-2.5">
        <div class="flex items-center gap-2">
          <span class="w-2 h-2 rounded-full bg-emerald-400 animate-pulse"></span>
          <h2 class="text-xs font-extrabold uppercase tracking-wider text-slate-200">Мои выигрыши и дропы</h2>
        </div>
        <button id="clearHistoryBtn" type="button" class="text-[11px] font-semibold text-slate-400 hover:text-rose-400 transition">
          Очистить
        </button>
      </div>

      <div id="historyContainer" class="space-y-2 max-h-48 overflow-y-auto no-scrollbar">
        <div id="emptyHistoryText" class="py-5 text-center text-xs text-slate-500">
          Здесь появятся твои выигранные UC и коды заявок
        </div>
      </div>
    </section>
  </div>

  <div id="buyPackModal" class="fixed inset-0 z-40 hidden items-center justify-center p-4 bg-black/80 backdrop-blur-sm">
    <div class="modal-pop w-full max-w-[400px] rounded-3xl bg-pubg-surface border border-amber-400/60 p-5 shadow-card relative">
      <button id="closeBuyPackModalBtn" type="button" aria-label="Закрыть" class="absolute top-3.5 right-3.5 w-8 h-8 rounded-xl bg-slate-800 text-slate-300 hover:text-white flex items-center justify-center">
        ✕
      </button>

      <div class="flex items-center gap-2 mb-1">
        <span id="sbpMethodBadge" class="px-2 py-0.5 rounded-md bg-emerald-500/15 border border-emerald-400/35 text-emerald-300 text-[10px] font-black uppercase tracking-wider">СБП</span>
        <h3 class="text-lg font-black text-white">Оплата по СБП</h3>
      </div>
      <p class="text-xs text-slate-400 mb-3.5">Переведи сумму по СБП на номер ЮMoney и отправь заявку в бот. После проверки оплаты бот выдаст код или начислит билеты.</p>

      <div id="selectedPackSummary" class="p-3.5 rounded-2xl bg-pubg-card border border-pubg-border mb-3 space-y-1.5 text-xs">
        <div class="flex justify-between">
          <span class="text-slate-400">Способ оплаты:</span>
          <strong id="sbpMethodText" class="text-emerald-300">СБП</strong>
        </div>
        <div class="flex justify-between">
          <span class="text-slate-400">Пакет:</span>
          <strong id="packTicketsText" class="text-white">1 шт.</strong>
        </div>
        <div class="flex justify-between">
          <span class="text-slate-400">Сумма перевода СБП:</span>
          <strong id="packPriceText" class="text-amber-300 text-sm">100 ₽</strong>
        </div>
        <div class="pt-1.5 mt-1.5 border-t border-pubg-border/70 flex items-center justify-between gap-2">
          <div class="min-w-0">
            <div class="text-[10px] text-slate-400">Банк / кошелёк: <span id="sbpBankName" class="text-slate-200 font-bold">ЮMoney</span></div>
            <div id="sbpPhoneDisplay" class="text-xs font-mono font-extrabold text-cyan-300 select-all mt-0.5">79243429699</div>
            <div id="sbpRecipientDisplay" class="text-[10px] text-slate-400">Получатель: Данил А.</div>
          </div>
          <button id="copySbpPhoneBtn" type="button" class="px-2.5 py-1.5 rounded-lg bg-cyan-500/15 hover:bg-cyan-500/25 border border-cyan-400/35 text-cyan-300 text-[11px] font-bold shrink-0 active:scale-95 transition">
            Копировать
          </button>
        </div>
      </div>

      <div class="mb-3">
        <label for="paymentRefInput" class="block text-[11px] font-bold text-slate-300 mb-1">
          Время перевода / последние цифры отправителя:
        </label>
        <input id="paymentRefInput" type="text" placeholder="Например: перевод 100 ₽ в 12:45, карта *4821" class="w-full px-3 py-2 rounded-xl bg-slate-950 border border-pubg-border focus:border-amber-400 outline-none text-xs font-semibold text-white placeholder:text-slate-500" />
      </div>

      <div class="space-y-2">
        <button id="confirmOrderPackBtn" type="button" class="w-full py-3 px-4 rounded-xl bg-gradient-to-r from-amber-400 to-orange-500 hover:from-amber-300 hover:to-orange-400 text-slate-950 font-black text-xs uppercase tracking-wider active:scale-[0.98] transition">
          Оплатил по СБП • Отправить заявку в бот
        </button>
        <button id="demoAddPackBtn" type="button" class="w-full py-2.5 px-4 rounded-xl bg-slate-800 hover:bg-slate-700 border border-pubg-border text-emerald-300 font-bold text-xs uppercase tracking-wider active:scale-[0.98] transition">
          Тест без оплаты: начислить билеты
        </button>
      </div>
    </div>
  </div>

  <div id="winModal" class="fixed inset-0 z-40 hidden items-center justify-center p-4 bg-black/80 backdrop-blur-sm">
    <div class="modal-pop w-full max-w-[420px] rounded-3xl bg-gradient-to-b from-pubg-card to-pubg-surface border-2 border-amber-400/75 p-5 shadow-gold relative">
      <button id="closeWinModalBtn" type="button" aria-label="Закрыть" class="absolute top-3.5 right-3.5 w-8 h-8 rounded-xl bg-slate-800/90 text-slate-300 hover:text-white flex items-center justify-center">
        ✕
      </button>

      <div class="text-center">
        <span id="winRarityTag" class="inline-block px-3 py-1 rounded-full bg-amber-500/15 border border-amber-400/35 text-amber-300 text-[10px] font-extrabold uppercase tracking-wider mb-2">
          Поздравляем!
        </span>
        <h3 class="text-xl font-black text-white">Ты выиграл</h3>

        <div class="my-3.5 py-4 px-3 rounded-2xl bg-slate-950/90 border border-amber-500/35 flex items-center justify-center gap-3">
          <div class="w-11 h-11 rounded-xl bg-gradient-to-br from-amber-300 via-amber-500 to-orange-600 text-slate-950 font-black text-base flex items-center justify-center shadow-lg">
            UC
          </div>
          <div id="winPrizeDisplay" class="text-4xl font-black bg-gradient-to-r from-amber-200 via-amber-400 to-orange-400 bg-clip-text text-transparent">
            60 UC
          </div>
        </div>
      </div>

      <div class="space-y-3 text-left">
        <div>
          <label for="pubgIdInput" class="block text-xs font-bold text-slate-300 mb-1">
            Твой игровой ID в PUBG Mobile:
          </label>
          <input id="pubgIdInput" type="tel" inputmode="numeric" maxlength="14" placeholder="Например: 5123456789" class="w-full px-3.5 py-2.5 rounded-xl bg-slate-950 border border-pubg-border focus:border-amber-400 outline-none text-sm font-bold text-white placeholder:text-slate-500" />
        </div>

        <div class="p-3 rounded-xl bg-slate-950/80 border border-dashed border-amber-500/40">
          <div class="text-[10px] font-bold uppercase tracking-wider text-slate-400 mb-1">Готовая заявка на выдачу:</div>
          <div id="claimTicketPreview" class="text-xs font-mono font-bold text-amber-200 break-all">
            WIN-0000 | ID: не указан | Приз: 60 UC
          </div>
        </div>

        <div class="grid grid-cols-1 gap-2 pt-1">
          <button id="sendToBotBtn" type="button" class="w-full py-3 px-4 rounded-xl bg-gradient-to-r from-amber-400 to-orange-500 hover:from-amber-300 hover:to-orange-400 text-slate-950 font-black text-sm uppercase tracking-wide active:scale-[0.98] transition flex items-center justify-center gap-2">
            <span>Забрать приз / Отправить в бот</span>
          </button>

          <button id="copyTicketBtn" type="button" class="w-full py-2.5 px-4 rounded-xl bg-slate-800 hover:bg-slate-700 border border-pubg-border text-white font-bold text-xs uppercase tracking-wide active:scale-[0.98] transition">
            Скопировать заявку для админа
          </button>
        </div>
      </div>
    </div>
  </div>

  <div id="promoModal" class="fixed inset-0 z-40 hidden items-center justify-center p-4 bg-black/80 backdrop-blur-sm">
    <div class="modal-pop w-full max-w-[400px] rounded-3xl bg-pubg-surface border border-pubg-border p-5 shadow-card relative">
      <button id="closePromoModalBtn" type="button" aria-label="Закрыть" class="absolute top-3.5 right-3.5 w-8 h-8 rounded-xl bg-slate-800 text-slate-300 hover:text-white flex items-center justify-center">
        ✕
      </button>

      <h3 class="text-lg font-black text-white mb-1">Активация билетов</h3>
      <p class="text-xs text-slate-400 mb-4">Введи код пополнения от бота после оплаты по СБП или промокод канала MILONS.</p>

      <div class="flex gap-2 mb-3">
        <input id="promoCodeInput" type="text" placeholder="Например: PAY1-3 или MILONS" class="flex-1 px-3.5 py-2.5 rounded-xl bg-slate-950 border border-pubg-border focus:border-cyan-400 outline-none text-sm font-extrabold uppercase text-white placeholder:text-slate-500" />
        <button id="applyPromoBtn" type="button" class="px-4 py-2.5 rounded-xl bg-cyan-500 hover:bg-cyan-400 text-slate-950 font-black text-xs uppercase tracking-wider active:scale-95 transition">
          Активировать
        </button>
      </div>

      <div class="p-3 rounded-xl bg-pubg-card/80 border border-pubg-border/80 space-y-1.5 text-xs">
        <div class="font-bold text-slate-300">Подсказка по кодам:</div>
        <div class="text-[11px] text-slate-400">
          • Код пополнения с билетами: <strong class="text-cyan-300 font-mono">PAY1-3</strong>, <strong class="text-cyan-300 font-mono">PAY3-9</strong>, <strong class="text-cyan-300 font-mono">PAY5-15</strong>, <strong class="text-cyan-300 font-mono">PAY10-30</strong> (любой формат <span class="font-mono text-slate-200">PAY...-N</span>, где <span class="font-mono text-slate-200">N</span> — число билетов)
        </div>
        <div class="flex items-center justify-between text-slate-400 pt-1 border-t border-pubg-border/50">
          <span><strong class="text-amber-300 font-mono">MILONS</strong> — стартовый код</span>
          <span class="text-emerald-400 font-bold">+3 спина</span>
        </div>
        <div class="flex items-center justify-between text-slate-400">
          <span><strong class="text-cyan-300 font-mono">PUBG2026</strong> — сезонный код</span>
          <span class="text-emerald-400 font-bold">+5 спинов</span>
        </div>
      </div>
    </div>
  </div>

  <div id="adminModal" class="fixed inset-0 z-40 hidden items-center justify-center p-4 bg-black/80 backdrop-blur-sm">
    <div class="modal-pop w-full max-w-[430px] rounded-3xl bg-pubg-surface border border-amber-500/40 p-5 shadow-card relative max-h-[88vh] flex flex-col">
      <div class="flex items-center justify-between mb-3">
        <div>
          <h3 class="text-base font-black text-amber-300">Настройки шансов (Admin)</h3>
          <p class="text-[11px] text-slate-400">СБП • ЮMoney 79243429699 • Старт: 3 билета</p>
        </div>
        <button id="closeAdminModalBtn" type="button" aria-label="Закрыть" class="w-8 h-8 rounded-xl bg-slate-800 text-slate-300 hover:text-white flex items-center justify-center">
          ✕
        </button>
      </div>

      <div class="grid grid-cols-2 gap-2 mb-3">
        <button id="adminAddTicketsBtn" type="button" class="py-2 px-3 rounded-xl bg-emerald-500/15 hover:bg-emerald-500/25 border border-emerald-500/35 text-emerald-300 text-xs font-bold transition">
          +10 билетов (Демо)
        </button>
        <button id="adminResetWeightsBtn" type="button" class="py-2 px-3 rounded-xl bg-slate-800 hover:bg-slate-700 border border-pubg-border text-slate-200 text-xs font-bold transition">
          Сбросить шансы
        </button>
      </div>

      <div class="mb-3 p-2.5 rounded-xl bg-pubg-card border border-pubg-border">
        <label for="riggedSelect" class="block text-[11px] font-bold text-slate-300 mb-1">
          Гарантированный следующий дроп (1 спин):
        </label>
        <select id="riggedSelect" class="w-full px-3 py-2 rounded-lg bg-slate-950 border border-pubg-border text-xs font-bold text-amber-300 outline-none">
          <option value="-1">Случайно (по весам шансов)</option>
        </select>
      </div>

      <div id="adminWeightsContainer" class="flex-1 overflow-y-auto space-y-2 pr-1 no-scrollbar"></div>
    </div>
  </div>

  <div id="toastBox" class="fixed bottom-5 left-1/2 -translate-x-1/2 z-50 pointer-events-none opacity-0 translate-y-3 transition-all duration-250 px-4 py-2.5 rounded-xl bg-slate-900/95 border border-amber-400/50 text-amber-200 text-xs font-bold shadow-2xl text-center max-w-[90vw]"></div>

  <script>
    const BOT_USERNAME = 'Milonsusbot';
    const TICKET_BASE_PRICE = 100;
    const INITIAL_TICKETS = 3;

    const SBP_CONFIG = {
      method: 'СБП',
      phone: '79243429699',
      bank: 'ЮMoney',
      recipient: 'Данил А.',
    };

    const tg = window.Telegram && window.Telegram.WebApp ? window.Telegram.WebApp : null;

    if (tg) {
      try {
        tg.ready();
        tg.expand();
        if (typeof tg.setHeaderColor === 'function') tg.setHeaderColor('#080a0f');
        if (typeof tg.setBackgroundColor === 'function') tg.setBackgroundColor('#080a0f');
      } catch (e) {}
    }

    const DEFAULT_SEGMENTS = [
      { amount: 60,   label: '60 UC',   rarity: 'Базовый дроп',   weight: 28, bg1: '#161e2e', bg2: '#0f1522', accent: '#94a3b8' },
      { amount: 120,  label: '120 UC',  rarity: 'Редкий дроп',    weight: 16, bg1: '#15283c', bg2: '#0e1b29', accent: '#38bdf8' },
      { amount: 60,   label: '60 UC',   rarity: 'Базовый дроп',   weight: 24, bg1: '#1a2234', bg2: '#111724', accent: '#94a3b8' },
      { amount: 325,  label: '325 UC',  rarity: 'Эпический дроп', weight: 9,  bg1: '#271f3d', bg2: '#191429', accent: '#c084fc' },
      { amount: 180,  label: '180 UC',  rarity: 'Редкий дроп',    weight: 11, bg1: '#192a42', bg2: '#111c2e', accent: '#60a5fa' },
      { amount: 660,  label: '660 UC',  rarity: 'Легендарный',    weight: 4.5,bg1: '#3a2714', bg2: '#26190c', accent: '#fbbf24' },
      { amount: 60,   label: '60 UC',   rarity: 'Базовый дроп',   weight: 22, bg1: '#161e2e', bg2: '#0f1522', accent: '#94a3b8' },
      { amount: 1800, label: '1800 UC', rarity: 'Мифический',     weight: 1.5,bg1: '#492212', bg2: '#30150a', accent: '#f97316' },
      { amount: 325,  label: '325 UC',  rarity: 'Эпический дроп', weight: 7.5,bg1: '#271f3d', bg2: '#191429', accent: '#c084fc' },
      { amount: 2000, label: '2K UC',   rarity: 'МЕГА ДЖЕКПОТ',   weight: 1.0,bg1: '#572410', bg2: '#381508', accent: '#fde047' },
    ];

    const PROMO_CODES = {
      'MILONS': 3,
      'PUBG2026': 5,
      'UC2000': 2,
    };

    const STORAGE_KEY = 'milons_tma_uc_roulette_v2';

    const appState = {
      tickets: INITIAL_TICKETS,
      totalWon: 0,
      usedPromos: [],
      history: [],
      pubgId: '',
      muted: false,
      rotation: 0,
      isSpinning: false,
      riggedIndex: -1,
      currentClaim: null,
      selectedPack: { tickets: 1, price: TICKET_BASE_PRICE },
      segments: JSON.parse(JSON.stringify(DEFAULT_SEGMENTS)),
    };

    const rouletteCanvas = document.getElementById('rouletteCanvas');
    const ctx = rouletteCanvas.getContext('2d');
    const confettiCanvas = document.getElementById('confettiCanvas');
    const confettiCtx = confettiCanvas.getContext('2d');
    const wheelPointer = document.getElementById('wheelPointer');
    const mainSpinBtn = document.getElementById('mainSpinBtn');
    const mainSpinBtnText = document.getElementById('mainSpinBtnText');
    const centerWheelBtn = document.getElementById('centerWheelBtn');
    const ticketsCountEl = document.getElementById('ticketsCount');
    const totalWonHeaderEl = document.getElementById('totalWonHeader');
    const noTicketsHint = document.getElementById('noTicketsHint');
    const historyContainer = document.getElementById('historyContainer');
    const emptyHistoryText = document.getElementById('emptyHistoryText');
    const riggedBanner = document.getElementById('riggedBanner');
    const riggedPrizeLabel = document.getElementById('riggedPrizeLabel');

    const buyPackModal = document.getElementById('buyPackModal');
    const sbpMethodBadge = document.getElementById('sbpMethodBadge');
    const sbpMethodText = document.getElementById('sbpMethodText');
    const packTicketsText = document.getElementById('packTicketsText');
    const packPriceText = document.getElementById('packPriceText');
    const sbpBankName = document.getElementById('sbpBankName');
    const sbpPhoneDisplay = document.getElementById('sbpPhoneDisplay');
    const sbpRecipientDisplay = document.getElementById('sbpRecipientDisplay');
    const paymentRefInput = document.getElementById('paymentRefInput');

    const winModal = document.getElementById('winModal');
    const winPrizeDisplay = document.getElementById('winPrizeDisplay');
    const winRarityTag = document.getElementById('winRarityTag');
    const pubgIdInput = document.getElementById('pubgIdInput');
    const claimTicketPreview = document.getElementById('claimTicketPreview');
    const sendToBotBtn = document.getElementById('sendToBotBtn');
    const copyTicketBtn = document.getElementById('copyTicketBtn');

    const promoModal = document.getElementById('promoModal');
    const promoCodeInput = document.getElementById('promoCodeInput');

    const adminModal = document.getElementById('adminModal');
    const riggedSelect = document.getElementById('riggedSelect');
    const adminWeightsContainer = document.getElementById('adminWeightsContainer');

    function loadSavedState() {
      try {
        const raw = localStorage.getItem(STORAGE_KEY);
        if (!raw) {
          appState.tickets = INITIAL_TICKETS;
          return;
        }
        const parsed = JSON.parse(raw);
        if (typeof parsed.tickets === 'number') {
          appState.tickets = parsed.tickets;
        } else {
          appState.tickets = INITIAL_TICKETS;
        }
        if (typeof parsed.totalWon === 'number') appState.totalWon = parsed.totalWon;
        if (Array.isArray(parsed.usedPromos)) appState.usedPromos = parsed.usedPromos;
        if (Array.isArray(parsed.history)) appState.history = parsed.history;
        if (typeof parsed.pubgId === 'string') appState.pubgId = parsed.pubgId;
        if (typeof parsed.muted === 'boolean') appState.muted = parsed.muted;
      } catch (e) {
        appState.tickets = INITIAL_TICKETS;
      }
    }

    function saveState() {
      try {
        localStorage.setItem(STORAGE_KEY, JSON.stringify({
          tickets: appState.tickets,
          totalWon: appState.totalWon,
          usedPromos: appState.usedPromos,
          history: appState.history.slice(0, 50),
          pubgId: appState.pubgId,
          muted: appState.muted,
        }));
      } catch (e) {}
    }

    function addTicketsFromTopup(amount, labelText = 'Пополнение') {
      const cleanAmount = Math.max(0, Math.floor(Number(amount) || 0));
      if (cleanAmount <= 0) return;
      appState.tickets += cleanAmount;
      saveState();
      updateBalanceUI();
      triggerHaptic('notification', 'success');
      showToast(`${labelText}: +${cleanAmount} билетов!`);
    }

    function checkTopupParams() {
      const params = new URLSearchParams(window.location.search);
      const rawAdd = params.get('add_tickets') || params.get('topup') || params.get('tickets');
      const txCode = (params.get('code') || params.get('tx') || '').trim().toUpperCase();
      const startParam = (tg && tg.initDataUnsafe && tg.initDataUnsafe.start_param)
        ? String(tg.initDataUnsafe.start_param).trim().toUpperCase()
        : '';

      if (rawAdd) {
        const count = parseInt(rawAdd, 10);
        if (count > 0 && count <= 500) {
          if (txCode && appState.usedPromos.includes(txCode)) {
            showToast(`Код ${txCode} уже зачислен`);
          } else {
            if (txCode) appState.usedPromos.push(txCode);
            addTicketsFromTopup(count, 'Оплата подтверждена');
          }
          try {
            const cleanUrl = window.location.pathname + window.location.hash;
            window.history.replaceState({}, '', cleanUrl);
          } catch (e) {}
        }
      }

      if (startParam) {
        applyPromoCode(startParam, true);
      }
    }

    function initTelegramUserProfile() {
      const userNameEl = document.getElementById('userName');
      const userInitialsEl = document.getElementById('userInitials');
      const userAvatarImg = document.getElementById('userAvatarImg');
      const tgStatusBadge = document.getElementById('tgStatusBadge');

      const user = tg && tg.initDataUnsafe ? tg.initDataUnsafe.user : null;

      if (user) {
        const fullName = [user.first_name, user.last_name].filter(Boolean).join(' ') || user.username || 'Игрок Telegram';
        userNameEl.textContent = fullName;
        tgStatusBadge.textContent = user.username ? `@${user.username}` : 'TELEGRAM';

        const initials = ((user.first_name || 'I')[0] + (user.last_name ? user.last_name[0] : '')).toUpperCase();
        userInitialsEl.textContent = initials;

        if (user.photo_url) {
          userAvatarImg.src = user.photo_url;
          userAvatarImg.classList.remove('hidden');
          userInitialsEl.classList.add('hidden');
        }
      } else {
        userNameEl.textContent = 'Игрок MILONS';
        userInitialsEl.textContent = 'IM';
        tgStatusBadge.textContent = 'DEMO';
      }
    }

    function initSbpRequisitesUI() {
      sbpMethodBadge.textContent = SBP_CONFIG.method;
      sbpMethodText.textContent = SBP_CONFIG.method;
      sbpBankName.textContent = SBP_CONFIG.bank;
      sbpPhoneDisplay.textContent = SBP_CONFIG.phone;
      sbpRecipientDisplay.textContent = `Получатель: ${SBP_CONFIG.recipient}`;
    }

    function triggerHaptic(type, style = 'light') {
      if (!tg || !tg.HapticFeedback) return;
      try {
        if (type === 'impact') {
          tg.HapticFeedback.impactOccurred(style);
        } else if (type === 'notification') {
          tg.HapticFeedback.notificationOccurred(style);
        }
      } catch (e) {}
    }

    const AudioEngine = {
      ctx: null,
      getContext() {
        if (appState.muted) return null;
        if (!this.ctx) {
          const AC = window.AudioContext || window.webkitAudioContext;
          if (AC) this.ctx = new AC();
        }
        if (this.ctx && this.ctx.state === 'suspended') {
          this.ctx.resume().catch(() => {});
        }
        return this.ctx;
      },
      playTick(speedRatio = 1) {
        const ac = this.getContext();
        if (!ac) return;
        try {
          const now = ac.currentTime;
          const osc = ac.createOscillator();
          const gain = ac.createGain();
          osc.type = 'triangle';
          osc.frequency.setValueAtTime(540 + speedRatio * 240, now);
          osc.frequency.exponentialRampToValueAtTime(150, now + 0.04);

          gain.gain.setValueAtTime(0.075, now);
          gain.gain.exponentialRampToValueAtTime(0.001, now + 0.042);

          osc.connect(gain);
          gain.connect(ac.destination);
          osc.start(now);
          osc.stop(now + 0.045);
        } catch (e) {}
      },
      playWin(isJackpot = false) {
        const ac = this.getContext();
        if (!ac) return;
        try {
          const now = ac.currentTime;
          const chord = isJackpot
            ? [523.25, 659.25, 783.99, 1046.5, 1318.5, 1567.98]
            : [523.25, 659.25, 783.99, 1046.5];

          chord.forEach((freq, idx) => {
            const osc = ac.createOscillator();
            const gain = ac.createGain();
            const start = now + idx * 0.075;
            const dur = idx === chord.length - 1 ? 0.42 : 0.14;

            osc.type = idx === chord.length - 1 ? 'triangle' : 'sine';
            osc.frequency.setValueAtTime(freq, start);

            gain.gain.setValueAtTime(0.001, start);
            gain.gain.linearRampToValueAtTime(0.12, start + 0.02);
            gain.gain.exponentialRampToValueAtTime(0.001, start + dur);

            osc.connect(gain);
            gain.connect(ac.destination);
            osc.start(start);
            osc.stop(start + dur + 0.02);
          });
        } catch (e) {}
      }
    };

    let toastTimer = null;
    function showToast(msg) {
      const box = document.getElementById('toastBox');
      box.textContent = msg;
      box.classList.remove('opacity-0', 'translate-y-3');
      box.classList.add('opacity-100', 'translate-y-0');
      clearTimeout(toastTimer);
      toastTimer = setTimeout(() => {
        box.classList.remove('opacity-100', 'translate-y-0');
        box.classList.add('opacity-0', 'translate-y-3');
      }, 2400);
    }

    function resizeRouletteCanvas() {
      const rect = rouletteCanvas.getBoundingClientRect();
      const size = Math.max(220, Math.round(rect.width));
      const dpr = Math.min(window.devicePixelRatio || 1, 2);

      rouletteCanvas.width = size * dpr;
      rouletteCanvas.height = size * dpr;
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      drawRouletteWheel(appState.rotation);
    }

    function drawRouletteWheel(angle) {
      const dpr = Math.min(window.devicePixelRatio || 1, 2);
      const size = rouletteCanvas.width / dpr;
      if (!size) return;

      const cx = size / 2;
      const cy = size / 2;
      const outerR = size / 2 - 4;
      const innerR = Math.max(36, size * 0.135);
      const count = appState.segments.length;
      const arc = (Math.PI * 2) / count;

      ctx.clearRect(0, 0, size, size);

      ctx.beginPath();
      ctx.arc(cx, cy, outerR + 2, 0, Math.PI * 2);
      ctx.fillStyle = '#090d16';
      ctx.fill();

      for (let i = 0; i < count; i++) {
        const seg = appState.segments[i];
        const start = angle + i * arc - Math.PI / 2;
        const end = start + arc;

        const grad = ctx.createRadialGradient(cx, cy, innerR, cx, cy, outerR);
        grad.addColorStop(0, seg.bg2);
        grad.addColorStop(0.75, seg.bg1);
        grad.addColorStop(1, seg.bg2);

        ctx.beginPath();
        ctx.moveTo(cx, cy);
        ctx.arc(cx, cy, outerR, start, end);
        ctx.closePath();
        ctx.fillStyle = grad;
        ctx.fill();

        ctx.lineWidth = 1.6;
        ctx.strokeStyle = 'rgba(251, 191, 36, 0.25)';
        ctx.stroke();

        if (seg.amount >= 660) {
          ctx.save();
          ctx.beginPath();
          ctx.arc(cx, cy, outerR - 3, start + 0.03, end - 0.03);
          ctx.lineWidth = 3.5;
          ctx.strokeStyle = seg.accent;
          ctx.stroke();
          ctx.restore();
        }

        ctx.save();
        const mid = start + arc / 2;
        ctx.translate(cx, cy);
        ctx.rotate(mid);

        const textR = outerR * 0.68;
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';

        const fontSize = Math.max(11, Math.round(size * (seg.amount >= 1800 ? 0.043 : 0.039)));
        ctx.font = `900 ${fontSize}px Inter, system-ui, sans-serif`;
        ctx.fillStyle = seg.amount >= 660 ? '#fef08a' : '#f8fafc';
        ctx.shadowColor = 'rgba(0, 0, 0, 0.85)';
        ctx.shadowBlur = 5;
        ctx.fillText(seg.label, textR, -2);

        const subSize = Math.max(7, Math.round(size * 0.02));
        ctx.font = `800 ${subSize}px Inter, system-ui, sans-serif`;
        ctx.fillStyle = seg.accent;
        ctx.fillText(seg.amount >= 1800 ? 'TOP' : 'PUBG', textR, fontSize * 0.78);

        ctx.restore();
      }

      const dots = count * 2;
      for (let d = 0; d < dots; d++) {
        const a = angle + (d * Math.PI * 2) / dots - Math.PI / 2;
        const dx = cx + Math.cos(a) * (outerR - 2);
        const dy = cy + Math.sin(a) * (outerR - 2);
        ctx.beginPath();
        ctx.arc(dx, dy, Math.max(2, size * 0.006), 0, Math.PI * 2);
        ctx.fillStyle = d % 2 === 0 ? '#fde68a' : '#22d3ee';
        ctx.fill();
      }

      ctx.beginPath();
      ctx.arc(cx, cy, innerR, 0, Math.PI * 2);
      ctx.fillStyle = '#0a0e17';
      ctx.fill();
      ctx.lineWidth = 2.5;
      ctx.strokeStyle = 'rgba(245, 158, 11, 0.55)';
      ctx.stroke();
    }

    function selectWinningSegmentIndex() {
      if (appState.riggedIndex >= 0 && appState.riggedIndex < appState.segments.length) {
        const chosen = appState.riggedIndex;
        appState.riggedIndex = -1;
        riggedSelect.value = '-1';
        riggedBanner.classList.add('hidden');
        return chosen;
      }

      const totalWeight = appState.segments.reduce((sum, s) => sum + Math.max(0, Number(s.weight) || 0), 0);
      if (totalWeight <= 0) {
        return Math.floor(Math.random() * appState.segments.length);
      }

      let r = Math.random() * totalWeight;
      for (let i = 0; i < appState.segments.length; i++) {
        const w = Math.max(0, Number(appState.segments[i].weight) || 0);
        if (r < w) return i;
        r -= w;
      }
      return 0;
    }

    function startSpin() {
      if (appState.isSpinning) return;

      if (appState.tickets <= 0) {
        triggerHaptic('notification', 'error');
        showToast('Нет билетов! Оплати пакет по СБП (от 100 ₽) или введи код');
        openBuyPackModal(1, TICKET_BASE_PRICE);
        return;
      }

      appState.tickets -= 1;
      appState.isSpinning = true;
      updateBalanceUI();
      saveState();

      triggerHaptic('impact', 'medium');
      mainSpinBtn.disabled = true;
      centerWheelBtn.disabled = true;
      mainSpinBtnText.textContent = 'Крутится...';

      const targetIdx = selectWinningSegmentIndex();
      const count = appState.segments.length;
      const arc = (Math.PI * 2) / count;
      const twoPi = Math.PI * 2;

      const centerAngle = (targetIdx + 0.5) * arc;
      const jitter = (Math.random() - 0.5) * arc * 0.58;
      const currentMod = ((appState.rotation % twoPi) + twoPi) % twoPi;
      const targetMod = (((-centerAngle + jitter) % twoPi) + twoPi) % twoPi;

      let delta = targetMod - currentMod;
      if (delta < 0) delta += twoPi;

      const extraTurns = 6 + Math.floor(Math.random() * 2);
      const startRot = appState.rotation;
      const endRot = startRot + extraTurns * twoPi + delta;
      const duration = 4200;
      const startTime = performance.now();

      let lastTickStep = Math.floor(startRot / arc);
      const easeOutQuart = (t) => 1 - Math.pow(1 - t, 4);

      function step(now) {
        const elapsed = now - startTime;
        const progress = Math.min(1, elapsed / duration);
        const eased = easeOutQuart(progress);

        appState.rotation = startRot + (endRot - startRot) * eased;
        drawRouletteWheel(appState.rotation);

        const currentStep = Math.floor(appState.rotation / arc);
        if (currentStep !== lastTickStep) {
          lastTickStep = currentStep;
          AudioEngine.playTick(1 - progress * 0.5);
          triggerHaptic('impact', 'light');
          wheelPointer.classList.add('kick');
          setTimeout(() => wheelPointer.classList.remove('kick'), 75);
        }

        if (progress < 1) {
          requestAnimationFrame(step);
        } else {
          appState.rotation = endRot;
          drawRouletteWheel(appState.rotation);
          appState.isSpinning = false;
          mainSpinBtn.disabled = false;
          centerWheelBtn.disabled = false;
          updateBalanceUI();

          const prize = appState.segments[targetIdx];
          onPrizeWon(prize);
        }
      }

      requestAnimationFrame(step);
    }

    function onPrizeWon(prize) {
      const ticketCode = 'WIN-' + Math.random().toString(36).substring(2, 6).toUpperCase();
      const timeStr = new Date().toLocaleTimeString('ru-RU', { hour: '2-digit', minute: '2-digit' });

      appState.totalWon += prize.amount;
      const claimRecord = {
        code: ticketCode,
        amount: prize.amount,
        label: prize.label,
        rarity: prize.rarity,
        time: timeStr,
        pubgId: appState.pubgId || '',
      };

      appState.currentClaim = claimRecord;
      appState.history.unshift(claimRecord);
      saveState();

      updateBalanceUI();
      renderHistory();

      AudioEngine.playWin(prize.amount >= 660);
      triggerHaptic('notification', 'success');
      launchConfetti();

      openWinModal(claimRecord);
    }

    function updateBalanceUI() {
      ticketsCountEl.textContent = appState.tickets;
      totalWonHeaderEl.textContent = `${appState.totalWon.toLocaleString('ru-RU')} UC`;

      if (!appState.isSpinning) {
        if (appState.tickets > 0) {
          mainSpinBtnText.textContent = `Крутить за 1 билет (${TICKET_BASE_PRICE} ₽)`;
          noTicketsHint.classList.add('hidden');
        } else {
          mainSpinBtnText.textContent = `Купить билет по СБП (от ${TICKET_BASE_PRICE} ₽)`;
          noTicketsHint.classList.remove('hidden');
        }
      }
    }

    function renderHistory() {
      Array.from(historyContainer.querySelectorAll('.drop-row')).forEach((el) => el.remove());

      if (appState.history.length === 0) {
        emptyHistoryText.classList.remove('hidden');
        return;
      }

      emptyHistoryText.classList.add('hidden');
      const frag = document.createDocumentFragment();

      appState.history.slice(0, 25).forEach((item) => {
        const row = document.createElement('div');
        row.className = 'drop-row flex items-center justify-between gap-2 px-3 py-2 rounded-xl bg-pubg-card/90 border border-pubg-border/80 text-xs';
        const isHigh = item.amount >= 660;

        row.innerHTML = `
          <div class="min-w-0">
            <div class="font-extrabold ${isHigh ? 'text-amber-300' : 'text-white'} flex items-center gap-1.5">
              <span>+${item.amount} UC</span>
              <span class="text-[10px] font-mono px-1.5 py-0.5 rounded bg-slate-900 text-slate-300 border border-pubg-border">${item.code}</span>
            </div>
            <div class="text-[10px] text-slate-400 truncate">${item.rarity} • ${item.time}</div>
          </div>
          <button type="button" class="claim-again-btn px-2.5 py-1.5 rounded-lg bg-amber-500/15 hover:bg-amber-500/25 border border-amber-500/30 text-amber-300 text-[11px] font-bold shrink-0">
            Заявка
          </button>
        `;

        row.querySelector('.claim-again-btn').addEventListener('click', () => {
          appState.currentClaim = item;
          openWinModal(item);
        });

        frag.appendChild(row);
      });

      historyContainer.appendChild(frag);
    }

    function openBuyPackModal(tickets, price) {
      appState.selectedPack = { tickets, price };
      packTicketsText.textContent = `${tickets} шт.`;
      packPriceText.textContent = `${price} ₽`;
      paymentRefInput.value = '';
      buyPackModal.classList.remove('hidden');
      buyPackModal.classList.add('flex');
    }

    function closeBuyPackModal() {
      buyPackModal.classList.add('hidden');
      buyPackModal.classList.remove('flex');
    }

    function openBotWithText(text) {
      const url = `https://t.me/${BOT_USERNAME}?text=${encodeURIComponent(text)}`;
      if (tg && typeof tg.openTelegramLink === 'function') {
        tg.openTelegramLink(url);
      } else {
        window.open(url, '_blank', 'noopener,noreferrer');
      }
    }

    function openWinModal(claim) {
      winPrizeDisplay.textContent = `${claim.amount} UC`;
      winRarityTag.textContent = claim.rarity;
      pubgIdInput.value = appState.pubgId || '';
      updateClaimPreview();

      winModal.classList.remove('hidden');
      winModal.classList.add('flex');
    }

    function closeWinModal() {
      winModal.classList.add('hidden');
      winModal.classList.remove('flex');
    }

    function updateClaimPreview() {
      if (!appState.currentClaim) return;
      const cleanId = pubgIdInput.value.replace(/\D/g, '');
      pubgIdInput.value = cleanId;
      appState.pubgId = cleanId;
      saveState();

      const idText = cleanId.length >= 5 ? cleanId : 'не указан';
      claimTicketPreview.textContent = `${appState.currentClaim.code} | ID: ${idText} | Приз: ${appState.currentClaim.amount} UC`;
    }

    function copyTextFallback(text) {
      const ta = document.createElement('textarea');
      ta.value = text;
      ta.style.position = 'fixed';
      ta.style.opacity = '0';
      document.body.appendChild(ta);
      ta.select();
      try {
        document.execCommand('copy');
      } catch (e) {}
      document.body.removeChild(ta);
    }

    function handleSendOrClaimPrize() {
      if (!appState.currentClaim) return;
      const cleanId = pubgIdInput.value.replace(/\D/g, '');

      if (cleanId.length < 6) {
        triggerHaptic('notification', 'error');
        showToast('Введи корректный PUBG Mobile ID (минимум 6 цифр)');
        pubgIdInput.focus();
        return;
      }

      const ticketText = `${appState.currentClaim.code} | ID: ${cleanId} | Приз: ${appState.currentClaim.amount} UC`;
      copyTextFallback(ticketText);
      triggerHaptic('notification', 'success');

      if (tg && typeof tg.sendData === 'function' && tg.initData) {
        try {
          tg.sendData(JSON.stringify({
            action: 'claim_uc',
            ticket: appState.currentClaim.code,
            pubg_id: cleanId,
            uc_amount: appState.currentClaim.amount,
          }));
          return;
        } catch (e) {}
      }

      openBotWithText(`Заявка на приз: ${ticketText}`);
      showToast('Заявка скопирована и открыт бот');
      closeWinModal();
    }

    function openPromoModal() {
      promoCodeInput.value = '';
      promoModal.classList.remove('hidden');
      promoModal.classList.add('flex');
    }

    function closePromoModal() {
      promoModal.classList.add('hidden');
      promoModal.classList.remove('flex');
    }

    function applyPromoCode(rawCode, silentIfInvalid = false) {
      const code = (rawCode || promoCodeInput.value || '').trim().toUpperCase();
      if (!code) {
        if (!silentIfInvalid) showToast('Введи код');
        return;
      }

      if (appState.usedPromos.includes(code)) {
        triggerHaptic('notification', 'warning');
        showToast('Этот код уже активирован');
        return;
      }

      let bonus = PROMO_CODES[code];
      let label = `Код ${code}`;

      if (!bonus) {
        const payMatch = code.match(/^PAY[A-Z0-9]*-(\d{1,3})$/);
        if (payMatch) {
          const parsedCount = parseInt(payMatch[1], 10);
          if (parsedCount > 0 && parsedCount <= 200) {
            bonus = parsedCount;
            label = 'Пополнение подтверждено';
          }
        }
      }

      if (!bonus) {
        if (!silentIfInvalid) {
          triggerHaptic('notification', 'error');
          showToast('Неверный код');
        }
        return;
      }

      appState.usedPromos.push(code);
      addTicketsFromTopup(bonus, label);
      closePromoModal();
    }

    function renderAdminControls() {
      riggedSelect.innerHTML = '<option value="-1">Случайно (по весам шансов)</option>';
      appState.segments.forEach((seg, idx) => {
        const opt = document.createElement('option');
        opt.value = String(idx);
        opt.textContent = `Сектор #${idx + 1} — ${seg.label} (${seg.rarity})`;
        riggedSelect.appendChild(opt);
      });
      riggedSelect.value = String(appState.riggedIndex);

      const totalWeight = appState.segments.reduce((s, x) => s + Math.max(0, Number(x.weight) || 0), 0);
      adminWeightsContainer.innerHTML = '';

      appState.segments.forEach((seg, idx) => {
        const w = Math.max(0, Number(seg.weight) || 0);
        const pct = totalWeight > 0 ? ((w / totalWeight) * 100).toFixed(1) : '0.0';

        const card = document.createElement('div');
        card.className = 'p-2.5 rounded-xl bg-pubg-card border border-pubg-border flex flex-col gap-1.5';
        card.innerHTML = `
          <div class="flex items-center justify-between text-xs">
            <span class="font-bold text-white flex items-center gap-1.5">
              <span class="w-2 h-2 rounded-full" style="background:${seg.accent}"></span>
              #${idx + 1} ${seg.label}
            </span>
            <span class="font-bold text-amber-300">${pct}% <span class="text-slate-500 font-normal">(вес ${w})</span></span>
          </div>
          <input type="range" min="0" max="50" step="0.5" value="${w}" data-idx="${idx}" class="pubg-range w-full" />
        `;
        adminWeightsContainer.appendChild(card);
      });

      adminWeightsContainer.querySelectorAll('input[type="range"]').forEach((slider) => {
        slider.addEventListener('input', (e) => {
          const idx = Number(e.target.getAttribute('data-idx'));
          appState.segments[idx].weight = parseFloat(e.target.value) || 0;
          renderAdminControls();
        });
      });
    }

    let confettiParticles = [];
    let confettiAnimId = null;

    function launchConfetti() {
      confettiCanvas.width = window.innerWidth;
      confettiCanvas.height = window.innerHeight;
      const colors = ['#fbbf24', '#f59e0b', '#22d3ee', '#fde047', '#fb7185', '#34d399'];

      confettiParticles = Array.from({ length: 75 }, () => ({
        x: confettiCanvas.width / 2 + (Math.random() - 0.5) * 120,
        y: confettiCanvas.height * 0.42,
        vx: (Math.random() - 0.5) * 12,
        vy: -Math.random() * 11 - 4,
        size: Math.random() * 7 + 4,
        color: colors[Math.floor(Math.random() * colors.length)],
        rot: Math.random() * Math.PI * 2,
        vRot: (Math.random() - 0.5) * 0.25,
      }));

      cancelAnimationFrame(confettiAnimId);

      function animateConfetti() {
        confettiCtx.clearRect(0, 0, confettiCanvas.width, confettiCanvas.height);
        let active = 0;

        confettiParticles.forEach((p) => {
          p.x += p.vx;
          p.y += p.vy;
          p.vy += 0.35;
          p.vx *= 0.985;
          p.rot += p.vRot;

          if (p.y < confettiCanvas.height + 20) {
            active++;
            confettiCtx.save();
            confettiCtx.translate(p.x, p.y);
            confettiCtx.rotate(p.rot);
            confettiCtx.fillStyle = p.color;
            confettiCtx.fillRect(-p.size / 2, -p.size / 2, p.size, p.size * 0.6);
            confettiCtx.restore();
          }
        });

        if (active > 0) {
          confettiAnimId = requestAnimationFrame(animateConfetti);
        } else {
          confettiCtx.clearRect(0, 0, confettiCanvas.width, confettiCanvas.height);
        }
      }

      confettiAnimId = requestAnimationFrame(animateConfetti);
    }

    function updateSoundIcon() {
      document.getElementById('iconSoundOn').classList.toggle('hidden', appState.muted);
      document.getElementById('iconSoundOff').classList.toggle('hidden', !appState.muted);
    }

    function setupEvents() {
      mainSpinBtn.addEventListener('click', startSpin);
      centerWheelBtn.addEventListener('click', startSpin);

      document.querySelectorAll('.buy-pack-btn').forEach((btn) => {
        btn.addEventListener('click', () => {
          const tickets = Number(btn.getAttribute('data-pack-tickets')) || 1;
          const price = Number(btn.getAttribute('data-pack-price')) || TICKET_BASE_PRICE;
          openBuyPackModal(tickets, price);
        });
      });

      document.getElementById('copySbpPhoneBtn').addEventListener('click', () => {
        copyTextFallback(SBP_CONFIG.phone);
        triggerHaptic('notification', 'success');
        showToast('Номер СБП 79243429699 скопирован');
      });

      document.getElementById('closeBuyPackModalBtn').addEventListener('click', closeBuyPackModal);
      document.getElementById('confirmOrderPackBtn').addEventListener('click', () => {
        const { tickets, price } = appState.selectedPack;
        const refText = (paymentRefInput.value || '').trim();
        const user = tg && tg.initDataUnsafe ? tg.initDataUnsafe.user : null;
        const buyer = user
          ? `${[user.first_name, user.last_name].filter(Boolean).join(' ') || 'Игрок'}${user.username ? ` (@${user.username})` : ''} [ID:${user.id}]`
          : 'Игрок';
        const msg = `Оплата ${SBP_CONFIG.method} (${SBP_CONFIG.bank} ${SBP_CONFIG.phone}): пакет ${tickets} билетов на ${price} ₽${refText ? ` | Детали: ${refText}` : ''} | ${buyer}`;
        copyTextFallback(msg);
        openBotWithText(msg);
        closeBuyPackModal();
        showToast('Заявка СБП скопирована и открыт бот');
      });
      document.getElementById('demoAddPackBtn').addEventListener('click', () => {
        const { tickets } = appState.selectedPack;
        addTicketsFromTopup(tickets, 'Тест зачисления');
        closeBuyPackModal();
      });

      document.getElementById('soundToggleBtn').addEventListener('click', () => {
        appState.muted = !appState.muted;
        updateSoundIcon();
        saveState();
        if (!appState.muted) AudioEngine.playTick(1);
        showToast(appState.muted ? 'Звук выключен' : 'Звук включён');
      });

      document.getElementById('openPromoBtn').addEventListener('click', openPromoModal);
      document.getElementById('closePromoModalBtn').addEventListener('click', closePromoModal);
      document.getElementById('applyPromoBtn').addEventListener('click', () => applyPromoCode());
      document.querySelectorAll('[data-quick-code]').forEach((btn) => {
        btn.addEventListener('click', () => {
          openPromoModal();
          promoCodeInput.value = btn.getAttribute('data-quick-code');
        });
      });

      document.getElementById('closeWinModalBtn').addEventListener('click', closeWinModal);
      pubgIdInput.addEventListener('input', updateClaimPreview);
      sendToBotBtn.addEventListener('click', handleSendOrClaimPrize);
      copyTicketBtn.addEventListener('click', () => {
        updateClaimPreview();
        copyTextFallback(claimTicketPreview.textContent);
        triggerHaptic('notification', 'success');
        showToast('Заявка скопирована в буфер обмена');
      });

      document.getElementById('clearHistoryBtn').addEventListener('click', () => {
        appState.history = [];
        saveState();
        renderHistory();
        showToast('История очищена');
      });

      document.getElementById('openAdminBtn').addEventListener('click', () => {
        renderAdminControls();
        adminModal.classList.remove('hidden');
        adminModal.classList.add('flex');
      });
      document.getElementById('closeAdminModalBtn').addEventListener('click', () => {
        adminModal.classList.add('hidden');
        adminModal.classList.remove('flex');
      });
      document.getElementById('adminAddTicketsBtn').addEventListener('click', () => {
        addTicketsFromTopup(10, 'Админ-тест');
      });
      document.getElementById('adminResetWeightsBtn').addEventListener('click', () => {
        appState.segments = JSON.parse(JSON.stringify(DEFAULT_SEGMENTS));
        appState.riggedIndex = -1;
        riggedBanner.classList.add('hidden');
        renderAdminControls();
        showToast('Шансы сброшены по умолчанию');
      });
      riggedSelect.addEventListener('change', (e) => {
        const val = parseInt(e.target.value, 10);
        appState.riggedIndex = val;
        if (val >= 0) {
          riggedPrizeLabel.textContent = appState.segments[val].label;
          riggedBanner.classList.remove('hidden');
        } else {
          riggedBanner.classList.add('hidden');
        }
      });

      window.addEventListener('resize', resizeRouletteCanvas);
    }

    window.addEventListener('DOMContentLoaded', () => {
      loadSavedState();
      initTelegramUserProfile();
      initSbpRequisitesUI();
      updateSoundIcon();
      updateBalanceUI();
      renderHistory();
      setupEvents();
      resizeRouletteCanvas();
      checkTopupParams();
    });
  </script>
</body>
</html>
"""


def ensure_web_file():
    if not os.path.exists("index.html"):
        with open("index.html", "w", encoding="utf-8") as f:
            f.write(INDEX_HTML)


def main_menu() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="Открыть UC Рулетку",
                    web_app=WebAppInfo(url=WEBAPP_URL),
                )
            ],
            [
                InlineKeyboardButton(text="1 билет • 100 ₽", callback_data="buy:1:100"),
                InlineKeyboardButton(text="3 билета • 270 ₽", callback_data="buy:3:270"),
            ],
            [
                InlineKeyboardButton(text="5 билетов • 425 ₽", callback_data="buy:5:425"),
                InlineKeyboardButton(text="10 билетов • 800 ₽", callback_data="buy:10:800"),
            ],
        ]
    )


@dp.message(CommandStart())
async def cmd_start(message: Message):
    await message.answer(
        f"Привет, {message.from_user.first_name}! Это **MILONS UC Roulette**.\n\n"
        f"• Старт в игре: **{INITIAL_TICKETS} билета**\n"
        f"• Оплата: **{SBP_BANK} / СБП** на номер `{SBP_PHONE}`\n\n"
        f"Жми кнопку ниже, чтобы открыть рулетку или оформить билеты.",
        reply_markup=main_menu(),
        parse_mode="Markdown",
    )


@dp.callback_query(F.data.startswith("buy:"))
async def on_buy_click(callback: CallbackQuery):
    _, tickets_s, price_s = callback.data.split(":")
    tickets = int(tickets_s)
    price = int(price_s)
    order_id = f"TX{uuid.uuid4().hex[:6].upper()}"

    cur.execute(
        "INSERT INTO orders (order_id, user_id, username, tickets, price, status) VALUES (?, ?, ?, ?, ?, ?)",
        (order_id, callback.from_user.id, callback.from_user.username or "", tickets, price, "pending"),
    )
    conn.commit()

    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="Я оплатил, отправить на проверку",
                    callback_data=f"sent:{order_id}",
                )
            ]
        ]
    )

    await callback.message.answer(
        f"Заявка `{order_id}` на **{tickets} билетов** (**{price} ₽**):\n"
        f"1. Переведи **{price} ₽** по **СБП / {SBP_BANK}** на `{SBP_PHONE}`\n"
        f"2. Нажми кнопку **«Я оплатил, отправить на проверку»** ниже",
        reply_markup=kb,
        parse_mode="Markdown",
    )
    await callback.answer()


@dp.callback_query(F.data.startswith("sent:"))
async def on_paid_sent(callback: CallbackQuery):
    order_id = callback.data.split(":", 1)[1]
    row = cur.execute(
        "SELECT user_id, username, tickets, price, status FROM orders WHERE order_id = ?",
        (order_id,),
    ).fetchone()

    if not row:
        await callback.answer("Заявка не найдена", show_alert=True)
        return

    user_id, username, tickets, price, status = row
    if status != "pending":
        await callback.answer("Эта заявка уже обработана", show_alert=True)
        return

    user_label = f"@{username}" if username else f"ID {user_id}"
    admin_kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=f"Выдать +{tickets} бил.",
                    callback_data=f"ok:{order_id}",
                ),
                InlineKeyboardButton(
                    text="Отклонить",
                    callback_data=f"no:{order_id}",
                ),
            ]
        ]
    )

    await bot.send_message(
        ADMIN_ID,
        f"Оплата по заявке `{order_id}`\n"
        f"Игрок: {user_label} (`{user_id}`)\n"
        f"Пакет: **{tickets} билетов** — **{price} ₽**\n"
        f"Реквизиты: {SBP_BANK} / СБП `{SBP_PHONE}`",
        reply_markup=admin_kb,
        parse_mode="Markdown",
    )

    await callback.message.edit_text(
        f"Заявка `{order_id}` отправлена админу. Ожидай подтверждения перевода.",
        parse_mode="Markdown",
    )
    await callback.answer("Отправлено админу")


@dp.callback_query(F.data.startswith("ok:"))
async def on_admin_ok(callback: CallbackQuery):
    if callback.from_user.id != ADMIN_ID:
        await callback.answer("Только для админа", show_alert=True)
        return

    order_id = callback.data.split(":", 1)[1]
    row = cur.execute(
        "SELECT user_id, tickets, status FROM orders WHERE order_id = ?",
        (order_id,),
    ).fetchone()

    if not row:
        await callback.answer("Заявка не найдена", show_alert=True)
        return

    user_id, tickets, status = row
    if status == "approved":
        await callback.answer("Уже подтверждено", show_alert=True)
        return

    cur.execute("UPDATE orders SET status = 'approved' WHERE order_id = ?", (order_id,))
    conn.commit()

    topup_url = f"{WEBAPP_URL}/?add_tickets={tickets}&code={order_id}"
    promo_code = f"PAY{order_id[2:]}-{tickets}"

    await bot.send_message(
        user_id,
        f"Оплата `{order_id}` подтверждена! Тебе доступно **+{tickets} билетов**.\n\n"
        f"Нажми кнопку ниже, чтобы открыть рулетку с начисленными билетами, либо введи код `{promo_code}` в игре.",
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(
            inline_keyboard=[
                [
                    InlineKeyboardButton(
                        text=f"Открыть игру (+{tickets} бил.)",
                        web_app=WebAppInfo(url=topup_url),
                    )
                ]
            ]
        ),
    )

    await callback.message.edit_text(
        callback.message.text + f"\n\n✅ Выдано. Код: `{promo_code}`",
        parse_mode="Markdown",
    )
    await callback.answer("Билеты выданы")


@dp.callback_query(F.data.startswith("no:"))
async def on_admin_no(callback: CallbackQuery):
    if callback.from_user.id != ADMIN_ID:
        await callback.answer("Только для админа", show_alert=True)
        return

    order_id = callback.data.split(":", 1)[1]
    row = cur.execute(
        "SELECT user_id, status FROM orders WHERE order_id = ?",
        (order_id,),
    ).fetchone()

    if not row:
        await callback.answer("Заявка не найдена", show_alert=True)
        return

    user_id, status = row
    if status != "pending":
        await callback.answer("Уже обработано", show_alert=True)
        return

    cur.execute("UPDATE orders SET status = 'rejected' WHERE order_id = ?", (order_id,))
    conn.commit()

    await bot.send_message(
        user_id,
        f"Платёж по заявке `{order_id}` не найден. Проверь перевод на `{SBP_PHONE}` ({SBP_BANK} / СБП) и напиши в бот.",
        parse_mode="Markdown",
    )

    await callback.message.edit_text(callback.message.text + "\n\n❌ Отклонено")
    await callback.answer("Отклонено")


@dp.message(F.web_app_data)
async def on_webapp_data(message: Message):
    raw = message.web_app_data.data
    try:
        data = json.loads(raw)
        text_out = (
            f"Заявка на выигрыш из Mini App:\n"
            f"Игрок: @{message.from_user.username or message.from_user.id} (`{message.from_user.id}`)\n"
            f"Код: `{data.get('ticket')}`\n"
            f"PUBG ID: `{data.get('pubg_id')}`\n"
            f"Приз: **{data.get('uc_amount')} UC**"
        )
    except Exception:
        text_out = f"Данные из Mini App от `{message.from_user.id}`:\n`{raw}`"

    await bot.send_message(ADMIN_ID, text_out, parse_mode="Markdown")
    await message.answer("Заявка на выигрыш отправлена! Ожидай выдачи UC.")


@dp.message(F.text)
async def on_text(message: Message):
    txt = message.text.strip()
    user_tag = f"@{message.from_user.username}" if message.from_user.username else f"ID {message.from_user.id}"

    if txt.startswith("WIN-") or "Заявка на приз:" in txt or txt.startswith("Оплата СБП"):
        await bot.send_message(
            ADMIN_ID,
            f"От {user_tag} (`{message.from_user.id}`):\n\n{txt}",
            parse_mode="Markdown",
        )
        await message.answer("Принято и передано администратору.")
    else:
        await message.answer(
            "Выбери действие в меню ниже:",
            reply_markup=main_menu(),
        )


async def main():
    ensure_web_file()
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
