package com.paddymaddy.billing;

import static org.junit.jupiter.api.Assertions.fail;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.Clock;
import java.time.LocalDate;
import java.time.ZoneOffset;
import java.util.ArrayList;
import java.util.List;
import org.junit.jupiter.api.Test;

/** Golden master (approval) test: the first run writes target/statement.received.txt and fails; you review it and
 *  copy it to src/test/resources/golden/statement.approved.txt. From then on every run must match it exactly. */
class GoldenMasterTest {
    private static final Path APPROVED = Path.of("src/test/resources/golden/statement.approved.txt");
    private static final Path RECEIVED = Path.of("target/statement.received.txt");

    static List<String> run() {
        List<String> out = new ArrayList<>();
        for (String day : new String[] {"2026-11-30", "2026-12-15"}) {
            Clock clock = Clock.fixed(LocalDate.parse(day).atStartOfDay().toInstant(ZoneOffset.UTC), ZoneOffset.UTC);
            LegacyBilling billing = new LegacyBilling(clock);
            for (String acct : new String[] {"STD", "GOLD", "STAFF", "XYZ"})
                for (double bal : new double[] {0, 20, 999.99, 5000})
                    for (double pay : new double[] {0, 20, 6000})
                        for (int[] dp : new int[][] {{10, 5}, {10, 10}, {10, 25}})
                            for (boolean promo : new boolean[] {false, true}) {
                                double[] r = billing.statement(acct, bal, pay, dp[0], dp[1], promo);
                                out.add(String.format("%s %s %.2f %.2f %d/%d %s -> %.2f %.2f %.2f", day, acct, bal, pay, dp[0], dp[1], promo, r[0], r[1], r[2]));
                            }
        }
        return out;
    }

    @Test
    void matchesApprovedOutput() throws IOException {
        List<String> actual = run();
        Files.createDirectories(RECEIVED.getParent());
        Files.write(RECEIVED, actual);
        if (!Files.exists(APPROVED)) {
            fail("No approved file yet. Review " + RECEIVED + " and copy it to " + APPROVED);
        }
        List<String> expected = Files.readAllLines(APPROVED);
        for (int i = 0; i < Math.max(expected.size(), actual.size()); i++) {
            String e = i < expected.size() ? expected.get(i) : "<missing>";
            String a = i < actual.size() ? actual.get(i) : "<missing>";
            if (!e.equals(a)) fail("Line " + (i + 1) + " differs\n expected: " + e + "\n actual:   " + a);
        }
    }
}
