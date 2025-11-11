#!/usr/bin/env python3
"""
Детальная статистика по ордерам
"""
import json
import os
from datetime import datetime, timedelta
from collections import defaultdict


def load_orders(filename="orders_history.json"):
    """Загружает историю ордеров"""
    if os.path.exists(filename):
        with open(filename, 'r', encoding='utf-8') as f:
            return json.load(f)
    return []


def get_today_orders(orders):
    """Возвращает ордера за сегодня"""
    today = datetime.now().date()
    today_orders = []
    
    for order in orders:
        created_at = order.get("created_at")
        if created_at:
            try:
                order_date = datetime.fromisoformat(created_at).date()
                if order_date == today:
                    today_orders.append(order)
            except:
                pass
    
    return today_orders


def show_detailed_statistics():
    """Показывает детальную статистику"""
    print("="*80)
    print("📊 ДЕТАЛЬНАЯ СТАТИСТИКА ОРДЕРОВ")
    print("="*80)
    
    orders = load_orders()
    
    if not orders:
        print("\n❌ История ордеров пуста\n")
        return
    
    # Статистика за всё время
    print(f"\n{'='*80}")
    print("📈 СТАТИСТИКА ЗА ВСЁ ВРЕМЯ")
    print(f"{'='*80}")
    
    total = len(orders)
    open_orders = [o for o in orders if o.get("status") == "open"]
    
    # TP ордера - все с префиксом "tp"
    tp_orders = [o for o in orders if o.get("status", "").startswith("tp")]
    tp1_orders = [o for o in orders if o.get("status") == "tp1_hit"]
    tp2_orders = [o for o in orders if o.get("status") == "tp2_hit"]
    tp3_orders = [o for o in orders if o.get("status") == "tp3_hit"]
    
    sl_orders = [o for o in orders if o.get("status") == "sl_hit"]
    closed_orders = [o for o in orders if o.get("status") == "closed"]
    cancelled_orders = [o for o in orders if o.get("status") == "cancelled"]
    
    print(f"\n📊 Всего ордеров: {total}")
    print(f"   🔓 Открытых: {len(open_orders)}")
    print(f"   ✅ Закрытых: {len(closed_orders)}")
    print(f"   🎯 Тейк-профит сработал: {len(tp_orders)}")
    if tp1_orders:
        print(f"      - TP1: {len(tp1_orders)}")
    if tp2_orders:
        print(f"      - TP2: {len(tp2_orders)}")
    if tp3_orders:
        print(f"      - TP3: {len(tp3_orders)}")
    print(f"   🛑 Стоп-лосс сработал: {len(sl_orders)}")
    print(f"   ❌ Отменено: {len(cancelled_orders)}")
    
    # PnL
    total_pnl = sum([o.get("pnl", 0) for o in orders if o.get("pnl")])
    winning_trades = [o for o in orders if o.get("pnl", 0) > 0]
    losing_trades = [o for o in orders if o.get("pnl", 0) < 0]
    
    if total_pnl != 0 or winning_trades or losing_trades:
        print(f"\n💰 P&L:")
        print(f"   Общий: {total_pnl:+.2f} USDT")
        if winning_trades:
            print(f"   ✅ Прибыльных: {len(winning_trades)}")
        if losing_trades:
            print(f"   ❌ Убыточных: {len(losing_trades)}")
    
    # Открытые и частично закрытые ордера
    active_orders = [o for o in orders if o.get("status") in ["open", "tp1_hit", "tp2_hit", "tp3_hit"]]
    
    if active_orders:
        print(f"\n{'='*80}")
        print("🔓 АКТИВНЫЕ ОРДЕРА (открытые и частично закрытые)")
        print(f"{'='*80}")
        
        for order in active_orders:
            symbol = order.get("symbol")
            side = order.get("side")
            qty = order.get("qty")
            entry_price = order.get("entry_price")
            leverage = order.get("leverage")
            created = order.get("created_at", "")
            
            try:
                created_dt = datetime.fromisoformat(created)
                created_str = created_dt.strftime("%d.%m %H:%M")
            except:
                created_str = "N/A"
            
            # Статус
            status = order.get("status")
            status_emoji = "🔓"
            if status == "tp1_hit":
                status_emoji = "🎯"
            elif status == "tp2_hit":
                status_emoji = "🎯🎯"
            elif status == "tp3_hit":
                status_emoji = "🎯🎯🎯"
            
            print(f"\n{status_emoji} {symbol}")
            print(f"   Направление: {side}")
            print(f"   Размер: {qty}")
            print(f"   Цена входа: ${entry_price:.4f}")
            print(f"   Плечо: x{leverage}")
            print(f"   Открыт: {created_str}")
            
            # Показываем достигнутые TP
            tp_hits = order.get("tp_hits", [])
            if tp_hits:
                print(f"   ✅ Достигнутые тейк-профиты:")
                for tp_hit in tp_hits:
                    tp_num = tp_hit.get("tp_number")
                    tp_price = tp_hit.get("price")
                    tp_time = tp_hit.get("hit_at", "")
                    try:
                        tp_dt = datetime.fromisoformat(tp_time)
                        tp_str = tp_dt.strftime("%d.%m %H:%M")
                    except:
                        tp_str = "N/A"
                    print(f"      🎯 TP{tp_num}: ${tp_price:.4f} ({tp_str})")
            
            # Тейк-профиты (оставшиеся)
            tps = order.get("take_profits", [])
            if tps:
                hit_numbers = [h.get("tp_number") for h in tp_hits]
                remaining_tps = [(i+1, tp) for i, tp in enumerate(tps) if (i+1) not in hit_numbers]
                if remaining_tps:
                    print(f"   📍 Оставшиеся тейк-профиты:")
                    for tp_num, tp in remaining_tps:
                        print(f"      TP{tp_num}: ${tp:.4f}")
            
            # Стоп-лосс
            sl = order.get("stop_loss")
            if sl:
                print(f"   🛑 Стоп-лосс: ${sl:.4f}")
    
    # Статистика за сегодня
    today_orders = get_today_orders(orders)
    
    print(f"\n{'='*80}")
    print(f"📅 СТАТИСТИКА ЗА СЕГОДНЯ ({datetime.now().strftime('%d.%m.%Y')})")
    print(f"{'='*80}")
    
    if not today_orders:
        print("\n❌ Сегодня ордеров не было\n")
    else:
        today_total = len(today_orders)
        today_open = [o for o in today_orders if o.get("status") == "open"]
        today_tp = [o for o in today_orders if o.get("status", "").startswith("tp")]
        today_tp1 = [o for o in today_orders if o.get("status") == "tp1_hit"]
        today_tp2 = [o for o in today_orders if o.get("status") == "tp2_hit"]
        today_tp3 = [o for o in today_orders if o.get("status") == "tp3_hit"]
        today_sl = [o for o in today_orders if o.get("status") == "sl_hit"]
        today_closed = [o for o in today_orders if o.get("status") == "closed"]
        
        print(f"\n📊 Всего ордеров сегодня: {today_total}")
        print(f"   🔓 Открытых: {len(today_open)}")
        print(f"   ✅ Закрытых: {len(today_closed)}")
        print(f"   🎯 Тейк-профит достигнут: {len(today_tp)}")
        if today_tp1:
            print(f"      - TP1: {len(today_tp1)}")
        if today_tp2:
            print(f"      - TP2: {len(today_tp2)}")
        if today_tp3:
            print(f"      - TP3: {len(today_tp3)}")
        print(f"   🛑 Стоп-лосс: {len(today_sl)}")
        
        # PnL за сегодня
        today_pnl = sum([o.get("pnl", 0) for o in today_orders if o.get("pnl")])
        if today_pnl != 0:
            print(f"\n💰 P&L за сегодня: {today_pnl:+.2f} USDT")
        
        # Детали по закрытым ордерам за сегодня
        today_finished = [o for o in today_orders if o.get("status") in ["tp_hit", "sl_hit", "closed"]]
        
        if today_finished:
            print(f"\n{'='*80}")
            print("📋 ЗАКРЫТЫЕ ОРДЕРА ЗА СЕГОДНЯ")
            print(f"{'='*80}")
            
            for order in today_finished:
                symbol = order.get("symbol")
                side = order.get("side")
                status = order.get("status")
                entry = order.get("entry_price")
                exit_price = order.get("exit_price")
                pnl = order.get("pnl", 0)
                
                status_emoji = {
                    "tp_hit": "🎯",
                    "sl_hit": "🛑",
                    "closed": "✅"
                }
                
                status_text = {
                    "tp_hit": "Тейк-профит",
                    "sl_hit": "Стоп-лосс",
                    "closed": "Закрыт"
                }
                
                print(f"\n{status_emoji.get(status, '📊')} {symbol} - {status_text.get(status, status)}")
                print(f"   Направление: {side}")
                print(f"   Вход: ${entry:.4f}")
                if exit_price:
                    print(f"   Выход: ${exit_price:.4f}")
                if pnl:
                    print(f"   P&L: {pnl:+.2f} USDT")
    
    # Статистика по символам
    symbols_stats = defaultdict(lambda: {"count": 0, "tp": 0, "sl": 0, "pnl": 0})
    
    for order in orders:
        symbol = order.get("symbol")
        status = order.get("status")
        pnl = order.get("pnl", 0)
        
        symbols_stats[symbol]["count"] += 1
        symbols_stats[symbol]["pnl"] += pnl
        
        if status == "tp_hit":
            symbols_stats[symbol]["tp"] += 1
        elif status == "sl_hit":
            symbols_stats[symbol]["sl"] += 1
    
    if len(symbols_stats) > 0:
        print(f"\n{'='*80}")
        print("📊 СТАТИСТИКА ПО СИМВОЛАМ")
        print(f"{'='*80}\n")
        
        for symbol, stats in sorted(symbols_stats.items()):
            print(f"{symbol}:")
            print(f"   Ордеров: {stats['count']}")
            if stats['tp'] > 0:
                print(f"   🎯 TP: {stats['tp']}")
            if stats['sl'] > 0:
                print(f"   🛑 SL: {stats['sl']}")
            if stats['pnl'] != 0:
                print(f"   P&L: {stats['pnl']:+.2f} USDT")
            print()
    
    print("="*80)


if __name__ == "__main__":
    try:
        show_detailed_statistics()
    except Exception as e:
        print(f"\n❌ Ошибка: {e}")
        import traceback
        traceback.print_exc()

