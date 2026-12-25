output "vpc_id" {
  value = aws_vpc.this.id
}

output "subnet_ids" {
  description = "Subnet ids by tier"
  value       = { for tier in local.tiers : tier => [for k, s in aws_subnet.this : s.id if local.subnets[k].tier == tier] }
}

output "subnet_cidrs" {
  value = { for k, s in local.subnets : k => s.cidr }
}

output "nat_gateway_count" {
  value = local.nat_count
}
