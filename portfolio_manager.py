import json
import datetime
from typing import Dict, List, Tuple
import statistics


class PortfolioManager:
    """
    Комплексная система управления инвестиционным портфелем
    с расчетом доходности, рисков и диверсификации
    """
    
    def __init__(self, portfolio_name: str):
        self.portfolio_name = portfolio_name
        self.assets = {}
        self.transactions = []
        self.portfolio_history = []
        self.currency = "RUB"
        self.creation_date = datetime.datetime.now()
        
    def add_asset(self, ticker: str, quantity: float, purchase_price: float, 
                  purchase_date: str, asset_type: str = "stock"):
        """Добавление актива в портфель"""
        if ticker not in self.assets:
            self.assets[ticker] = {
                'type': asset_type,
                'positions': [],
                'total_quantity': 0,
                'average_price': 0
            }
        
        position = {
            'quantity': quantity,
            'purchase_price': purchase_price,
            'purchase_date': purchase_date,
            'current_price': purchase_price
        }
        
        self.assets[ticker]['positions'].append(position)
        self._update_asset_stats(ticker)
        
        transaction = {
            'type': 'BUY',
            'ticker': ticker,
            'quantity': quantity,
            'price': purchase_price,
            'date': purchase_date,
            'total': quantity * purchase_price
        }
        self.transactions.append(transaction)
        
        return f"Актив {ticker} добавлен: {quantity} шт. по цене {purchase_price} {self.currency}"
    
    def _update_asset_stats(self, ticker: str):
        """Обновление статистики актива"""
        positions = self.assets[ticker]['positions']
        total_quantity = sum(p['quantity'] for p in positions)
        total_cost = sum(p['quantity'] * p['purchase_price'] for p in positions)
        
        self.assets[ticker]['total_quantity'] = total_quantity
        self.assets[ticker]['average_price'] = total_cost / total_quantity if total_quantity > 0 else 0
    
    def sell_asset(self, ticker: str, quantity: float, sell_price: float, sell_date: str):
        """Продажа актива из портфеля"""
        if ticker not in self.assets:
            return f"Ошибка: актив {ticker} не найден в портфеле"
        
        if self.assets[ticker]['total_quantity'] < quantity:
            return f"Ошибка: недостаточно акций {ticker} для продажи"
        
        remaining_quantity = quantity
        profit_loss = 0
        
        for position in self.assets[ticker]['positions']:
            if remaining_quantity <= 0:
                break
                
            if position['quantity'] > 0:
                sell_qty = min(position['quantity'], remaining_quantity)
                profit_loss += sell_qty * (sell_price - position['purchase_price'])
                position['quantity'] -= sell_qty
                remaining_quantity -= sell_qty
        
        self._update_asset_stats(ticker)
        
        transaction = {
            'type': 'SELL',
            'ticker': ticker,
            'quantity': quantity,
            'price': sell_price,
            'date': sell_date,
            'total': quantity * sell_price,
            'profit_loss': profit_loss
        }
        self.transactions.append(transaction)
        
        return f"Продано {quantity} {ticker} по цене {sell_price}. Прибыль/убыток: {profit_loss:.2f} {self.currency}"
    
    def update_prices(self, price_data: Dict[str, float]):
        """Обновление текущих цен активов"""
        for ticker, current_price in price_data.items():
            if ticker in self.assets:
                for position in self.assets[ticker]['positions']:
                    position['current_price'] = current_price
        
        self._save_portfolio_snapshot()
    
    def _save_portfolio_snapshot(self):
        """Сохранение снимка портфеля для истории"""
        snapshot = {
            'date': datetime.datetime.now().isoformat(),
            'total_value': self.get_portfolio_value(),
            'assets': {ticker: self.assets[ticker]['total_quantity'] 
                      for ticker in self.assets}
        }
        self.portfolio_history.append(snapshot)
    
    def get_portfolio_value(self) -> float:
        """Расчет текущей стоимости портфеля"""
        total_value = 0
        
        for ticker, asset_data in self.assets.items():
            for position in asset_data['positions']:
                total_value += position['quantity'] * position['current_price']
        
        return total_value
    
    def get_total_invested(self) -> float:
        """Расчет общей суммы инвестиций"""
        total_invested = 0
        
        for ticker, asset_data in self.assets.items():
            for position in asset_data['positions']:
                total_invested += position['quantity'] * position['purchase_price']
        
        return total_invested
    
    def calculate_returns(self) -> Dict[str, float]:
        """Расчет доходности портфеля"""
        current_value = self.get_portfolio_value()
        invested = self.get_total_invested()
        
        absolute_return = current_value - invested
        percentage_return = (absolute_return / invested * 100) if invested > 0 else 0
        
        return {
            'absolute_return': absolute_return,
            'percentage_return': percentage_return,
            'current_value': current_value,
            'invested': invested
        }
    
    def calculate_asset_allocation(self) -> Dict[str, float]:
        """Расчет распределения активов в портфеле"""
        total_value = self.get_portfolio_value()
        allocation = {}
        
        for ticker, asset_data in self.assets.items():
            asset_value = sum(p['quantity'] * p['current_price'] 
                            for p in asset_data['positions'])
            allocation[ticker] = (asset_value / total_value * 100) if total_value > 0 else 0
        
        return allocation
    
    def calculate_portfolio_risk(self, returns_history: Dict[str, List[float]]) -> float:
        """Расчет риска портфеля через стандартное отклонение"""
        allocation = self.calculate_asset_allocation()
        
        weighted_volatilities = []
        for ticker, weight in allocation.items():
            if ticker in returns_history and len(returns_history[ticker]) > 1:
                volatility = statistics.stdev(returns_history[ticker])
                weighted_volatilities.append(volatility * weight / 100)
        
        portfolio_risk = sum(weighted_volatilities) if weighted_volatilities else 0
        return portfolio_risk
    
    def get_top_performers(self, n: int = 5) -> List[Tuple[str, float]]:
        """Получение топ активов по доходности"""
        performance = []
        
        for ticker, asset_data in self.assets.items():
            avg_price = asset_data['average_price']
            current_price = asset_data['positions'][0]['current_price'] if asset_data['positions'] else 0
            
            if avg_price > 0:
                return_pct = (current_price - avg_price) / avg_price * 100
                performance.append((ticker, return_pct))
        
        performance.sort(key=lambda x: x[1], reverse=True)
        return performance[:n]
    
    def generate_report(self) -> str:
        """Генерация подробного отчета по портфелю"""
        report_lines = []
        report_lines.append(f"{'='*60}")
        report_lines.append(f"ОТЧЕТ ПО ПОРТФЕЛЮ: {self.portfolio_name}")
        report_lines.append(f"Дата создания: {self.creation_date.strftime('%Y-%m-%d')}")
        report_lines.append(f"{'='*60}\n")
        
        returns = self.calculate_returns()
        report_lines.append("ОБЩАЯ СТАТИСТИКА:")
        report_lines.append(f"Инвестировано: {returns['invested']:.2f} {self.currency}")
        report_lines.append(f"Текущая стоимость: {returns['current_value']:.2f} {self.currency}")
        report_lines.append(f"Абсолютная доходность: {returns['absolute_return']:.2f} {self.currency}")
        report_lines.append(f"Процентная доходность: {returns['percentage_return']:.2f}%\n")
        
        allocation = self.calculate_asset_allocation()
        report_lines.append("РАСПРЕДЕЛЕНИЕ АКТИВОВ:")
        for ticker, percentage in sorted(allocation.items(), key=lambda x: x[1], reverse=True):
            report_lines.append(f"{ticker}: {percentage:.2f}%")
        
        report_lines.append(f"\nВСЕГО АКТИВОВ: {len(self.assets)}")
        report_lines.append(f"ВСЕГО ТРАНЗАКЦИЙ: {len(self.transactions)}")
        report_lines.append(f"{'='*60}")
        
        return "\n".join(report_lines)
    
    def save_to_file(self, filename: str):
        """Сохранение портфеля в JSON файл"""
        data = {
            'portfolio_name': self.portfolio_name,
            'currency': self.currency,
            'creation_date': self.creation_date.isoformat(),
            'assets': self.assets,
            'transactions': self.transactions,
            'history': self.portfolio_history
        }
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=4)
        
        return f"Портфель сохранен в {filename}"
    
    def load_from_file(self, filename: str):
        """Загрузка портфеля из JSON файла"""
        with open(filename, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        self.portfolio_name = data['portfolio_name']
        self.currency = data['currency']
        self.creation_date = datetime.datetime.fromisoformat(data['creation_date'])
        self.assets = data['assets']
        self.transactions = data['transactions']
        self.portfolio_history = data['history']
        
        return f"Портфель загружен из {filename}"


# Пример использования
if __name__ == "__main__":
    portfolio = PortfolioManager("Мой инвестиционный портфель")
    
    # Добавление активов
    portfolio.add_asset("SBER", 100, 250.50, "2024-01-15", "stock")
    portfolio.add_asset("GAZP", 50, 180.30, "2024-02-01", "stock")
    portfolio.add_asset("YNDX", 20, 3500.00, "2024-03-10", "stock")
    
    # Обновление цен
    portfolio.update_prices({
        "SBER": 275.80,
        "GAZP": 190.50,
        "YNDX": 3650.00
    })
    
    # Вывод отчета
    print(portfolio.generate_report())
    
    # Сохранение
    portfolio.save_to_file("my_portfolio.json")
