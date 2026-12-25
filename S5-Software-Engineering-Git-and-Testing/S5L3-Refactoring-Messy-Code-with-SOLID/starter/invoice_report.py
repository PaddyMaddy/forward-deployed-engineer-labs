# invoice_report.py - works, but every change means editing this one function.
import csv
import smtplib


def run(path, send=False):
    total = 0
    lines = []
    for row in csv.DictReader(open(path)):
        amt = float(row["amount"])
        if row["region"] == "US-TX":
            tax = amt * 0.0625
        elif row["region"] == "US-WA":
            tax = amt * 0.065
        elif row["region"] == "US-OR":
            tax = 0
        elif row["region"] == "DE":
            tax = amt * 0.19
        else:
            tax = 0
        total = total + amt + tax
        lines.append(row["invoice_id"] + " " + row["customer"] + " " + "%.2f" % (amt + tax))
        if send:
            s = smtplib.SMTP("localhost")
            s.sendmail("billing@paddymaddy.com", row["email"], "Your invoice total is %.2f" % (amt + tax))
            s.quit()
    lines.append("TOTAL %.2f" % total)
    print("\n".join(lines))
    return "\n".join(lines)


if __name__ == "__main__":
    run("invoices.csv")
