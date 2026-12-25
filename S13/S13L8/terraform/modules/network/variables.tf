variable "environment" {
  description = "dev, test or prod"
  type        = string
  validation {
    condition     = contains(["dev", "test", "prod"], var.environment)
    error_message = "environment must be dev, test or prod."
  }
}

variable "cidr" {
  description = "VPC address range, for example 10.20.0.0/16"
  type        = string
  validation {
    condition     = can(cidrhost(var.cidr, 0)) && tonumber(split("/", var.cidr)[1]) <= 18
    error_message = "cidr must be a valid IPv4 range of /18 or larger."
  }
}

variable "azs" {
  description = "Availability Zones to spread the subnets over"
  type        = list(string)
  validation {
    condition     = length(var.azs) >= 2 && length(var.azs) <= 3
    error_message = "Use 2 or 3 Availability Zones."
  }
}

variable "single_nat" {
  description = "One NAT gateway for all AZs (cheaper, for dev/test) instead of one per AZ"
  type        = bool
  default     = false
}
