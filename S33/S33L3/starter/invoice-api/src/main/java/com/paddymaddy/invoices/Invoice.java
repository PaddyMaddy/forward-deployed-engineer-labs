package com.paddymaddy.invoices;

import java.math.BigDecimal;
import java.util.Date;
import javax.persistence.Entity;
import javax.persistence.Id;
import javax.persistence.Temporal;
import javax.persistence.TemporalType;
import javax.validation.constraints.DecimalMin;
import javax.validation.constraints.NotBlank;
import javax.validation.constraints.NotNull;
import javax.validation.constraints.Pattern;

@Entity
public class Invoice {
    @Id
    @Pattern(regexp = "INV\\d{7}")
    private String number;
    @NotBlank
    private String customerId;
    @NotNull @DecimalMin("0.00")
    private BigDecimal net;
    @NotNull
    private String state;
    @Temporal(TemporalType.DATE)
    private Date dueDate;
    private String status = "open";

    public String getNumber() { return number; }
    public void setNumber(String number) { this.number = number; }
    public String getCustomerId() { return customerId; }
    public void setCustomerId(String customerId) { this.customerId = customerId; }
    public BigDecimal getNet() { return net; }
    public void setNet(BigDecimal net) { this.net = net; }
    public String getState() { return state; }
    public void setState(String state) { this.state = state; }
    public Date getDueDate() { return dueDate; }
    public void setDueDate(Date dueDate) { this.dueDate = dueDate; }
    public String getStatus() { return status; }
    public void setStatus(String status) { this.status = status; }
}
