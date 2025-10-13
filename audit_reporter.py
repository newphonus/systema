import json
import random

class AuditReporter:
    """
    Проведение базового аудита: анализируем типичные ошибки,
    показываем где не сходятся суммы в балансе или отчетах.
    """
    def __init__(self, journal_file):
        with open(journal_file, "r", encoding="utf-8") as f:
            self.journal = json.load(f)
        self.issues = []

    def check_negative_balances(self):
        for name, balance in self.journal["balances"].items():
            if balance < 0:
                self.issues.append({"type": "negative_balance", "member": name, "amount": balance})

    def check_double_expense(self):
        seen = set()
        for tx in self.journal["transactions"]:
            marker = (tx["member"], tx["amount"], tx["comment"])
            if marker in seen:
                self.issues.append({"type": "duplicate", "member": tx["member"], "amount": tx["amount"], "comment": tx["comment"]})
            else:
                seen.add(marker)

    def check_expense_over_income(self):
        for member in self.journal["members"]:
            income = sum(tx["amount"] for tx in self.journal["transactions"] if tx["member"] == member and tx["amount"] > 0)
            expense = sum(tx["amount"] for tx in self.journal["transactions"] if tx["member"] == member and tx["amount"] < 0)
            if abs(expense) > income * 1.5:
                self.issues.append({"type": "overspend", "member": member, "overspend": abs(expense), "income": income})

    def print_issues(self):
        if not self.issues:
            print("Аудит: ошибок не найдено.")
            return
        for issue in self.issues:
            print(f"Проблема: {issue}")

    def summary(self):
        print(f"Проверено транзакций: {len(self.journal['transactions'])}")
        print(f"Обнаружено проблем: {len(self.issues)}")

if __name__ == "__main__":
    reporter = AuditReporter("family_budget.json")
    reporter.check_negative_balances()
    reporter.check_double_expense()
    reporter.check_expense_over_income()
    reporter.print_issues()
    reporter.summary()
