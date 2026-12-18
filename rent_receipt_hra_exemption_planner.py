"""Rent Receipt & HRA Exemption Planner - stdlib only. Estimate only."""
from dataclasses import dataclass
from calendar import monthrange

METROS = {"delhi", "mumbai", "kolkata", "chennai"}

@dataclass
class Employee:
    name: str
    basic_monthly: float
    da_monthly: float
    hra_received_monthly: float
    rent_monthly: float
    city: str
    landlord_name: str = ""
    landlord_pan: str = ""

    def annual(self):
        return {"basic_da": (self.basic_monthly + self.da_monthly) * 12,
                "hra": self.hra_received_monthly * 12,
                "rent": self.rent_monthly * 12}

    def exemption(self):
        a = self.annual()
        pct = 50 if self.city.strip().lower() in METROS else 40
        options = {
            "actual HRA received": a["hra"],
            f"{pct}% of (basic+DA)": a["basic_da"] * pct / 100.0,
            "rent minus 10% of (basic+DA)": max(0.0, a["rent"] - a["basic_da"] * 0.10),
        }
        exempt = min(options.values())
        limiting = min(options, key=options.get)
        return round(exempt, 2), limiting, {k: round(v, 2) for k, v in options.items()}

    def taxable_hra(self):
        exempt, _, _ = self.exemption()
        return round(self.annual()["hra"] - exempt, 2)

    def pan_required(self):
        return self.annual()["rent"] > 100000

def rent_receipts(emp, year=2026):
    receipts = []
    for month in range(1, 13):
        days = monthrange(year, month)[1]
        receipts.append({"month": f"{year}-{month:02d}", "tenant": emp.name,
                         "landlord": emp.landlord_name, "amount": emp.rent_monthly,
                         "period": f"01/{month:02d}/{year} to {days}/{month:02d}/{year}",
                         "pan": emp.landlord_pan if emp.pan_required() else "not required"})
    return receipts

def tax_saved(emp, marginal_rate_pct=20):
    exempt, _, _ = emp.exemption()
    return round(exempt * marginal_rate_pct / 100.0, 2)

def demo():
    emp = Employee("Asha Verma", 60000, 10000, 28000, 25000, "Mumbai",
                   landlord_name="R. Sharma", landlord_pan="ABCDE1234F")
    exempt, limiting, options = emp.exemption()
    print(f"{emp.name}, {emp.city}: basic+DA Rs{emp.annual()['basic_da']:,.0f}/yr, "
          f"HRA Rs{emp.annual()['hra']:,.0f}/yr, rent Rs{emp.annual()['rent']:,.0f}/yr")
    for k, v in options.items():
        print(f"  {k:35s} Rs{v:,.0f}")
    print(f"HRA exempt: Rs{exempt:,.0f} (limited by: {limiting})")
    print(f"Taxable HRA: Rs{emp.taxable_hra():,.0f}; approx tax saved at 20%: Rs{tax_saved(emp):,.0f}")
    print(f"Landlord PAN required: {emp.pan_required()} (rent above Rs1 lakh/year)")
    for r in rent_receipts(emp)[:3]:
        print(f"  Receipt {r['month']}: Rs{r['amount']:,.0f} from {r['tenant']} to {r['landlord']} ({r['period']})")
    jaipur = Employee("Rohan", 50000, 0, 20000, 15000, "Jaipur")
    print(f"\nNon-metro example (Jaipur): exempt Rs{jaipur.exemption()[0]:,.0f}, "
          f"limited by {jaipur.exemption()[1]}")


# --- Extra utilities (usable when importing this module) ---

def format_inr(amount):
    """Format a number in Indian style, e.g. 1234567 -> Rs12,34,567."""
    sign = "-" if amount < 0 else ""
    whole = str(int(abs(round(amount))))
    if len(whole) <= 3:
        grouped = whole
    else:
        head, tail = whole[:-3], whole[-3:]
        parts = []
        while len(head) > 2:
            parts.insert(0, head[-2:])
            head = head[:-2]
        if head:
            parts.insert(0, head)
        grouped = ",".join(parts + [tail])
    return f"{sign}Rs{grouped}"

def pct(part, whole, decimals=1):
    """Safe percentage helper that never divides by zero."""
    if not whole:
        return 0.0
    return round(part / whole * 100, decimals)

def clamp(value, low, high):
    """Keep a value inside an inclusive range."""
    return max(low, min(high, value))

def bar(value, maximum, width=24):
    """Small ASCII bar for terminal reports."""
    if maximum <= 0:
        return ""
    filled = int(clamp(value / maximum, 0, 1) * width)
    return "#" * filled + "-" * (width - filled)

def validate_positive(**values):
    """Raise ValueError listing any non-positive numeric inputs."""
    bad = [name for name, v in values.items() if isinstance(v, (int, float)) and v < 0]
    if bad:
        raise ValueError("Negative values not allowed: " + ", ".join(bad))
    return True

if __name__ == "__main__":
    demo()
