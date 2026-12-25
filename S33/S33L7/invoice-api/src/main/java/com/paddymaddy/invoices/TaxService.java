package com.paddymaddy.invoices;

import java.math.BigDecimal;
import java.math.RoundingMode;
import java.util.HashMap;
import java.util.Map;
import org.springframework.stereotype.Service;

/** Sample US sales tax rates by state for the exercise, not tax advice. */
@Service
public class TaxService {
    private static final Map<String, BigDecimal> RATES = new HashMap<String, BigDecimal>();
    static {
        RATES.put("TX", new BigDecimal("0.0825"));
        RATES.put("WA", new BigDecimal("0.065"));
        RATES.put("OR", BigDecimal.ZERO);
    }

    public BigDecimal tax(Invoice inv) {
        BigDecimal rate = RATES.containsKey(inv.getState()) ? RATES.get(inv.getState()) : BigDecimal.ZERO;
        return inv.getNet().multiply(rate).setScale(2, RoundingMode.HALF_UP);
    }

    public BigDecimal gross(Invoice inv) {
        return inv.getNet().add(tax(inv)).setScale(2, RoundingMode.HALF_UP);
    }
}
