package com.paddymaddy.invoices;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.math.BigDecimal;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.resttestclient.autoconfigure.AutoConfigureTestRestTemplate;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.resttestclient.TestRestTemplate;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;

@AutoConfigureTestRestTemplate
@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT)
public class InvoiceApiTest {
    @Autowired
    private TestRestTemplate http;

    @Test
    public void grossIncludesTexasSalesTax() {
        String body = http.getForObject("/api/invoices/INV0091007", String.class);
        assertEquals(true, body.contains("\"gross\":20243.29"));
    }

    @Test
    public void invalidInvoiceIsRejected() {
        Invoice bad = new Invoice();
        bad.setNumber("X1");
        bad.setCustomerId("1000100");
        bad.setNet(new BigDecimal("10"));
        bad.setState("TX");
        ResponseEntity<String> r = http.postForEntity("/api/invoices", bad, String.class);
        assertEquals(HttpStatus.BAD_REQUEST, r.getStatusCode());
    }
}
