"""
Анализ последних N сигналов с проверкой их результативности
"""
import json
from bybit_integration import BybitPriceChecker
from datetime import datetime

def analyze_last_signals(count=5):
    """Анализирует последние N сигналов"""
    
    # Читаем все сигналы
    try:
        with open('signals.json', 'r', encoding='utf-8') as f:
            signals = json.load(f)
    except FileNotFoundError:
        print("❌ Файл signals.json не найден")
        return
    
    if not signals:
        print("❌ Нет сигналов в signals.json")
        return
    
    # Берем последние N сигналов
    signals_to_analyze = signals[:min(count, len(signals))]
    
    print("="*100)
    print(f"🔍 АНАЛИЗ ПОСЛЕДНИХ {len(signals_to_analyze)} СИГНАЛОВ")
    print("="*100)
    
    checker = BybitPriceChecker()
    results = []
    
    for idx, signal in enumerate(signals_to_analyze, 1):
        print(f"\n{'='*100}")
        print(f"📊 СИГНАЛ #{idx}: {signal['ticker']} {signal['direction']} {signal['leverage']}x")
        print(f"🕐 Время: {signal['date']}")
        print("="*100)
        
        # Получаем историческую цену
        historical = checker.get_historical_price(signal['ticker'], signal['date'])
        
        if not historical["success"]:
            print(f"❌ Ошибка получения исторической цены: {historical.get('error')}")
            results.append({
                'signal': signal,
                'status': 'error',
                'reason': 'Не удалось получить историческую цену'
            })
            continue
        
        entry_price = historical['close']
        print(f"💰 Цена входа: ${entry_price:.4f}")
        
        # Получаем текущую цену
        current = checker.get_current_price(signal['ticker'])
        
        if not current["success"]:
            print(f"❌ Ошибка получения текущей цены: {current.get('error')}")
            results.append({
                'signal': signal,
                'status': 'error',
                'reason': 'Не удалось получить текущую цену'
            })
            continue
        
        current_price = current['last_price']
        print(f"💹 Текущая цена: ${current_price:.4f}")
        
        # Анализируем результат
        take_profits = signal['take_profits']
        stop_loss = signal['stop_loss']
        direction = signal['direction']
        leverage = signal['leverage']
        
        # Проверяем достижение целей
        if direction == "LONG":
            price_change_pct = ((current_price - entry_price) / entry_price) * 100
            profit_with_leverage = price_change_pct * leverage
            
            # Проверяем стоп-лосс
            if current_price <= stop_loss:
                loss_pct = ((stop_loss - entry_price) / entry_price) * 100 * leverage
                print(f"❌ СТОП-ЛОСС сработал! Убыток: {loss_pct:.2f}%")
                print(f"   Текущая цена ${current_price:.4f} <= SL ${stop_loss:.4f}")
                results.append({
                    'signal': signal,
                    'status': 'loss',
                    'entry': entry_price,
                    'current': current_price,
                    'profit_pct': loss_pct
                })
                continue
            
            # Проверяем тейк-профиты
            tps_reached = [tp for tp in take_profits if current_price >= tp]
            
            if tps_reached:
                tp_reached = len(tps_reached)
                highest_tp = max(tps_reached)
                profit_pct = ((highest_tp - entry_price) / entry_price) * 100 * leverage
                print(f"✅ ПРОФИТ! Достигнуто TP{tp_reached}: ${highest_tp:.4f}")
                print(f"   Прибыль: +{profit_pct:.2f}% (с плечом {leverage}x)")
                results.append({
                    'signal': signal,
                    'status': 'profit',
                    'entry': entry_price,
                    'current': current_price,
                    'tp_reached': tp_reached,
                    'profit_pct': profit_pct
                })
            else:
                print(f"⏳ В ПРОЦЕССЕ: {price_change_pct:+.2f}% (x{leverage} = {profit_with_leverage:+.2f}%)")
                print(f"   До TP1 (${take_profits[0]:.4f}): {((take_profits[0] - current_price) / current_price * 100):.2f}%")
                results.append({
                    'signal': signal,
                    'status': 'pending',
                    'entry': entry_price,
                    'current': current_price,
                    'profit_pct': profit_with_leverage
                })
        
        else:  # SHORT
            price_change_pct = ((entry_price - current_price) / entry_price) * 100
            profit_with_leverage = price_change_pct * leverage
            
            # Проверяем стоп-лосс
            if current_price >= stop_loss:
                loss_pct = ((entry_price - stop_loss) / entry_price) * 100 * leverage
                print(f"❌ СТОП-ЛОСС сработал! Убыток: -{loss_pct:.2f}%")
                print(f"   Текущая цена ${current_price:.4f} >= SL ${stop_loss:.4f}")
                results.append({
                    'signal': signal,
                    'status': 'loss',
                    'entry': entry_price,
                    'current': current_price,
                    'profit_pct': -loss_pct
                })
                continue
            
            # Проверяем тейк-профиты
            tps_reached = [tp for tp in take_profits if current_price <= tp]
            
            if tps_reached:
                tp_reached = len(tps_reached)
                highest_tp = min(tps_reached)
                profit_pct = ((entry_price - highest_tp) / entry_price) * 100 * leverage
                print(f"✅ ПРОФИТ! Достигнуто TP{tp_reached}: ${highest_tp:.4f}")
                print(f"   Прибыль: +{profit_pct:.2f}% (с плечом {leverage}x)")
                results.append({
                    'signal': signal,
                    'status': 'profit',
                    'entry': entry_price,
                    'current': current_price,
                    'tp_reached': tp_reached,
                    'profit_pct': profit_pct
                })
            else:
                print(f"⏳ В ПРОЦЕССЕ: {price_change_pct:+.2f}% (x{leverage} = {profit_with_leverage:+.2f}%)")
                print(f"   До TP1 (${take_profits[0]:.4f}): {((current_price - take_profits[0]) / current_price * 100):.2f}%")
                results.append({
                    'signal': signal,
                    'status': 'pending',
                    'entry': entry_price,
                    'current': current_price,
                    'profit_pct': profit_with_leverage
                })
    
    # Итоговая статистика
    print("\n" + "="*100)
    print("📈 ИТОГОВАЯ СТАТИСТИКА")
    print("="*100)
    
    total = len(results)
    profitable = len([r for r in results if r['status'] == 'profit'])
    losses = len([r for r in results if r['status'] == 'loss'])
    pending = len([r for r in results if r['status'] == 'pending'])
    errors = len([r for r in results if r['status'] == 'error'])
    
    print(f"\n📊 Всего проанализировано: {total} сигналов")
    print(f"✅ Прибыльных: {profitable} ({profitable/total*100:.1f}%)")
    print(f"❌ Убыточных: {losses} ({losses/total*100:.1f}%)")
    print(f"⏳ В процессе: {pending} ({pending/total*100:.1f}%)")
    if errors > 0:
        print(f"⚠️  Ошибок: {errors} ({errors/total*100:.1f}%)")
    
    # Подсчет общей прибыли/убытка
    total_profit = sum([r['profit_pct'] for r in results if r['status'] in ['profit', 'loss', 'pending']])
    avg_profit = total_profit / len([r for r in results if r['status'] in ['profit', 'loss', 'pending']]) if results else 0
    
    print(f"\n💰 Общий результат: {total_profit:+.2f}%")
    print(f"📊 Средний результат на сигнал: {avg_profit:+.2f}%")
    
    if profitable > losses:
        print(f"\n🎉 Стратегия показывает положительный результат!")
    elif profitable < losses:
        print(f"\n⚠️  Стратегия показывает отрицательный результат")
    else:
        print(f"\n➖ Стратегия на нулевом уровне")
    
    print("="*100)
    
    return results


if __name__ == "__main__":
    analyze_last_signals(26)  # Анализируем все доступные сигналы

