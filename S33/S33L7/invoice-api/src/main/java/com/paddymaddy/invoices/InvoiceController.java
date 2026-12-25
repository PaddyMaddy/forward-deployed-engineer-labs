package com.paddymaddy.invoices;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import jakarta.validation.Valid;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.ResponseStatus;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.server.ResponseStatusException;

@RestController
public class InvoiceController {
    private final InvoiceRepository repo;
    private final TaxService tax;

    public InvoiceController(InvoiceRepository repo, TaxService tax) {
        this.repo = repo;
        this.tax = tax;
    }

    private Map<String, Object> view(Invoice inv) {
        Map<String, Object> m = new LinkedHashMap<String, Object>();
        m.put("number", inv.getNumber());
        m.put("customerId", inv.getCustomerId());
        m.put("net", inv.getNet());
        m.put("tax", tax.tax(inv));
        m.put("gross", tax.gross(inv));
        m.put("status", inv.getStatus());
        return m;
    }

    @GetMapping("/api/invoices")
    public List<Map<String, Object>> byCustomer(@RequestParam String customer) {
        List<Map<String, Object>> out = new ArrayList<Map<String, Object>>();
        for (Invoice inv : repo.findByCustomerIdOrderByNumber(customer)) {
            out.add(view(inv));
        }
        return out;
    }

    @GetMapping("/api/invoices/{number}")
    public Map<String, Object> one(@PathVariable String number) {
        Invoice inv = repo.findById(number).orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND, "invoice not found"));
        return view(inv);
    }

    @PostMapping("/api/invoices")
    @ResponseStatus(HttpStatus.CREATED)
    public Map<String, Object> create(@Valid @RequestBody Invoice inv) {
        return view(repo.save(inv));
    }
}
