package com.paddymaddy.billing;

import java.time.Clock;
import java.time.LocalDate;
import java.util.HashMap;
import java.util.Map;

/** Legacy statement calculation (same rules as the Python legacy code). One seam added: the Clock is a
 *  constructor parameter ("parameterize constructor"), so tests can run it in December. */
public class LegacyBilling {
    private static final Map<String, Double> RATES = new HashMap<>();
    static { RATES.put("STD", 0.0199); RATES.put("GOLD", 0.0149); RATES.put("STAFF", 0.0); }
    private final Clock clock;

    public LegacyBilling() { this(Clock.systemDefaultZone()); }
    public LegacyBilling(Clock clock) { this.clock = clock; }

    public double[] statement(String acctType, double balance, double payments, int dueDay, int paidDay, boolean promo) {
        LocalDate today = LocalDate.now(clock);
        if (!RATES.containsKey(acctType)) acctType = "STD";
        double rate = RATES.get(acctType);
        if (promo && today.getMonthValue() == 12) rate = rate / 2;
        double unpaid = balance - payments;
        double fee = 0;
        if (paidDay > dueDay && unpaid > 0) {
            fee = 25;
            if (acctType.equals("GOLD")) fee = 0;
        }
        if (unpaid < 0) unpaid = 0;
        double interest = Math.round(unpaid * rate * 100.0) / 100.0;
        if (interest < 0.5) interest = 0;
        double total = unpaid + interest + fee;
        return new double[] {interest, fee, Math.round(total * 100.0) / 100.0};
    }
}
